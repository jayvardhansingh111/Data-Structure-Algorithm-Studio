"""Login page: animated hero on the left, login card on the right."""

from __future__ import annotations

import time

import streamlit as st

from auth import UserStore, authenticate, login_session
from ui.styles import auth_hero

MAX_FAILED_ATTEMPTS = 5
LOCKOUT_SECONDS = 30


def _show_register() -> None:
    """Callback: switch to the registration page."""
    st.session_state["auth_page"] = "register"


def _seconds_locked() -> int:
    """Seconds left on this session's temporary lockout (0 when not locked)."""
    remaining = st.session_state.get("login_locked_until", 0) - time.time()
    return int(remaining) + 1 if remaining > 0 else 0


def _record_failure() -> None:
    """Count a failed attempt and lock the form briefly after too many."""
    failures = st.session_state.get("login_failures", 0) + 1
    st.session_state["login_failures"] = failures
    if failures >= MAX_FAILED_ATTEMPTS:
        st.session_state["login_failures"] = 0
        st.session_state["login_locked_until"] = time.time() + LOCKOUT_SECONDS


def render(store: UserStore) -> None:
    """Draw the login page and sign the user in when the credentials are valid."""
    hero, card = st.columns([1.15, 1], gap="large")
    with hero:
        st.markdown(auth_hero(
            "Welcome back to DSA Studio",
            "See sorting, searching and data structures run step by step, "
            "type in your own data and learn Big-O by experiment."), unsafe_allow_html=True)
    with card:
        st.markdown("### Log in")
        if st.session_state.pop("registered_notice", False):
            st.success("Account created. Log in with your new credentials.")
        locked = _seconds_locked()
        with st.form("login_form"):
            identifier = st.text_input("Username or email", key="login_identifier",
                                       autocomplete="username")
            password = st.text_input("Password", type="password", key="login_password",
                                     autocomplete="current-password")
            submitted = st.form_submit_button("Log in", key="login_submit", type="primary",
                                              use_container_width=True, disabled=locked > 0)
        if locked:
            st.warning(f"Too many failed attempts. Try again in about {locked} seconds.")
        if submitted:
            with st.spinner("Checking your credentials..."):
                result = authenticate(store, identifier, password)
            if result.ok and result.user:
                st.session_state.pop("login_failures", None)
                login_session(st.session_state, result.user)
                st.session_state["flash"] = f"Welcome back, {result.user['full_name']}!"
                st.rerun()
            else:
                _record_failure()
                st.error(result.message)
        st.markdown("New to DSA Studio?")
        st.button("Create an account", key="goto_register", on_click=_show_register,
                  use_container_width=True)
