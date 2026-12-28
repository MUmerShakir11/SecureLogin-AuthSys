"""Custom exception hierarchy demonstrating OOP Inheritance.

OOP Concepts Used:
- Inheritance: All custom exceptions inherit from AuthError (which inherits from Python's built-in Exception).
- Encapsulation: InvalidCredentialsError and AccountLockedError bundle error state (remaining_attempts, locked_until).
- Polymorphism: Different error subclasses can be caught uniformly as AuthError.
"""


class AuthError(Exception):
    """Base exception for all authentication errors."""


class ValidationError(AuthError):
    """Raised when user input fails validation rules."""


class UserAlreadyExistsError(AuthError):
    """Raised when attempting to register a duplicate username or email."""


class InvalidCredentialsError(AuthError):
    """Raised when username/email or password is incorrect."""

    def __init__(self, message: str, remaining_attempts: int = 0) -> None:
        super().__init__(message)
        self.remaining_attempts = remaining_attempts


class AccountLockedError(AuthError):
    """Raised when attempting to log into a locked account."""

    def __init__(self, message: str, locked_until: str = "") -> None:
        super().__init__(message)
        self.locked_until = locked_until
