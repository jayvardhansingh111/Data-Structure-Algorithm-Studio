"""Local authentication for DSA Studio (registration, login, JSON user storage)."""

from auth.auth_service import (
    AuthResult,
    authenticate,
    hash_password,
    is_authenticated,
    login_session,
    logout_session,
    register_user,
    verify_password,
)
from auth.user_store import DuplicateUserError, UserStore, UserStoreError

__all__ = [
    "AuthResult", "DuplicateUserError", "UserStore", "UserStoreError", "authenticate",
    "hash_password", "is_authenticated", "login_session", "logout_session",
    "register_user", "verify_password",
]
