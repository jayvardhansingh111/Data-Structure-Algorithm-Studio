"""Validation and normalisation of registration and login fields (no UI code)."""

from __future__ import annotations

import re

MIN_PASSWORD_LENGTH = 12
MAX_PASSWORD_LENGTH = 128
MIN_USERNAME_LENGTH = 3
MAX_USERNAME_LENGTH = 32
MAX_NAME_LENGTH = 80
MAX_EMAIL_LENGTH = 254

_EMAIL = re.compile(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+")
_USERNAME = re.compile(r"[a-z0-9][a-z0-9._-]*")


def normalize_email(email: str) -> str:
    """Trim and lower-case an email so duplicates are detected regardless of case."""
    return str(email or "").strip().lower()


def normalize_username(username: str) -> str:
    """Trim and lower-case a username so duplicates are detected regardless of case."""
    return str(username or "").strip().lower()


def normalize_identifier(identifier: str) -> str:
    """Normalise a login identifier (an email if it contains ``@``, else a username)."""
    return normalize_email(identifier) if "@" in str(identifier or "") \
        else normalize_username(identifier)


def validate_full_name(name: str) -> str | None:
    """Return an error message, or None when the name is acceptable."""
    cleaned = str(name or "").strip()
    if not cleaned:
        return "Full name is required."
    if len(cleaned) > MAX_NAME_LENGTH:
        return f"Full name must be at most {MAX_NAME_LENGTH} characters."
    if any(ord(char) < 32 for char in cleaned):
        return "Full name contains invalid characters."
    return None


def validate_email(email: str) -> str | None:
    """Return an error message, or None when the (normalised) email looks valid."""
    cleaned = normalize_email(email)
    if not cleaned:
        return "Email address is required."
    if len(cleaned) > MAX_EMAIL_LENGTH or not _EMAIL.fullmatch(cleaned) or ".." in cleaned:
        return "Enter a valid email address, for example name@example.com."
    return None


def validate_username(username: str) -> str | None:
    """Return an error message, or None when the (normalised) username is acceptable."""
    cleaned = normalize_username(username)
    if not cleaned:
        return "Username is required."
    if not MIN_USERNAME_LENGTH <= len(cleaned) <= MAX_USERNAME_LENGTH:
        return (f"Username must be {MIN_USERNAME_LENGTH}-{MAX_USERNAME_LENGTH} characters long.")
    if not _USERNAME.fullmatch(cleaned):
        return ("Username may contain only letters, digits, '.', '_' and '-', "
                "and must start with a letter or digit.")
    return None


def validate_password(password: str) -> str | None:
    """Return an error message, or None when the password meets the policy."""
    if not password:
        return "Password is required."
    if len(password) < MIN_PASSWORD_LENGTH:
        return f"Password must be at least {MIN_PASSWORD_LENGTH} characters long."
    if len(password) > MAX_PASSWORD_LENGTH:
        return f"Password must be at most {MAX_PASSWORD_LENGTH} characters long."
    if password.strip() != password:
        return "Password must not start or end with a space."
    return None


def validate_registration(full_name: str, email: str, username: str,
                          password: str, confirm: str) -> dict[str, str]:
    """Check every registration field. Returns ``{field: message}`` (empty when valid)."""
    errors: dict[str, str] = {}
    checks = {
        "full_name": validate_full_name(full_name),
        "email": validate_email(email),
        "username": validate_username(username),
        "password": validate_password(password),
    }
    errors.update({field: message for field, message in checks.items() if message})
    if not confirm:
        errors["confirm"] = "Please confirm your password."
    elif password != confirm:
        errors["confirm"] = "Passwords do not match."
    return errors
