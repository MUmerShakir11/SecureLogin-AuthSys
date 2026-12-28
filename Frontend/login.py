"""Modern centered card Login screen over a full-screen background image."""

from __future__ import annotations

import tkinter as tk
from typing import Callable

from Backend.exceptions import AccountLockedError, AuthError, InvalidCredentialsError
from Backend.models.user import BaseUser
from Backend.services.auth_service import AuthService
from Frontend.themes import Theme, attach_background_image


class LoginScreen(tk.Frame):
    """Unified centered card (branding + login form) over full-screen background."""

    def __init__(
        self,
        parent: tk.Misc,
        auth_service: AuthService,
        on_login_success: Callable[[BaseUser], None],
        on_go_register: Callable[[], None],
    ) -> None:
        super().__init__(parent, bg=Theme.BG_APP)
        self._auth = auth_service
        self._on_login_success = on_login_success
        self._on_go_register = on_go_register
        self._show_password = False
        self._build_ui()

    def _build_ui(self) -> None:
        # Full-screen background photo
        attach_background_image(self)

        # Single centered card holding BOTH left branding and right login form
        shell = tk.Frame(
            self,
            bg=Theme.BG_SURFACE,
            highlightbackground="#475569",
            highlightthickness=1,
        )
        shell.place(relx=0.95, rely=0.5, anchor="e", width=740, height=460)

        # Left branding section inside the card
        brand_panel = tk.Frame(shell, bg=Theme.BG_SIDEBAR, width=320)
        brand_panel.pack(side="left", fill="y")
        brand_panel.pack_propagate(False)

        brand_inner = tk.Frame(brand_panel, bg=Theme.BG_SIDEBAR, padx=32)
        brand_inner.place(relx=0, rely=0.5, anchor="w", relwidth=1.0)

        logo_canvas = tk.Canvas(brand_inner, width=52, height=52, bg=Theme.BG_SIDEBAR, highlightthickness=0)
        logo_canvas.create_polygon(26, 3, 47, 11, 43, 33, 26, 49, 9, 33, 5, 11, fill=Theme.PRIMARY, outline="#60A5FA", width=2)
        logo_canvas.create_rectangle(19, 24, 33, 36, fill=Theme.TEXT_LIGHT, outline="")
        logo_canvas.create_arc(20, 15, 32, 29, start=0, extent=180, style="arc", outline=Theme.TEXT_LIGHT, width=3)
        logo_canvas.pack(anchor="w", pady=(0, 10))

        tk.Label(
            brand_inner,
            text="Secure Login &\nAuth System",
            font=(Theme.FONT_FAMILY, 20, "bold"),
            bg=Theme.BG_SIDEBAR,
            fg=Theme.TEXT_LIGHT,
            justify="left",
        ).pack(anchor="w", pady=(0, 8))

        tk.Label(
            brand_inner,
            text="Object-Oriented Python authentication\nwith clean local JSON storage.",
            font=Theme.FONT_SMALL,
            bg=Theme.BG_SIDEBAR,
            fg="#94A3B8",
            justify="left",
        ).pack(anchor="w", pady=(0, 20))

        features = [
            "✓  3-Strike Automatic Account Lockout",
            "✓  Role-Based Access (Admin & User)",
            "✓  User Password Change Support",
            "✓  Real-Time JSON Audit Logging",
        ]
        for feat in features:
            tk.Label(
                brand_inner,
                text=feat,
                font=Theme.FONT_SMALL,
                bg=Theme.BG_SIDEBAR,
                fg="#CBD5E1",
                anchor="w",
            ).pack(anchor="w", pady=4)

        # Right login form section inside the card
        card = tk.Frame(shell, bg=Theme.BG_SURFACE, padx=34, pady=20)
        card.pack(side="left", fill="both", expand=True)

        tk.Label(
            card,
            text="SIGN IN",
            font=(Theme.FONT_FAMILY, 9, "bold"),
            bg=Theme.BG_SURFACE,
            fg=Theme.PRIMARY,
        ).pack(anchor="w", pady=(10, 0))

        tk.Label(
            card,
            text="Welcome Back",
            font=(Theme.FONT_FAMILY, 21, "bold"),
            bg=Theme.BG_SURFACE,
            fg=Theme.TEXT_PRIMARY,
        ).pack(anchor="w", pady=(2, 4))

        tk.Label(
            card,
            text="Enter your credentials to access your dashboard",
            font=Theme.FONT_SMALL,
            bg=Theme.BG_SURFACE,
            fg=Theme.TEXT_MUTED,
        ).pack(anchor="w", pady=(0, 22))

        tk.Label(
            card,
            text="Username or Email",
            font=Theme.FONT_SUBHEADING,
            bg=Theme.BG_SURFACE,
            fg=Theme.TEXT_SECONDARY,
        ).pack(anchor="w", pady=(0, 4))

        self._identifier_var = tk.StringVar()
        self._identifier_entry = tk.Entry(
            card,
            textvariable=self._identifier_var,
            font=Theme.FONT_BODY,
            bg=Theme.BG_INPUT,
            fg=Theme.TEXT_PRIMARY,
            relief="flat",
            highlightbackground=Theme.BORDER,
            highlightcolor=Theme.PRIMARY,
            highlightthickness=1,
        )
        self._identifier_entry.pack(fill="x", ipady=9, pady=(0, 14))
        self._identifier_entry.focus_set()

        tk.Label(
            card,
            text="Password",
            font=Theme.FONT_SUBHEADING,
            bg=Theme.BG_SURFACE,
            fg=Theme.TEXT_SECONDARY,
        ).pack(anchor="w", pady=(0, 4))

        pw_row = tk.Frame(card, bg=Theme.BG_SURFACE)
        pw_row.pack(fill="x", pady=(0, 12))

        self._password_var = tk.StringVar()
        self._password_entry = tk.Entry(
            pw_row,
            textvariable=self._password_var,
            show="*",
            font=Theme.FONT_BODY,
            bg=Theme.BG_INPUT,
            fg=Theme.TEXT_PRIMARY,
            relief="flat",
            highlightbackground=Theme.BORDER,
            highlightcolor=Theme.PRIMARY,
            highlightthickness=1,
        )
        self._password_entry.pack(side="left", fill="x", expand=True, ipady=9)
        self._password_entry.bind("<Return>", lambda _e: self._handle_login())

        self._toggle_btn = tk.Button(
            pw_row,
            text="Show",
            font=Theme.FONT_SMALL,
            bg=Theme.BG_INPUT,
            fg=Theme.TEXT_SECONDARY,
            relief="flat",
            cursor="hand2",
            command=self._toggle_password,
            padx=12,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
        )
        self._toggle_btn.pack(side="left", padx=(6, 0), ipady=7)

        self._feedback_label = tk.Label(
            card,
            text="",
            font=Theme.FONT_SMALL,
            bg=Theme.BG_SURFACE,
            fg=Theme.ERROR,
            wraplength=350,
            justify="left",
        )
        self._feedback_label.pack(anchor="w", pady=(0, 12))

        login_btn = tk.Button(
            card,
            text="Sign In  →",
            font=Theme.FONT_BUTTON,
            bg=Theme.PRIMARY,
            fg=Theme.TEXT_LIGHT,
            activebackground=Theme.PRIMARY_HOVER,
            activeforeground=Theme.TEXT_LIGHT,
            relief="flat",
            cursor="hand2",
            command=self._handle_login,
            pady=11,
        )
        login_btn.pack(fill="x", pady=(0, 18))

        divider = tk.Frame(card, bg=Theme.BORDER, height=1)
        divider.pack(fill="x", pady=(0, 14))

        footer = tk.Frame(card, bg=Theme.BG_SURFACE)
        footer.pack()
        tk.Label(
            footer,
            text="Don't have an account?",
            font=Theme.FONT_SMALL,
            bg=Theme.BG_SURFACE,
            fg=Theme.TEXT_MUTED,
        ).pack(side="left")
        tk.Button(
            footer,
            text="Create Account",
            font=(Theme.FONT_FAMILY, 9, "bold"),
            bg=Theme.BG_SURFACE,
            fg=Theme.PRIMARY,
            activebackground=Theme.BG_SURFACE,
            relief="flat",
            cursor="hand2",
            command=self._on_go_register,
            padx=4,
        ).pack(side="left")

    def _toggle_password(self) -> None:
        self._show_password = not self._show_password
        self._password_entry.config(show="" if self._show_password else "*")
        self._toggle_btn.config(text="Hide" if self._show_password else "Show")

    def _handle_login(self) -> None:
        try:
            user = self._auth.login(self._identifier_var.get(), self._password_var.get())
            self._feedback_label.config(text="", fg=Theme.SUCCESS)
            self._on_login_success(user)
        except AccountLockedError as exc:
            self._feedback_label.config(text=f"LOCKED: {exc}", fg=Theme.WARNING)
        except (InvalidCredentialsError, AuthError) as exc:
            self._feedback_label.config(text=str(exc), fg=Theme.ERROR)
