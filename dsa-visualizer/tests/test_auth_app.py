"""End-to-end tests of login, registration, the guard and the dashboard cards (AppTest)."""

from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

from ui.dashboard import CARDS  # noqa: E402

APP = str(Path(__file__).resolve().parents[1] / "app.py")
PASSWORD = "correct horse battery"  # test-only value


@pytest.fixture(autouse=True)
def isolated_user_file(tmp_path, monkeypatch):
    monkeypatch.setenv("DSA_STUDIO_USERS_FILE", str(tmp_path / "users.json"))


def fresh() -> AppTest:
    return AppTest.from_file(APP, default_timeout=60).run()


def register(at: AppTest, username="ada", email="ada@example.com", password=PASSWORD,
             confirm=PASSWORD) -> AppTest:
    at.button(key="goto_register").click().run()
    at.text_input(key="reg_full_name").set_value("Ada Lovelace")
    at.text_input(key="reg_email").set_value(email)
    at.text_input(key="reg_username").set_value(username)
    at.text_input(key="reg_password").set_value(password)
    at.text_input(key="reg_confirm").set_value(confirm)
    return at.button(key="register_submit").click().run()


def log_in(at: AppTest, identifier="ada", password=PASSWORD) -> AppTest:
    at.text_input(key="login_identifier").set_value(identifier)
    at.text_input(key="login_password").set_value(password)
    return at.button(key="login_submit").click().run()


def test_unauthenticated_visitors_see_only_the_login_page():
    at = fresh()
    assert not at.exception and at.session_state["authenticated"] is False
    assert not at.sidebar.radio  # no navigation, so no protected content
    assert at.text_input(key="login_identifier")


def test_query_parameter_cannot_bypass_the_guard():
    at = AppTest.from_file(APP, default_timeout=60)
    at.query_params["page"] = "sorting-visualizer"
    at.run()
    assert not at.sidebar.radio and not at.exception


def test_forged_flag_without_a_user_does_not_log_in():
    at = AppTest.from_file(APP, default_timeout=60)
    at.session_state["authenticated"] = True
    at.run()
    assert not at.sidebar.radio


def test_register_then_login_then_logout():
    at = register(fresh())
    assert "account was created" in " ".join(e.value for e in at.success)
    assert not at.sidebar.radio  # registering does not log in
    at.button(key="reg_to_login").click().run()
    log_in(at)
    assert at.session_state["authenticated"] is True
    assert at.sidebar.radio(key="navigation").value == "Dashboard"
    assert "Welcome back, Ada" in " ".join(m.value for m in at.markdown)
    assert "password" not in str(at.session_state["current_user"]).lower()

    at.sidebar.button(key="logout").click().run()
    assert at.session_state["authenticated"] is False
    assert at.session_state["current_user"] is None
    assert not at.sidebar.radio and at.text_input(key="login_identifier")


def test_wrong_credentials_show_one_generic_message():
    at = register(fresh())
    at.button(key="reg_to_login").click().run()
    log_in(at, "ada", "wrong password!!")
    assert "Invalid username/email or password." in " ".join(e.value for e in at.error)
    log_in(at, "nobody", PASSWORD)
    assert "Invalid username/email or password." in " ".join(e.value for e in at.error)
    assert at.session_state["authenticated"] is False


def test_registration_errors_appear_next_to_fields():
    at = register(fresh(), username="a", email="nope", password="short", confirm="other")
    shown = " ".join(m.value for m in at.markdown)
    for text in ("valid email", "Username must be", "at least 12", "do not match"):
        assert text in shown
    assert not at.exception


def test_duplicate_registration_is_refused():
    first = register(fresh())
    assert first.session_state["register_done"]
    second = register(fresh(), username="ADA", email="other@example.com")
    assert "already registered" in " ".join(m.value for m in second.markdown)


def signed_in() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=60)
    at.session_state["authenticated"] = True
    at.session_state["current_user"] = {"user_id": "1", "full_name": "Test User",
                                        "email": "t@example.com", "username": "tester"}
    return at.run()


@pytest.mark.parametrize("card", CARDS, ids=lambda card: card.page)
def test_each_dashboard_card_opens_its_page_and_syncs_the_sidebar(card):
    at = signed_in()
    key = "open_" + card.page.lower().replace(" ", "_")
    at.button(key=key).click().run()
    assert not at.exception
    assert at.session_state["navigation"] == card.page
    assert at.sidebar.radio(key="navigation").value == card.page
    at.button(key="back_home").click().run()
    assert at.sidebar.radio(key="navigation").value == "Dashboard"


def test_dashboard_shows_exactly_five_cards_and_honest_stats():
    at = signed_in()
    open_buttons = [b for b in at.button if str(b.key).startswith("open_")]
    assert len(open_buttons) == 5
    assert [m.value for m in at.metric][:3] == ["6", "2", "5"]


def test_hero_button_opens_the_sorting_visualizer():
    at = signed_in()
    at.button(key="hero_cta").click().run()
    assert at.sidebar.radio(key="navigation").value == "Sorting Visualizer"
