"""Authentication service handling registration, login, lockout, and audit logs.

OOP Concepts Used:
- Composition: AuthService holds a StorageService instance to delegate JSON file handling.
- Encapsulation: Session state (_current_user) and helper methods (_log_event, _get_all_users, _save_all_users) are private/protected.
- Polymorphism: Works uniformly with both StandardUser and AdminUser objects via BaseUser.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any

from Backend.exceptions import (
    AccountLockedError,
    InvalidCredentialsError,
    UserAlreadyExistsError,
    ValidationError,
)
from Backend.models.user import AdminUser, BaseUser, StandardUser
from Backend.services.storage_service import StorageService


EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class AuthService:
    """Core authentication business logic using StorageService and User models."""

    def __init__(self, storage: StorageService | None = None) -> None:
        self._storage = storage or StorageService()
        self._current_user: BaseUser | None = None
        self._ensure_default_admin()

    def _ensure_default_admin(self) -> None:
        """Create a default admin account in JSON storage if none exists."""
        users = self._get_all_users()
        if any(u.role == "admin" for u in users):
            return
        admin = AdminUser(
            username="admin",
            email="admin@system.local",
            full_name="System Administrator",
            password="Admin@123",
        )
        users.append(admin)
        self._save_all_users(users)
        self._log_event(admin.username, "SEED", "SUCCESS", "Default admin account created")

    @property
    def current_user(self) -> BaseUser | None:
        return self._current_user

    def _get_all_users(self) -> list[BaseUser]:
        return [BaseUser.from_dict(record) for record in self._storage.load_users()]

    def _save_all_users(self, users: list[BaseUser]) -> None:
        self._storage.save_users([u.to_dict() for u in users])

    def _log_event(self, username: str, event: str, status: str, detail: str = "") -> None:
        self._storage.append_log(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "username": username,
                "event": event,
                "status": status,
                "detail": detail,
            }
        )

    @staticmethod
    def validate_registration(full_name: str, username: str, email: str, password: str) -> None:
        if len(full_name.strip()) < 2:
            raise ValidationError("Full name must be at least 2 characters.")
        if len(username.strip()) < 3 or " " in username.strip():
            raise ValidationError("Username must be at least 3 characters without spaces.")
        if not EMAIL_REGEX.match(email.strip()):
            raise ValidationError("Please enter a valid email address.")
        if len(password) < 6:
            raise ValidationError("Password must be at least 6 characters long.")

    def register(
        self,
        full_name: str,
        username: str,
        email: str,
        password: str,
        role: str = "user",
    ) -> BaseUser:
        self.validate_registration(full_name, username, email, password)
        users = self._get_all_users()
        uname = username.strip().lower()
        mail = email.strip().lower()

        for existing in users:
            if existing.username.lower() == uname:
                raise UserAlreadyExistsError(f"Username '{username.strip()}' is already taken.")
            if existing.email == mail:
                raise UserAlreadyExistsError(f"Email '{mail}' is already registered.")

        user_cls = AdminUser if role == "admin" else StandardUser
        new_user = user_cls(
            username=username.strip(),
            email=mail,
            full_name=full_name.strip(),
            password=password,
        )
        users.append(new_user)
        self._save_all_users(users)
        self._log_event(new_user.username, "REGISTER", "SUCCESS", f"Role: {new_user.role}")
        return new_user


    def update_user(
        self,
        username: str,
        full_name: str,
        email: str,
        role: str,
        new_username: str | None = None,
        actor: str = "admin",
    ) -> BaseUser:
        """Update an existing user's full name, username, email, and role."""
        clean_name = full_name.strip()
        clean_email = email.strip().lower()
        clean_username = (new_username if new_username is not None else username).strip()
        if len(clean_name) < 2:
            raise ValidationError("Full name must be at least 2 characters.")
        if len(clean_username) < 3 or " " in clean_username:
            raise ValidationError("Username must be at least 3 characters without spaces.")
        if not EMAIL_REGEX.match(clean_email):
            raise ValidationError("Please enter a valid email address.")

        users = self._get_all_users()
        idx = next((i for i, u in enumerate(users) if u.username.lower() == username.strip().lower()), None)
        if idx is None:
            raise ValidationError(f"User '{username}' not found.")

        for i, existing in enumerate(users):
            if i != idx and existing.username.lower() == clean_username.lower():
                raise UserAlreadyExistsError(f"Username '{clean_username}' is already taken.")
            if i != idx and existing.email == clean_email:
                raise UserAlreadyExistsError(f"Email '{clean_email}' is already registered.")

        old = users[idx]
        target_cls = AdminUser if role == "admin" else StandardUser
        updated = target_cls(
            username=clean_username,
            email=clean_email,
            full_name=clean_name,
            password=old.to_dict()["password"],
            failed_attempts=old.failed_attempts,
            locked_until=old.locked_until,
            created_at=old.created_at,
            last_login=old.last_login,
        )
        users[idx] = updated
        if self._current_user and self._current_user.username.lower() == old.username.lower():
            self._current_user = updated
        self._save_all_users(users)
        detail = f"Updated by {actor} (role: {updated.role})"
        if clean_username != old.username:
            detail = f"Renamed from {old.username} to {clean_username} by {actor} (role: {updated.role})"
        self._log_event(updated.username, "UPDATE_USER", "SUCCESS", detail)
        return updated

    def login(self, identifier: str, password: str) -> BaseUser:
        ident = identifier.strip().lower()
        if not ident or not password:
            raise ValidationError("Please enter both username/email and password.")

        users = self._get_all_users()
        target = next(
            (u for u in users if u.username.lower() == ident or u.email == ident),
            None,
        )

        if target is None:
            self._log_event(identifier.strip(), "LOGIN", "FAILED", "User not found")
            raise InvalidCredentialsError("Invalid username/email or password.")

        if target.is_locked():
            self._log_event(target.username, "LOGIN", "BLOCKED", f"Locked until {target.locked_until}")
            raise AccountLockedError(
                "Account is temporarily locked due to too many failed attempts.",
                locked_until=target.locked_until or "",
            )

        if not target.verify_password(password):
            remaining = target.record_failed_attempt()
            self._save_all_users(users)
            if target.is_locked():
                self._log_event(target.username, "LOCKOUT", "LOCKED", f"Until {target.locked_until}")
                raise AccountLockedError(
                    "Account locked for 5 minutes after 3 failed login attempts.",
                    locked_until=target.locked_until or "",
                )
            self._log_event(
                target.username,
                "LOGIN",
                "FAILED",
                f"Wrong password ({remaining} attempts left)",
            )
            raise InvalidCredentialsError(
                f"Invalid password. {remaining} attempt(s) remaining before lockout.",
                remaining_attempts=remaining,
            )

        target.mark_login_success()
        self._save_all_users(users)
        self._current_user = target
        self._log_event(target.username, "LOGIN", "SUCCESS", "Authenticated successfully")
        return target

    def logout(self) -> None:
        if self._current_user:
            self._log_event(self._current_user.username, "LOGOUT", "SUCCESS", "User signed out")
            self._current_user = None

    def get_recent_logs(self, username: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
        logs = self._storage.load_logs()
        if username:
            logs = [entry for entry in logs if entry.get("username", "").lower() == username.lower()]
        return list(reversed(logs[-limit:]))

    # --- Admin user management ---
    def list_users(self) -> list[BaseUser]:
        """Return all users for the admin management table."""
        return self._get_all_users()

    def delete_user(self, username: str, actor: str = "admin") -> None:
        """Delete a user account (prevents deleting the currently logged-in user)."""
        target_name = username.strip().lower()
        if self._current_user and self._current_user.username.lower() == target_name:
            raise ValidationError("You cannot delete your own active admin account.")

        users = self._get_all_users():
        remaining = [u for u in users if u.username.lower() != target_name]
        if len(remaining) == len(users):
            raise ValidationError(f"User '{username}' not found.")

        self._save_all_users(remaining)
        self._log_event(username, "DELETE_USER", "SUCCESS", f"Deleted by {actor}")

    def reset_password(self, username: str, new_password: str, actor: str = "admin") -> None:
        """Reset a user's password and clear any active lockout."""
        if len(new_password) < 6:
            raise ValidationError("New password must be at least 6 characters long.")

        users = self._get_all_users()
        target = next((u for u in users if u.username.lower() == username.strip().lower()), None)
        if target is None:
            raise ValidationError(f"User '{username}' not found.")

        target.set_password(new_password)
        self._save_all_users(users)
        self._log_event(target.username, "PWD_RESET", "SUCCESS", f"Reset by {actor}")

    def unlock_user(self, username: str, actor: str = "admin") -> None:
        """Unlock a locked user account and reset failed attempts."""
        users = self._get_all_users()
        target = next((u for u in users if u.username.lower() == username.strip().lower()), None)
        if target is None:
            raise ValidationError(f"User '{username}' not found.")

        target.reset_failed_attempts()
        self._save_all_users(users)
        self._log_event(target.username, "UNLOCK", "SUCCESS", f"Unlocked by {actor}")


    def change_password(self, username: str, current_password: str, new_password: str) -> None:
        """Allow a user to change their own password after verifying the current one."""
        if not current_password or not new_password:
            raise ValidationError("Please fill in both current and new password.")
        if len(new_password) < 6:
            raise ValidationError("New password must be at least 6 characters long.")

        users = self._get_all_users()
        target = next((u for u in users if u.username.lower() == username.strip().lower()), None)
        if target is None:
            raise ValidationError(f"User '{username}' not found.")
        if not target.verify_password(current_password):
            self._log_event(target.username, "PWD_CHANGE", "FAILED", "Incorrect current password")
            raise InvalidCredentialsError("Current password is incorrect.")

        target.set_password(new_password)
        self._save_all_users(users)
        self._log_event(target.username, "PWD_CHANGE", "SUCCESS", "Password changed by user")
