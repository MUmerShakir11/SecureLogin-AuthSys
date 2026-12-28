"""Root entry point that wires Backend and Frontend together.

OOP Concepts Used:
- Composition / Dependency Injection: Instantiates StorageService, injects it into AuthService, and injects AuthService into AuthApp.
"""

from Backend.services.auth_service import AuthService
from Backend.services.storage_service import StorageService
from Frontend.main import AuthApp

def main() -> None:
    storage = StorageService()
    auth_service = AuthService(storage=storage)
    app = AuthApp(auth_service=auth_service)
    app.run()


if __name__ == "__main__":
    main()
