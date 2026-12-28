"""Modern centered card Registration screen over a full-screen background image."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox
from typing import Callable

from Backend.exceptions import AuthError
from Backend.services.auth_service import AuthService
from Frontend.themes import Theme, attach_background_image


class RegisterScreen(tk.Frame):
    """Unified centered card (branding + registration form) over full-screen background."""

    def __init__(
        self,
        parent: tk.Misc,
        auth_service: AuthService,
        on_register_success: Callable[[], None],
        on_go_login: Callable[[], None],
    ) -> None:
        super().__init__(parent, bg=Theme.BG_APP)
        self._auth = auth_service
        self._on_register_success = on_register_success
        self._on_go_login = on_go_login
        self._build_ui()

    def _build_ui(self) -> None:
        # Full-screen background photo
        attach_background_image(self)

        # Single centered card holding BOTH left branding and right register form
        shell = tk.Frame(
            self,
            bg=Theme.BG_SURFACE,
            highlightbackground="#475569",
            highlightthickness=1,
        )
        shell.place(relx=0.95, rely=0.5, anchor="e", width=760, height=565)

        # Left branding section inside the card
        brand_panel = tk.Frame(shell, bg=Theme.BG_SIDEBAR, width=300)
        brand_panel.pack(side="left", fill="y")
        brand_panel.pack_propagate(False)

        brand_inner = tk.Frame(brand_panel, bg=Theme.BG_SIDEBAR, padx=28)
        brand_inner.place(relx=0, rely=0.5, anchor="w", relwidth=1.0)

        logo_canvas = tk.Canvas(brand_inner, width=48, height=48, bg=Theme.BG_SIDEBAR, highlightthickness=0)
        logo_canvas.create_polygon(24, 2, 44, 10, 40, 31, 24, 46, 8, 31, 4, 10, fill=Theme.PRIMARY, outline="#60A5FA", width=2)
        logo_canvas.create_rectangle(17, 22, 31, 33, fill=Theme.TEXT_LIGHT, outline="")
        logo_canvas.create_arc(18, 14, 30, 27, start=0, extent=180, style="arc", outline=Theme.TEXT_LIGHT, width=3)
        logo_canvas.pack(anchor="w", pady=(0, 10))

        tk.Label(
            brand_inner,
            text="Join the\nSecure Portal",
            font=(Theme.FONT_FAMILY, 20, "bold"),
            bg=Theme.BG_SIDEBAR,
            fg=Theme.TEXT_LIGHT,
            justify="left",
        ).pack(anchor="w", pady=(0, 8))

        tk.Label(
            brand_inner,
            text="Create your account to access the\nrole-based authentication portal.",
            font=Theme.FONT_SMALL,
            bg=Theme.BG_SIDEBAR,
            fg="#94A3B8",
            justify="left",
        ).pack(anchor="w", pady=(0, 20))

        tips = [
            "•  Full name min. 2 characters",
            "•  Username min. 3 chars, no spaces",
            "•  Valid email address required",
            "•  Password min. 6 characters",
        ]
        for tip in tips:
            tk.Label(
                brand_inner,
                text=tip,
                font=Theme.FONT_SMALL,
                bg=Theme.BG_SIDEBAR,
                fg="#CBD5E1",
                anchor="w",
            ).pack(anchor="w", pady=3)

        # Right form section inside the card
        card = tk.Frame(shell, bg=Theme.BG_SURFACE, padx=34, pady=24)
        card.pack(side="left", fill="both", expand=True)

        tk.Label(
            card,
            text="CREATE ACCOUNT",
            font=(Theme.FONT_FAMILY, 9, "bold"),
            bg=Theme.BG_SURFACE,
            fg=Theme.PRIMARY,
        ).pack(anchor="w")

        tk.Label(
            card,
            text="Register New User",
            font=(Theme.FONT_FAMILY, 19, "bold"),
            bg=Theme.BG_SURFACE,
            fg=Theme.TEXT_PRIMARY,
        ).pack(anchor="w", pady=(2, 14))

        self._full_name_var = self._add_field(card, "Full Name")
        self._username_var = self._add_field(card, "Username")
        self._email_var = self._add_field(card, "Email Address")

        pw_grid = tk.Frame(card, bg=Theme.BG_SURFACE)
        pw_grid.pack(fill="x", pady=(0, 8))
        left_pw = tk.Frame(pw_grid, bg=Theme.BG_SURFACE)
        left_pw.pack(side="left", fill="x", expand=True, padx=(0, 6))
        right_pw = tk.Frame(pw_grid, bg=Theme.BG_SURFACE)
        right_pw.pack(side="left", fill="x", expand=True, padx=(6, 0))

        self._password_var = self._add_field(left_pw, "Password", show="*")
        self._confirm_var = self._add_field(right_pw, "Confirm Password", show="*")

        role_row = tk.Frame(card, bg=Theme.BG_SURFACE)
        role_row.pack(fill="x", pady=(2, 8))
        tk.Label(
            role_row,
            text="Account Type:",
            font=Theme.FONT_SUBHEADING,
            bg=Theme.BG_SURFACE,
            fg=Theme.TEXT_SECONDARY,
        ).pack(side="left", padx=(0, 12))

        self._role_var = tk.StringVar(value="user")
        tk.Radiobutton(
            role_row,
            text="Standard User",
            variable=self._role_var,
            value="user",
            bg=Theme.BG_SURFACE,
            font=Theme.FONT_SMALL,
            activebackground=Theme.BG_SURFACE,
        ).pack(side="left", padx=(0, 12))
        tk.Radiobutton(
            role_row,
            text="Admin",
            variable=self._role_var,
            value="admin",
            bg=Theme.BG_SURFACE,
            font=Theme.FONT_SMALL,
            activebackground=Theme.BG_SURFACE,
        ).pack(side="left")

        self._feedback_label = tk.Label(
            card,
            text="",
            font=Theme.FONT_SMALL,
            bg=Theme.BG_SURFACE,
            fg=Theme.ERROR,
            wraplength=390,
            justify="left",
        )
        self._feedback_label.pack(anchor="w", pady=(0, 8))

        reg_btn = tk.Button(
            card,
            text="Create Account  →",
            font=Theme.FONT_BUTTON,
            bg=Theme.PRIMARY,
            fg=Theme.TEXT_LIGHT,
            activebackground=Theme.PRIMARY_HOVER,
            activeforeground=Theme.TEXT_LIGHT,
            relief="flat",
            cursor="hand2",
            command=self._handle_register,
            pady=10,
        )
        reg_btn.pack(fill="x", pady=(0, 12))

        footer = tk.Frame(card, bg=Theme.BG_SURFACE)
        footer.pack()
        tk.Label(
            footer,
            text="Already have an account?",
            font=Theme.FONT_SMALL,
            bg=Theme.BG_SURFACE,
            fg=Theme.TEXT_MUTED,
        ).pack(side="left")
        tk.Button(
            footer,
            text="Sign In",
            font=(Theme.FONT_FAMILY, 9, "bold"),
            bg=Theme.BG_SURFACE,
            fg=Theme.PRIMARY,
            activebackground=Theme.BG_SURFACE,
            relief="flat",
            cursor="hand2",
            command=self._on_go_login,
            padx=4,
        ).pack(side="left")

    def _add_field(self, parent: tk.Frame, label: str, show: str = "") -> tk.StringVar:
        tk.Label(
            parent,
            text=label,
            font=Theme.FONT_SUBHEADING,
            bg=Theme.BG_SURFACE,
            fg=Theme.TEXT_SECONDARY,
        ).pack(anchor="w", pady=(0, 2))
        var = tk.StringVar()
        entry = tk.Entry(
            parent,
            textvariable=var,
            show=show,
            font=Theme.FONT_BODY,
            bg=Theme.BG_INPUT,
            fg=Theme.TEXT_PRIMARY,
            relief="flat",
            highlightbackground=Theme.BORDER,
            highlightcolor=Theme.PRIMARY,
            highlightthickness=1,
        )
        entry.pack(fill="x", ipady=5, pady=(0, 7))
        return var

    def _handle_register(self) -> None:
        password = self._password_var.get()
        if password != self._confirm_var.get():
            self._feedback_label.config(text="Passwords do not match.", fg=Theme.ERROR)
            return

        try:
            user = self._auth.register(
                full_name=self._full_name_var.get(),
                username=self._username_var.get(),
                email=self._email_var.get(),
                password=password,
                role=self._role_var.get(),
            )
            messagebox.showinfo(
                "Account Created",
                f"Account for '{user.username}' registered successfully!\nYou can now sign in.",
            )
            self._on_register_success()
        except AuthError as exc:
            self._feedback_label.config(text=str(exc), fg=Theme.ERROR)
