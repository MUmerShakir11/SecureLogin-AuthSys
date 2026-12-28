"""Frontend runner managing window lifecycle and screen transitions."""

from __future__ import annotations

import tkinter as tk

from Backend.models.user import BaseUser
from Backend.services.auth_service import AuthService
from Frontend.dashboard import DashboardScreen
from Frontend.login import LoginScreen
from Frontend.register import RegisterScreen
from Frontend.splash import SplashScreen
from Frontend.themes import Theme


class AuthApp:
    """Main Tkinter application controller."""

    def __init__(self, auth_service: AuthService) -> None:
        self._auth = auth_service
        self._root = tk.Tk()
        self._root.title("Secure Login & Authentication System")
        self._root.geometry("900x620")
        self._root.minsize(780, 560)
        self._root.configure(bg=Theme.BG_APP)
        self._current_screen: tk.Frame | None = None
        self._center_window(900, 620)
        self.show_splash()

    def _center_window(self, width: int, height: int) -> None:
        screen_w = self._root.winfo_screenwidth()
        screen_h = self._root.winfo_screenheight()
        x = (screen_w - width) // 2
        y = (screen_h - height) // 2
        self._root.geometry(f"{width}x{height}+{x}+{y}")

    def _swap_screen(self, screen: tk.Frame) -> None:
        if self._current_screen is not None:
            self._current_screen.destroy()
        self._current_screen = screen
        self._current_screen.pack(fill="both", expand=True)

    def show_splash(self) -> None:
        self._swap_screen(SplashScreen(self._root, on_complete=self.show_login))

    def show_login(self) -> None:
        self._swap_screen(
            LoginScreen(
                self._root,
                auth_service=self._auth,
                on_login_success=self.show_dashboard,
                on_go_register=self.show_register,
            )
        )

    def show_register(self) -> None:
        self._swap_screen(
            RegisterScreen(
                self._root,
                auth_service=self._auth,
                on_register_success=self.show_login,
                on_go_login=self.show_login,
            )
        )

    def show_dashboard(self, user: BaseUser) -> None:
        self._swap_screen(
            DashboardScreen(
                self._root,
                auth_service=self._auth,
                user=user,
                on_logout=self.show_login,
            )
        )

    def run(self) -> None:
        self._root.mainloop()
