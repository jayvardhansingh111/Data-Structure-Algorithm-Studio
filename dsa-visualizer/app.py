"""DSA Studio entry point.  Run with:  python -m streamlit run app.py"""

import streamlit as st

st.set_page_config(page_title="DSA Studio", page_icon="🧠", layout="wide")

from auth import UserStore, is_authenticated, logout_session  # noqa: E402
from ui import (  # noqa: E402  (must come after set_page_config)
    complexity_page,
    dashboard,
    learning_page,
    login_page,
    register_page,
    searching_page,
    sorting_page,
    structures_page,
)
from ui.navigation import (  # noqa: E402
    COMPLEXITY,
    HOME,
    LEARNING,
    PAGE_NAMES,
    SEARCHING,
    SLUGS,
    SORTING,
    STRUCTURES,
    go_to,
    page_for_slug,
)
from ui.styles import apply_theme  # noqa: E402

PAGES = {
    SORTING: sorting_page.render,
    SEARCHING: searching_page.render,
    STRUCTURES: structures_page.render,
    COMPLEXITY: complexity_page.render,
    LEARNING: learning_page.render,
}


def init_session() -> None:
    """Make sure the session always has the authentication keys."""
    st.session_state.setdefault("authenticated", False)
    st.session_state.setdefault("current_user", None)
    st.session_state.setdefault("auth_page", "login")


def _logout() -> None:
    """Callback: clear the whole session and return to the login page."""
    logout_session(st.session_state)


def render_sidebar(user: dict) -> str:
    """Draw the sidebar (navigation, user, logout) and return the chosen page."""
    if "navigation" not in st.session_state:
        st.session_state["navigation"] = page_for_slug(st.query_params.get("page")) or HOME
    st.sidebar.markdown("### ◆ DSA Studio")
    choice = st.sidebar.radio("Navigate", PAGE_NAMES, key="navigation")
    st.sidebar.divider()
    st.sidebar.caption(
        f"Signed in as **{user.get('full_name', '')}** (@{user.get('username', '')})")
    st.sidebar.button("Logout", key="logout", on_click=_logout, use_container_width=True)
    st.sidebar.caption("Algorithms are implemented from scratch in Python.")
    if st.query_params.get("page") != SLUGS[choice]:
        st.query_params["page"] = SLUGS[choice]
    return choice


def render_app(user: dict) -> None:
    """The protected application: only called after the authentication guard passes."""
    choice = render_sidebar(user)
    flash = st.session_state.pop("flash", None)
    if flash:
        st.toast(flash, icon="👋")
    if choice == HOME:
        dashboard.render(user)
        return
    st.button("← Back to Dashboard", key="back_home", on_click=go_to, args=(HOME,))
    PAGES[choice]()


def main() -> None:
    """Guard: show Login/Register until the user signs in, then the application."""
    init_session()
    apply_theme()
    if not is_authenticated(st.session_state):
        store = UserStore()
        if st.session_state["auth_page"] == "register":
            register_page.render(store)
        else:
            login_page.render(store)
        return
    render_app(st.session_state["current_user"])


main()
