"""Registration page: same layout as login, with per-field validation messages."""

from __future__ import annotations

from typing import Any

import streamlit as st

from auth import UserStore, register_user
from auth.validators import MIN_PASSWORD_LENGTH
from ui.styles import auth_hero


def _show_login() -> None:
    """Callback: return to the login page (and forget the success banner)."""
    st.session_state["auth_page"] = "login"
    st.session_state.pop("register_done", None)


def _show_errors(slots: dict[str, Any], errors: dict[str, str]) -> None:
    """Put each message directly under its field."""
    for field, message in errors.items():
        if field in slots:
            slots[field].markdown(f'<div class="dsa-error" role="alert">⚠ {message}</div>',
                                  unsafe_allow_html=True)
    if "form" in errors:
        st.error(errors["form"])


def render(store: UserStore) -> None:
    """Draw the registration page. Registering never logs the user in automatically."""
    hero, card = st.columns([1.15, 1], gap="large")
    with hero:
        st.markdown(auth_hero(
            "Create your DSA Studio account",
            "Your account stays on this computer. Passwords are hashed and never stored "
            "in plain text."), unsafe_allow_html=True)
    with card:
        st.markdown("### Register")
        if st.session_state.get("register_done"):
            st.success("Your account was created. You can log in now.")
            if st.button("Go to Log in", key="reg_to_login", type="primary",
                         use_container_width=True):
                st.session_state["registered_notice"] = True
                _show_login()
                st.rerun()
            return
        slots: dict[str, Any] = {}
        with st.form("register_form"):
            values = {}
            values["full_name"] = st.text_input("Full name", key="reg_full_name",
                                                autocomplete="name")
            slots["full_name"] = st.empty()
            values["email"] = st.text_input("Email address", key="reg_email",
                                            autocomplete="email")
            slots["email"] = st.empty()
            values["username"] = st.text_input("Username", key="reg_username",
                                               autocomplete="username",
                                               help="3-32 letters, digits, '.', '_' or '-'.")
            slots["username"] = st.empty()
            values["password"] = st.text_input(
                "Password", type="password", key="reg_password", autocomplete="new-password",
                help=f"At least {MIN_PASSWORD_LENGTH} characters.")
            slots["password"] = st.empty()
            values["confirm"] = st.text_input("Confirm password", type="password",
                                              key="reg_confirm", autocomplete="new-password")
            slots["confirm"] = st.empty()
            submitted = st.form_submit_button("Create account", key="register_submit",
                                              type="primary",
                                              use_container_width=True)
        if submitted:
            with st.spinner("Creating your account..."):
                result = register_user(store, values["full_name"], values["email"],
                                       values["username"], values["password"],
                                       values["confirm"])
            if result.ok:
                st.session_state["register_done"] = True
                st.rerun()
            _show_errors(slots, result.errors)
        st.markdown("Already registered?")
        st.button("Back to Log in", key="goto_login", on_click=_show_login,
                  use_container_width=True)
