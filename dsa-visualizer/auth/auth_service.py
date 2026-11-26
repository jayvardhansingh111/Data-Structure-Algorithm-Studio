"""Registration, login and session helpers. No Streamlit imports, so it is unit-testable.

Passwords are hashed with Argon2id (``argon2-cffi``) when that package is installed.
If it is missing, the standard library's scrypt is used instead, so the app still
never stores plaintext or a fast hash such as MD5 or SHA-256.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, MutableMapping

from auth.user_store import DuplicateUserError, UserStore, UserStoreError
from auth.validators import (
    normalize_email,
    normalize_identifier,
    normalize_username,
    validate_registration,
)

try:  # Preferred: Argon2id
    from argon2 import PasswordHasher
    from argon2.exceptions import InvalidHashError, VerificationError
    _ARGON2: PasswordHasher | None = PasswordHasher()
except ImportError:  # pragma: no cover - exercised only when argon2-cffi is absent
    _ARGON2 = None

SESSION_KEYS = ("authenticated", "current_user", "auth_page")
GENERIC_LOGIN_ERROR = "Invalid username/email or password."
_SCRYPT_N, _SCRYPT_R, _SCRYPT_P = 2 ** 14, 8, 1


@dataclass
class AuthResult:
    """Outcome of a registration or login attempt."""

    ok: bool
    user: dict[str, Any] | None = None
    errors: dict[str, str] = field(default_factory=dict)

    @property
    def message(self) -> str:
        """First error message, or an empty string."""
        return next(iter(self.errors.values()), "")


# ---------------------------------------------------------------- hashing
def _b64(raw: bytes) -> str:
    return base64.b64encode(raw).decode("ascii").rstrip("=")


def _unb64(text: str) -> bytes:
    return base64.b64decode(text + "=" * (-len(text) % 4))


def _scrypt_hash(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=_SCRYPT_N, r=_SCRYPT_R,
                            p=_SCRYPT_P, dklen=32, maxmem=64 * 1024 * 1024)
    return f"$scrypt$n={_SCRYPT_N},r={_SCRYPT_R},p={_SCRYPT_P}${_b64(salt)}${_b64(digest)}"


def _scrypt_verify(encoded: str, password: str) -> bool:
    try:
        _, _, params, salt, expected = encoded.split("$")
        values = dict(item.split("=") for item in params.split(","))
        digest = hashlib.scrypt(password.encode("utf-8"), salt=_unb64(salt),
                                n=int(values["n"]), r=int(values["r"]), p=int(values["p"]),
                                dklen=len(_unb64(expected)), maxmem=64 * 1024 * 1024)
    except (ValueError, KeyError):
        return False
    return hmac.compare_digest(digest, _unb64(expected))


def hash_password(password: str) -> str:
    """Hash ``password`` with a fresh random salt. Returns an encoded, self-describing string."""
    if _ARGON2 is not None:
        return _ARGON2.hash(password)
    return _scrypt_hash(password)


def verify_password(encoded_hash: str, password: str) -> bool:
    """Check ``password`` against a stored hash. Never raises for a bad hash."""
    if not isinstance(encoded_hash, str):
        return False
    if encoded_hash.startswith("$scrypt$"):
        return _scrypt_verify(encoded_hash, password)
    if _ARGON2 is not None and encoded_hash.startswith("$argon2"):
        try:
            return _ARGON2.verify(encoded_hash, password)
        except (VerificationError, InvalidHashError):
            return False
    return False


_DUMMY_HASH = hash_password(secrets.token_urlsafe(16))


# ------------------------------------------------------------ user records
def public_user(record: dict[str, Any]) -> dict[str, str]:
    """The safe subset of a user record (never includes the password hash)."""
    return {key: str(record.get(key, "")) for key in
            ("user_id", "full_name", "email", "username", "created_at")}


def register_user(store: UserStore, full_name: str, email: str, username: str,
                  password: str, confirm: str) -> AuthResult:
    """Validate and save a new account. The password is hashed; nothing else is kept."""
    errors = validate_registration(full_name, email, username, password, confirm)
    if errors:
        return AuthResult(False, errors=errors)
    record = {
        "user_id": str(uuid.uuid4()),
        "full_name": " ".join(full_name.split()),
        "email": normalize_email(email),
        "username": normalize_username(username),
        "password_hash": hash_password(password),
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    try:
        store.add_user(record)
    except DuplicateUserError as exc:
        label = "Username" if exc.field == "username" else "Email address"
        return AuthResult(False, errors={exc.field: f"{label} is already registered."})
    except UserStoreError as exc:
        return AuthResult(False, errors={"form": str(exc)})
    return AuthResult(True, user=public_user(record))


def authenticate(store: UserStore, identifier: str, password: str) -> AuthResult:
    """Verify a login. Failures use one generic message so accounts cannot be probed."""
    if not str(identifier or "").strip() or not password:
        return AuthResult(False, errors={"form": "Enter your username or email and password."})
    try:
        record = store.find_by_login(normalize_identifier(identifier))
    except UserStoreError as exc:
        return AuthResult(False, errors={"form": str(exc)})
    stored = record.get("password_hash", "") if record else _DUMMY_HASH
    valid = verify_password(stored, password)
    if record and valid:
        return AuthResult(True, user=public_user(record))
    return AuthResult(False, errors={"form": GENERIC_LOGIN_ERROR})


# ---------------------------------------------------------------- session
def is_authenticated(state: MutableMapping[str, Any]) -> bool:
    """True only when the session holds a logged-in user."""
    return bool(state.get("authenticated")) and isinstance(state.get("current_user"), dict)


def login_session(state: MutableMapping[str, Any], user: dict[str, Any]) -> None:
    """Mark the session as logged in. Only safe user fields are stored."""
    state["authenticated"] = True
    state["current_user"] = {key: user[key] for key in
                             ("user_id", "full_name", "email", "username") if key in user}
    state["auth_page"] = "login"


def logout_session(state: MutableMapping[str, Any]) -> None:
    """Remove everything from the session, then show the login page again."""
    for key in list(state.keys()):
        del state[key]
    state["authenticated"] = False
    state["current_user"] = None
    state["auth_page"] = "login"
