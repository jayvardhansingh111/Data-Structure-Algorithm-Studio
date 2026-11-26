"""JSON user storage with atomic writes and a simple cross-platform write lock.

Intended for a local learning application, not a production authentication service.
"""

from __future__ import annotations

import contextlib
import json
import os
import tempfile
import time
from pathlib import Path
from typing import Any, Iterator

from auth.validators import normalize_email, normalize_username

ENV_VAR = "DSA_STUDIO_USERS_FILE"  # lets tests (or you) point the app at another file
DEFAULT_PATH = Path(__file__).resolve().parents[1] / "data" / "users.json"
LOCK_TIMEOUT_SECONDS = 5.0
STALE_LOCK_SECONDS = 30.0


class UserStoreError(RuntimeError):
    """The user database could not be read or written safely."""


class DuplicateUserError(UserStoreError):
    """A username or email is already registered. ``field`` says which one."""

    def __init__(self, field: str) -> None:
        super().__init__(f"{field} already registered")
        self.field = field


class UserStore:
    """Reads and writes ``users.json``. Every method re-reads the file, so it is safe
    to create one store per request."""

    def __init__(self, path: str | os.PathLike[str] | None = None) -> None:
        chosen = path if path is not None else os.environ.get(ENV_VAR) or DEFAULT_PATH
        self.path = Path(chosen)

    # ---------------------------------------------------------------- reading
    def initialize(self) -> None:
        """Create the data directory and an empty database if they are missing."""
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            if not self.path.exists():
                with self._lock():
                    if not self.path.exists():
                        self._write([])
        except OSError as exc:
            raise UserStoreError(f"Cannot prepare the user database: {exc}") from exc

    def load_users(self) -> list[dict[str, Any]]:
        """Return all user records. A missing file means no users yet.

        Raises:
            UserStoreError: if the file is unreadable or malformed. The file is never
                overwritten in that case, so nothing is lost.
        """
        if not self.path.exists():
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as exc:
            raise UserStoreError(f"Cannot read the user database: {exc}") from exc
        except json.JSONDecodeError as exc:
            raise UserStoreError("The user database is malformed JSON.") from exc
        users = data.get("users") if isinstance(data, dict) else None
        if not isinstance(users, list) or not all(isinstance(u, dict) for u in users):
            raise UserStoreError("The user database has an unexpected structure.")
        return users

    def find_by_login(self, identifier: str) -> dict[str, Any] | None:
        """Find a user by (normalised) username or email."""
        key = str(identifier or "").strip().lower()
        for user in self.load_users():
            if key in (user.get("username"), user.get("email")):
                return user
        return None

    def username_exists(self, username: str) -> bool:
        """True if the (normalised) username is registered."""
        wanted = normalize_username(username)
        return any(u.get("username") == wanted for u in self.load_users())

    def email_exists(self, email: str) -> bool:
        """True if the (normalised) email is registered."""
        wanted = normalize_email(email)
        return any(u.get("email") == wanted for u in self.load_users())

    # ---------------------------------------------------------------- writing
    def add_user(self, record: dict[str, Any]) -> None:
        """Append ``record`` while holding the write lock.

        Raises:
            DuplicateUserError: if the username or email is already taken.
            UserStoreError: if the database cannot be read or written.
        """
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self._lock():
                users = self.load_users()
                if any(u.get("username") == record["username"] for u in users):
                    raise DuplicateUserError("username")
                if any(u.get("email") == record["email"] for u in users):
                    raise DuplicateUserError("email")
                self._write([*users, record])
        except OSError as exc:
            raise UserStoreError(f"Cannot save the user database: {exc}") from exc

    def _write(self, users: list[dict[str, Any]]) -> None:
        """Write atomically: temp file in the same folder, then replace."""
        payload = json.dumps({"users": users}, indent=2, ensure_ascii=False)
        handle, temp_name = tempfile.mkstemp(dir=self.path.parent, suffix=".tmp")
        try:
            with os.fdopen(handle, "w", encoding="utf-8") as temp:
                temp.write(payload)
            os.replace(temp_name, self.path)
        except OSError:
            with contextlib.suppress(OSError):
                os.unlink(temp_name)
            raise

    @contextlib.contextmanager
    def _lock(self) -> Iterator[None]:
        """Exclusive lock using an ``O_EXCL`` lock file (works on Windows and Linux)."""
        lock_path = self.path.with_suffix(self.path.suffix + ".lock")
        deadline = time.monotonic() + LOCK_TIMEOUT_SECONDS
        while True:
            try:
                descriptor = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.close(descriptor)
                break
            except FileExistsError:
                with contextlib.suppress(OSError):
                    if time.time() - lock_path.stat().st_mtime > STALE_LOCK_SECONDS:
                        lock_path.unlink()
                        continue
                if time.monotonic() > deadline:
                    raise UserStoreError("The user database is busy. Please try again.")
                time.sleep(0.05)
        try:
            yield
        finally:
            with contextlib.suppress(OSError):
                lock_path.unlink()
