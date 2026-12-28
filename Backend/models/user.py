"""User model hierarchy demonstrating Inheritance, Encapsulation, Abstraction, and Polymorphism.

OOP Concepts Used:
- Abstraction: BaseModel defines the abstract contract to_dict() that subclasses must implement.
- Inheritance: BaseUser inherits from BaseModel; StandardUser and AdminUser inherit from BaseUser.
- Encapsulation: Sensitive attributes (__password, __failed_attempts, __locked_until) are private and exposed only via read-only @property getters and controlled methods.
- Polymorphism: AdminUser overrides get_permissions() to extend base permissions with admin capabilities.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any


MAX_FAILED_ATTEMPTS = 3
LOCKOUT_MINUTES = 5


class BaseModel:
    """Base class for all serializable models."""

    def to_dict(self) -> dict[str, Any]:
        raise NotImplementedError("Subclasses must implement to_dict().")


class BaseUser(BaseModel):
    """Base User class with encapsulated credentials and lockout state."""

    role: str = "user"

    def __init__(
        self,
        username: str,
        email: str,
        full_name: str,
        password: str,
        failed_attempts: int = 0,
        locked_until: str | None = None,
        created_at: str | None = None,
        last_login: str | None = None,
    ) -> None:
        self._username = username.strip()
        self._email = email.strip().lower()
        self._full_name = full_name.strip()
        # Private (encapsulated) sensitive attributes
        self.__password = password
        self.__failed_attempts = failed_attempts
        self.__locked_until = locked_until
        self._created_at = created_at or datetime.now(timezone.utc).isoformat()
        self._last_login = last_login

    # --- Encapsulated properties (read-only access) ---
    @property
    def username(self) -> str:
        return self._username

    @property
    def email(self) -> str:
        return self._email

    @property
    def full_name(self) -> str:
        return self._full_name

    @property
    def failed_attempts(self) -> int:
        return self.__failed_attempts

    @property
    def locked_until(self) -> str | None:
        return self.__locked_until

    @property
    def created_at(self) -> str:
        return self._created_at

    @property
    def last_login(self) -> str | None:
        return self._last_login

    # --- Password helpers (simple plaintext storage per project request) ---
    def verify_password(self, password: str) -> bool:
        """Check whether the provided password matches the stored password."""
        return password == self.__password

    def set_password(self, new_password: str) -> None:
        """Encapsulated password update."""
        self.__password = new_password
        self.reset_failed_attempts()

    # --- Account lockout state management ---
    def is_locked(self) -> bool:
        if not self.__locked_until:
            return False
        lock_time = datetime.fromisoformat(self.__locked_until)
        if datetime.now(timezone.utc) >= lock_time:
            self.reset_failed_attempts()
            return False
        return True

    def record_failed_attempt(self) -> int:
        """Increment failed attempts and lock account when threshold is reached."""
        self.__failed_attempts += 1
        if self.__failed_attempts >= MAX_FAILED_ATTEMPTS:
            unlock_at = datetime.now(timezone.utc) + timedelta(minutes=LOCKOUT_MINUTES)
            self.__locked_until = unlock_at.isoformat()
        return max(0, MAX_FAILED_ATTEMPTS - self.__failed_attempts)

    def reset_failed_attempts(self) -> None:
        self.__failed_attempts = 0
        self.__locked_until = None

    def mark_login_success(self) -> None:
        self.reset_failed_attempts()
        self._last_login = datetime.now(timezone.utc).isoformat()

    def get_permissions(self) -> list[str]:
        return ["view_profile", "view_own_logs"]

    def to_dict(self) -> dict[str, Any]:
        return {
            "username": self._username,
            "email": self._email,
            "full_name": self._full_name,
            "role": self.role,
            "password": self.__password,
            "failed_attempts": self.__failed_attempts,
            "locked_until": self.__locked_until,
            "created_at": self._created_at,
            "last_login": self._last_login,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "BaseUser":
        role = data.get("role", "user")
        target_cls = AdminUser if role == "admin" else StandardUser
        return target_cls(
            username=data["username"],
            email=data["email"],
            full_name=data.get("full_name", data["username"]),
            password=data.get("password", ""),
            failed_attempts=data.get("failed_attempts", 0),
            locked_until=data.get("locked_until"),
            created_at=data.get("created_at"),
            last_login=data.get("last_login"),
        )


class StandardUser(BaseUser):
    """Standard user inheriting from BaseUser."""

    role = "user"


class AdminUser(BaseUser):
    """Admin user inheriting from BaseUser with extended permissions."""

    role = "admin"

    def get_permissions(self) -> list[str]:
        return super().get_permissions() + ["view_all_logs", "unlock_accounts"]
