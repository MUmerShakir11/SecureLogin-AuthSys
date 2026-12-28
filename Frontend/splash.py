"""Splash screen - full-screen background with centered loading card."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable

from Frontend.themes import Theme, attach_background_image


class SplashScreen(tk.Frame):
    """Animated splash screen with full-screen background and smooth transition."""

    def __init__(self, parent: tk.Misc, on_complete: Callable[[], None]) -> None:
        super().__init__(parent, bg=Theme.BG_SIDEBAR)
        self._on_complete = on_complete
        self._progress_value = 0.0
        self._build_ui()
        self.after(60, self._animate_progress)

    def _build_ui(self) -> None:
        attach_background_image(self)

        card = tk.Frame(
            self,
            bg=Theme.BG_SIDEBAR,
            padx=32,
            pady=24,
            highlightbackground="#475569",
            highlightthickness=1,
        )
        card.place(relx=0.95, rely=0.5, anchor="e", width=440, height=240)

        logo_canvas = tk.Canvas(card, width=56, height=56, bg=Theme.BG_SIDEBAR, highlightthickness=0)
        logo_canvas.create_polygon(28, 3, 50, 12, 46, 36, 28, 53, 10, 36, 6, 12, fill=Theme.PRIMARY, outline="#60A5FA", width=2)
        logo_canvas.create_rectangle(21, 26, 35, 38, fill=Theme.TEXT_LIGHT, outline="")
        logo_canvas.create_arc(22, 17, 34, 31, start=0, extent=180, style="arc", outline=Theme.TEXT_LIGHT, width=3)
        logo_canvas.pack(pady=(0, 10))

        tk.Label(
            card,
            text="Secure Login & Auth System",
            font=(Theme.FONT_FAMILY, 22, "bold"),
            bg=Theme.BG_SIDEBAR,
            fg=Theme.TEXT_LIGHT,
        ).pack(pady=(0, 6))

        tk.Label(
            card,
            text="OOP Python  •  Role-Based Access  •  Account Lockout  •  JSON Storage",
            font=Theme.FONT_SMALL,
            bg=Theme.BG_SIDEBAR,
            fg="#94A3B8",
        ).pack(pady=(0, 26))

        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Splash.Horizontal.TProgressbar",
            troughcolor="#334155",
            background=Theme.PRIMARY,
            thickness=8,
            borderwidth=0,
        )

        self._progress = ttk.Progressbar(
            card,
            style="Splash.Horizontal.TProgressbar",
            orient="horizontal",
            length=340,
            mode="determinate",
            maximum=100,
        )
        self._progress.pack(pady=(0, 10))

        self._status_label = tk.Label(
            card,
            text="Initializing security modules...",
            font=Theme.FONT_SMALL,
            bg=Theme.BG_SIDEBAR,
            fg="#CBD5E1",
        )
        self._status_label.pack()

    def _animate_progress(self) -> None:
        # Smooth ease-out style progression
        step = 2.5 if self._progress_value < 75 else 1.8
        self._progress_value = min(100.0, self._progress_value + step)
        self._progress["value"] = self._progress_value

        if 30 <= self._progress_value < 35:
            self._status_label.config(text="Loading JSON storage...")
        elif 68 <= self._progress_value < 73:
            self._status_label.config(text="Preparing authentication interface...")
        elif self._progress_value >= 98:
            self._status_label.config(text="Ready!")

        if self._progress_value < 100.0:
            self.after(28, self._animate_progress)
        else:
            self.after(180, self._on_complete)
