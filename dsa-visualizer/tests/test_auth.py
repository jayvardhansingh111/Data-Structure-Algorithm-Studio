"""Tests for the auth package. They only use temporary files, never data/users.json."""

import json

import pytest

from auth import (
    UserStore,
    UserStoreError,
    authenticate,
    hash_password,
    is_authenticated,
    login_session,
    logout_session,
    register_user,
    verify_password,
)
from auth import auth_service
from auth.validators import (
    normalize_identifier,
    validate_email,
    validate_password,
    validate_registration,
    validate_username,
)

PASSWORD = "correct horse battery"  # test-only value


@pytest.fixture
def store(tmp_path):
    return UserStore(tmp_path / "data" / "users.json")


def register(store, name="Ada Lovelace", email="Ada@Example.com", username="Ada_L",
             password=PASSWORD, confirm=None):
    return register_user(store, name, email, username, password,
                         password if confirm is None else confirm)


# ------------------------------------------------------------ registration
def test_successful_registration_saves_a_safe_record(store):
    result = register(store)
    assert result.ok and result.user["username"] == "ada_l"
    assert "password_hash" not in result.user
    saved = json.loads(store.path.read_text())["users"][0]
    assert saved["email"] == "ada@example.com" and saved["user_id"]
    assert saved["created_at"].endswith("+00:00")
    assert PASSWORD not in store.path.read_text()


def test_registration_preserves_existing_users(store):
    register(store)
    register(store, name="Grace", email="g@example.com", username="grace")
    assert [u["username"] for u in store.load_users()] == ["ada_l", "grace"]


def test_duplicate_username_is_rejected_ignoring_case(store):
    register(store)
    result = register(store, email="other@example.com", username="ADA_L")
    assert not result.ok and "username" in result.errors
    assert len(store.load_users()) == 1


def test_duplicate_email_is_rejected_ignoring_case(store):
    register(store)
    result = register(store, email="ADA@EXAMPLE.COM", username="someone")
    assert not result.ok and "email" in result.errors


@pytest.mark.parametrize("email", ["", "plain", "a@b", "a b@c.com", "a@@c.com", "a..b@c.com"])
def test_invalid_email(email):
    assert validate_email(email)


@pytest.mark.parametrize("username", ["", "ab", "x" * 33, "bad name", "-start", "a$b"])
def test_invalid_username(username):
    assert validate_username(username)


def test_valid_username_and_email():
    assert validate_username("Ada.L-1_x") is None
    assert validate_email("  Name+tag@Example.co.uk ") is None


def test_password_policy():
    assert validate_password("short")
    assert validate_password(" " + "a" * 12)
    assert validate_password("a" * 129)
    assert validate_password(PASSWORD) is None


def test_password_mismatch(store):
    result = register(store, confirm="different password!!")
    assert result.errors == {"confirm": "Passwords do not match."}
    assert not store.path.exists()


def test_missing_fields_are_all_reported():
    errors = validate_registration("", "", "", "", "")
    assert set(errors) == {"full_name", "email", "username", "password", "confirm"}


# ----------------------------------------------------------------- hashing
def test_password_is_hashed_with_salt_and_verifies():
    first, second = hash_password(PASSWORD), hash_password(PASSWORD)
    assert first != second and PASSWORD not in first
    assert first.startswith(("$argon2id$", "$scrypt$"))
    assert verify_password(first, PASSWORD)
    assert not verify_password(first, PASSWORD + "x")


@pytest.mark.parametrize("bad", ["", "plaintext", "$scrypt$broken", "$argon2id$broken", None])
def test_verify_never_raises_for_bad_hashes(bad):
    assert verify_password(bad, PASSWORD) is False


def test_scrypt_fallback_roundtrip():
    encoded = auth_service._scrypt_hash(PASSWORD)
    assert auth_service._scrypt_verify(encoded, PASSWORD)
    assert not auth_service._scrypt_verify(encoded, "wrong password!!")


def test_argon2id_is_used_when_available():
    pytest.importorskip("argon2")
    assert hash_password(PASSWORD).startswith("$argon2id$")


# ------------------------------------------------------------------- login
def test_login_with_username_and_with_email(store):
    register(store)
    assert authenticate(store, "ada_l", PASSWORD).ok
    assert authenticate(store, "  ADA_L ", PASSWORD).ok
    assert authenticate(store, "Ada@Example.com", PASSWORD).ok


def test_wrong_password_and_unknown_account_share_one_message(store):
    register(store)
    wrong = authenticate(store, "ada_l", "not the password")
    unknown = authenticate(store, "nobody", PASSWORD)
    assert not wrong.ok and not unknown.ok
    assert wrong.errors == unknown.errors == {"form": "Invalid username/email or password."}


def test_login_requires_both_fields(store):
    assert not authenticate(store, "", PASSWORD).ok
    assert not authenticate(store, "ada_l", "").ok


def test_login_result_never_contains_the_hash(store):
    register(store)
    assert "password_hash" not in authenticate(store, "ada_l", PASSWORD).user


def test_normalize_identifier():
    assert normalize_identifier(" A@B.COM ") == "a@b.com"
    assert normalize_identifier(" User ") == "user"


# ------------------------------------------------------------------ storage
def test_missing_file_means_no_users(store):
    assert store.load_users() == [] and not store.username_exists("x")
    assert not authenticate(store, "x", PASSWORD).ok


def test_initialize_creates_folder_and_empty_database(store):
    store.initialize()
    assert json.loads(store.path.read_text()) == {"users": []}


def test_malformed_json_is_reported_and_never_overwritten(store):
    store.path.parent.mkdir(parents=True)
    store.path.write_text("{ not json")
    with pytest.raises(UserStoreError):
        store.load_users()
    assert not register(store).ok
    assert not authenticate(store, "ada_l", PASSWORD).ok
    assert store.path.read_text() == "{ not json"


@pytest.mark.parametrize("content", ["[]", '{"users": 5}', '{"users": [1]}'])
def test_unexpected_structure_is_rejected(store, content):
    store.path.parent.mkdir(parents=True)
    store.path.write_text(content)
    with pytest.raises(UserStoreError):
        store.load_users()


def test_write_errors_are_reported_not_raised(tmp_path):
    blocker = tmp_path / "file"
    blocker.write_text("x")
    result = register(UserStore(blocker / "users.json"))  # parent is a file, not a folder
    assert not result.ok and "form" in result.errors


def test_lock_file_is_removed_after_writing(store):
    register(store)
    assert not list(store.path.parent.glob("*.lock"))
    assert not list(store.path.parent.glob("*.tmp"))


def test_store_path_can_come_from_the_environment(tmp_path, monkeypatch):
    target = tmp_path / "custom.json"
    monkeypatch.setenv("DSA_STUDIO_USERS_FILE", str(target))
    assert UserStore().path == target


# ----------------------------------------------------------------- session
def test_session_initialisation_and_logout(store):
    register(store)
    state = {"navigation": "Sorting Visualizer", "login_password": "secret"}
    assert not is_authenticated(state)
    login_session(state, authenticate(store, "ada_l", PASSWORD).user)
    assert is_authenticated(state)
    assert state["current_user"]["username"] == "ada_l"
    assert "password_hash" not in state["current_user"]

    logout_session(state)
    assert not is_authenticated(state)
    assert state == {"authenticated": False, "current_user": None, "auth_page": "login"}


def test_a_forged_flag_alone_is_not_authentication():
    assert not is_authenticated({"authenticated": True})
    assert not is_authenticated({"authenticated": True, "current_user": "admin"})
