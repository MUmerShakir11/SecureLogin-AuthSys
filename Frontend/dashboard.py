"""Professional Dashboard with KPI cards, User Management, and tabular Audit Logs."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from typing import Callable

from Backend.exceptions import AuthError
from Backend.models.user import BaseUser
from Backend.services.auth_service import AuthService
from Frontend.themes import Theme


class DashboardScreen(tk.Frame):
    """Role-aware dashboard: full Admin Console or clean User Activity view."""

    def __init__(
        self,
        parent: tk.Misc,
        auth_service: AuthService,
        user: BaseUser,
        on_logout: Callable[[], None],
    ) -> None:
        super().__init__(parent, bg=Theme.BG_APP)
        self._auth = auth_service
        self._user = user
        self._on_logout = on_logout
        self._is_admin = "view_all_logs" in self._user.get_permissions()
        self._kpi_vars: dict[str, tk.StringVar] = {}
        self._checked_users: set[str] = set()
        self._configure_styles()
        self._build_ui()
        self._refresh_all()

    def _configure_styles(self) -> None:
        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Dashboard.Treeview",
            background=Theme.BG_SURFACE,
            foreground=Theme.TEXT_PRIMARY,
            fieldbackground=Theme.BG_SURFACE,
            rowheight=28,
            font=Theme.FONT_SMALL,
            borderwidth=0,
        )
        style.configure(
            "Dashboard.Treeview.Heading",
            background=Theme.BG_SIDEBAR,
            foreground=Theme.TEXT_LIGHT,
            font=(Theme.FONT_FAMILY, 9, "bold"),
            padding=(8, 6),
        )
        style.map(
            "Dashboard.Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", Theme.TEXT_PRIMARY)],
        )
        style.configure("Dashboard.TNotebook", background=Theme.BG_APP, borderwidth=0)
        style.configure(
            "Dashboard.TNotebook.Tab",
            font=(Theme.FONT_FAMILY, 9, "bold"),
            padding=(16, 8),
            background=Theme.BORDER,
            foreground=Theme.TEXT_SECONDARY,
        )
        style.map(
            "Dashboard.TNotebook.Tab",
            background=[("selected", Theme.BG_SURFACE)],
            foreground=[("selected", Theme.PRIMARY)],
        )

    def _build_ui(self) -> None:
        # Top navigation bar
        topbar = tk.Frame(self, bg=Theme.BG_SIDEBAR, height=60, padx=24)
        topbar.pack(fill="x")
        topbar.pack_propagate(False)

        # Brand shield logo drawn on Canvas (zero external dependencies)
        logo_canvas = tk.Canvas(topbar, width=32, height=32, bg=Theme.BG_SIDEBAR, highlightthickness=0)
        logo_canvas.create_polygon(16, 2, 28, 7, 26, 20, 16, 30, 6, 20, 4, 7, fill=Theme.PRIMARY, outline="#60A5FA", width=1.5)
        logo_canvas.create_rectangle(12, 15, 20, 22, fill=Theme.TEXT_LIGHT, outline="")
        logo_canvas.create_arc(13, 10, 19, 18, start=0, extent=180, style="arc", outline=Theme.TEXT_LIGHT, width=2)
        logo_canvas.pack(side="left", padx=(0, 10))

        tk.Label(
            topbar,
            text="Secure Login & Auth System",
            font=Theme.FONT_HEADING,
            bg=Theme.BG_SIDEBAR,
            fg=Theme.TEXT_LIGHT,
        ).pack(side="left")

        right_bar = tk.Frame(topbar, bg=Theme.BG_SIDEBAR)
        right_bar.pack(side="right")

        role_bg = Theme.INDIGO if self._is_admin else Theme.TEAL
        tk.Label(
            right_bar,
            text=f"{self._user.full_name}  •  {self._user.role.upper()}",
            font=(Theme.FONT_FAMILY, 9, "bold"),
            bg=role_bg,
            fg=Theme.TEXT_LIGHT,
            padx=12,
            pady=5,
        ).pack(side="left", padx=(0, 12))

        tk.Button(
            right_bar,
            text="Logout",
            font=Theme.FONT_BUTTON,
            bg=Theme.ERROR,
            fg=Theme.TEXT_LIGHT,
            activebackground="#B91C1C",
            activeforeground=Theme.TEXT_LIGHT,
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=5,
            command=self._handle_logout,
        ).pack(side="left")

        # Main workspace
        content = tk.Frame(self, bg=Theme.BG_APP, padx=22, pady=16)
        content.pack(fill="both", expand=True)

        if self._is_admin:
            self._build_kpi_row(content)

        # Tabbed panel
        notebook = ttk.Notebook(content, style="Dashboard.TNotebook")
        notebook.pack(fill="both", expand=True)

        if self._is_admin:
            users_tab = tk.Frame(notebook, bg=Theme.BG_SURFACE, padx=16, pady=14)
            notebook.add(users_tab, text="  👥 User Management  ")
            self._build_users_tab(users_tab)

        logs_tab = tk.Frame(notebook, bg=Theme.BG_SURFACE, padx=16, pady=14)
        tab_label = "  📋 Audit Logs  " if self._is_admin else "  📋 My Activity Logs  "
        notebook.add(logs_tab, text=tab_label)
        self._build_logs_tab(logs_tab)

    def _build_kpi_row(self, parent: tk.Frame) -> None:
        kpi_frame = tk.Frame(parent, bg=Theme.BG_APP)
        kpi_frame.pack(fill="x", pady=(0, 14))

        cards = [
            ("total_users", "Total Users", Theme.PRIMARY),
            ("active_users", "Active Accounts", Theme.SUCCESS),
            ("locked_users", "Locked Accounts", Theme.ERROR),
            ("total_logs", "Audit Events", Theme.INDIGO),
        ]
        for idx, (key, title, accent) in enumerate(cards):
            var = tk.StringVar(value="0")
            self._kpi_vars[key] = var
            card = tk.Frame(
                kpi_frame,
                bg=Theme.BG_SURFACE,
                padx=16,
                pady=12,
                highlightbackground=Theme.BORDER,
                highlightthickness=1,
            )
            card.grid(row=0, column=idx, sticky="ew", padx=(0 if idx == 0 else 6, 0 if idx == 3 else 6))
            kpi_frame.grid_columnconfigure(idx, weight=1)

            tk.Frame(card, bg=accent, height=3).pack(fill="x", pady=(0, 8))
            tk.Label(
                card,
                text=title,
                font=Theme.FONT_SMALL,
                bg=Theme.BG_SURFACE,
                fg=Theme.TEXT_MUTED,
            ).pack(anchor="w")
            tk.Label(
                card,
                textvariable=var,
                font=(Theme.FONT_FAMILY, 20, "bold"),
                bg=Theme.BG_SURFACE,
                fg=Theme.TEXT_PRIMARY,
            ).pack(anchor="w")

    def _build_users_tab(self, parent: tk.Frame) -> None:
        toolbar = tk.Frame(parent, bg=Theme.BG_SURFACE)
        toolbar.pack(fill="x", pady=(0, 10))

        tk.Label(
            toolbar,
            text="Registered Accounts",
            font=Theme.FONT_HEADING,
            bg=Theme.BG_SURFACE,
            fg=Theme.TEXT_PRIMARY,
        ).pack(side="left")

        btn_specs = [
            ("Refresh", Theme.TEXT_SECONDARY, self._refresh_all),
            ("Delete User", Theme.ERROR, self._delete_selected_user),
            ("Unlock", Theme.TEAL, self._unlock_selected_user),
            ("Reset Password", Theme.WARNING, self._reset_selected_password),
            ("Update User", Theme.INDIGO, self._open_update_user_dialog),
            ("+ Create User", Theme.PRIMARY, self._open_create_user_dialog),
        ]
        for text, bg, cmd in btn_specs:
            tk.Button(
                toolbar,
                text=text,
                font=(Theme.FONT_FAMILY, 9, "bold"),
                bg=bg,
                fg=Theme.TEXT_LIGHT,
                relief="flat",
                cursor="hand2",
                padx=12,
                pady=6,
                command=cmd,
            ).pack(side="right", padx=(6, 0))

        table_frame = tk.Frame(parent, bg=Theme.BG_SURFACE)
        table_frame.pack(fill="both", expand=True)

        columns = ("check", "full_name", "username", "email", "role", "status", "attempts")
        self._users_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="Dashboard.Treeview",
            selectmode="none",
        )
        headings = {
            "check": ("☐", 46),
            "full_name": ("Full Name", 155),
            "username": ("Username", 120),
            "email": ("Email", 195),
            "role": ("Role", 80),
            "status": ("Status", 90),
            "attempts": ("Failed", 65),
        }
        for col, (label, width) in headings.items():
            if col == "check":
                self._users_tree.heading(col, text=label, command=self._toggle_all_checkboxes)
            else:
                self._users_tree.heading(col, text=label)
            self._users_tree.column(col, width=width, anchor="w" if col in ("full_name", "email") else "center")

        self._users_tree.bind("<Button-1>", self._on_users_tree_click)
        self._users_tree.tag_configure("checked", background="#DBEAFE", foreground=Theme.TEXT_PRIMARY)
        self._users_tree.tag_configure("locked", background=Theme.ERROR_BG, foreground=Theme.ERROR)
        self._users_tree.tag_configure("even", background=Theme.BG_INPUT)
        self._users_tree.tag_configure("odd", background=Theme.BG_SURFACE)

        scroll_y = ttk.Scrollbar(table_frame, orient="vertical", command=self._users_tree.yview)
        self._users_tree.configure(yscrollcommand=scroll_y.set)
        self._users_tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

    def _build_logs_tab(self, parent: tk.Frame) -> None:
        toolbar = tk.Frame(parent, bg=Theme.BG_SURFACE)
        toolbar.pack(fill="x", pady=(0, 10))

        title = "Authentication Audit Trail" if self._is_admin else "Your Recent Activity"
        tk.Label(
            toolbar,
            text=title,
            font=Theme.FONT_HEADING,
            bg=Theme.BG_SURFACE,
            fg=Theme.TEXT_PRIMARY,
        ).pack(side="left")

        tk.Button(
            toolbar,
            text="Refresh Logs",
            font=(Theme.FONT_FAMILY, 9, "bold"),
            bg=Theme.PRIMARY,
            fg=Theme.TEXT_LIGHT,
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=6,
            command=self._refresh_all,
        ).pack(side="right")

        if not self._is_admin:
            tk.Button(
                toolbar,
                text="Change Password",
                font=(Theme.FONT_FAMILY, 9, "bold"),
                bg=Theme.WARNING,
                fg=Theme.TEXT_LIGHT,
                relief="flat",
                cursor="hand2",
                padx=12,
                pady=6,
                command=self._open_change_password_dialog,
            ).pack(side="right", padx=(0, 8))

        table_frame = tk.Frame(parent, bg=Theme.BG_SURFACE)
        table_frame.pack(fill="both", expand=True)

        columns = ("timestamp", "username", "event", "status", "detail")
        self._logs_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="Dashboard.Treeview",
            selectmode="browse",
        )
        headings = {
            "timestamp": ("Timestamp (UTC)", 150),
            "username": ("Username", 120),
            "event": ("Event", 110),
            "status": ("Status", 95),
            "detail": ("Details", 280),
        }
        for col, (label, width) in headings.items():
            self._logs_tree.heading(col, text=label)
            self._logs_tree.column(col, width=width, anchor="w" if col == "detail" else "center")

        self._logs_tree.tag_configure("success", foreground=Theme.SUCCESS)
        self._logs_tree.tag_configure("failed", background=Theme.ERROR_BG, foreground=Theme.ERROR)
        self._logs_tree.tag_configure("warning", background=Theme.WARNING_BG, foreground=Theme.WARNING)

        scroll_y = ttk.Scrollbar(table_frame, orient="vertical", command=self._logs_tree.yview)
        self._logs_tree.configure(yscrollcommand=scroll_y.set)
        self._logs_tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

    def _refresh_all(self) -> None:
        logs = self._auth.get_recent_logs(
            username=None if self._is_admin else self._user.username,
            limit=100,
        )
        for item in self._logs_tree.get_children():
            self._logs_tree.delete(item)
        for entry in logs:
            ts = entry.get("timestamp", "")[:19].replace("T", " ")
            status = entry.get("status", "").upper()
            tag = "success" if status == "SUCCESS" else ("warning" if status in ("LOCKED", "BLOCKED") else "failed")
            self._logs_tree.insert(
                "",
                "end",
                values=(ts, entry.get("username", ""), entry.get("event", ""), status, entry.get("detail", "")),
                tags=(tag,),
            )

        if self._is_admin:
            users = self._auth.list_users()
            valid_names = {u.username for u in users}
            self._checked_users &= valid_names
            for item in self._users_tree.get_children():
                self._users_tree.delete(item)
            locked_count = 0
            for idx, u in enumerate(users):
                is_locked = u.is_locked()
                if is_locked:
                    locked_count += 1
                is_checked = u.username in self._checked_users
                check_symbol = "☑" if is_checked else "☐"
                if is_checked:
                    tag = "checked"
                elif is_locked:
                    tag = "locked"
                else:
                    tag = "even" if idx % 2 == 0 else "odd"
                self._users_tree.insert(
                    "",
                    "end",
                    iid=u.username,
                    values=(
                        check_symbol,
                        u.full_name,
                        u.username,
                        u.email,
                        u.role.upper(),
                        "LOCKED" if is_locked else "ACTIVE",
                        u.failed_attempts,
                    ),
                    tags=(tag,),
                )
            all_checked = len(users) > 0 and len(self._checked_users) == len(users)
            self._users_tree.heading("check", text="☑" if all_checked else "☐")
            self._kpi_vars["total_users"].set(str(len(users)))
            self._kpi_vars["active_users"].set(str(len(users) - locked_count))
            self._kpi_vars["locked_users"].set(str(locked_count))
            self._kpi_vars["total_logs"].set(str(len(logs)))

    def _on_users_tree_click(self, event: tk.Event) -> str:
        """Toggle all rows on header checkbox click, or single row on cell checkbox click."""
        region = self._users_tree.identify_region(event.x, event.y)
        col = self._users_tree.identify_column(event.x)
        if region == "heading" and col == "#1":
            self._toggle_all_checkboxes()
            return "break"
        row_id = self._users_tree.identify_row(event.y)
        if col != "#1" or not row_id:
            return "break"
        if row_id in self._checked_users:
            self._checked_users.remove(row_id)
        else:
            self._checked_users.add(row_id)
        self._refresh_all()
        return "break"

    def _toggle_all_checkboxes(self) -> None:
        all_users = {u.username for u in self._auth.list_users()}
        if self._checked_users == all_users:
            self._checked_users.clear()
        else:
            self._checked_users = all_users
        self._refresh_all()

    def _get_selected_username(self) -> str | None:
        if not self._checked_users:
            messagebox.showwarning("No Checkbox Selected", "Please click the checkbox (☐) on the left of a user row first.")
            return None
        return next(iter(self._checked_users))

    def _delete_selected_user(self) -> None:
        username = self._get_selected_username()
        if not username:
            return
        if not messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete user '{username}'?"):
            return
        try:
            self._auth.delete_user(username, actor=self._user.username)
            messagebox.showinfo("Deleted", f"User '{username}' has been deleted.")
            self._refresh_all()
        except AuthError as exc:
            messagebox.showerror("Error", str(exc))

    def _reset_selected_password(self) -> None:
        username = self._get_selected_username()
        if not username:
            return
        new_pw = simpledialog.askstring(
            "Reset Password",
            f"Enter new password for '{username}' (min 6 chars):",
            show="*",
            parent=self,
        )
        if new_pw is None:
            return
        try:
            self._auth.reset_password(username, new_pw, actor=self._user.username)
            messagebox.showinfo("Password Reset", f"Password for '{username}' has been reset and account unlocked.")
            self._refresh_all()
        except AuthError as exc:
            messagebox.showerror("Error", str(exc))

    def _unlock_selected_user(self) -> None:
        username = self._get_selected_username()
        if not username:
            return
        try:
            self._auth.unlock_user(username, actor=self._user.username)
            messagebox.showinfo("Unlocked", f"Account '{username}' has been unlocked.")
            self._refresh_all()
        except AuthError as exc:
            messagebox.showerror("Error", str(exc))

    def _open_update_user_dialog(self) -> None:
        username = self._get_selected_username()
        if not username:
            return
        target = next((u for u in self._auth.list_users() if u.username == username), None)
        if target is None:
            messagebox.showerror("Error", f"User '{username}' not found.")
            return

        dialog = tk.Toplevel(self)
        dialog.title(f"Update User - {target.username}")
        dialog.geometry("380x390")
        dialog.configure(bg=Theme.BG_SURFACE)
        dialog.resizable(False, False)
        dialog.grab_set()

        frame = tk.Frame(dialog, bg=Theme.BG_SURFACE, padx=24, pady=20)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text=f"Update '{target.username}'",
            font=Theme.FONT_HEADING,
            bg=Theme.BG_SURFACE,
            fg=Theme.TEXT_PRIMARY,
        ).pack(anchor="w", pady=(0, 12))

        def make_field(label: str, initial: str) -> tk.StringVar:
            tk.Label(frame, text=label, font=Theme.FONT_SMALL, bg=Theme.BG_SURFACE, fg=Theme.TEXT_SECONDARY).pack(anchor="w")
            var = tk.StringVar(value=initial)
            tk.Entry(
                frame,
                textvariable=var,
                font=Theme.FONT_BODY,
                bg=Theme.BG_INPUT,
                relief="flat",
                highlightbackground=Theme.BORDER,
                highlightthickness=1,
            ).pack(fill="x", ipady=5, pady=(2, 8))
            return var

        full_name_var = make_field("Full Name", target.full_name)
        username_var = make_field("Username", target.username)
        email_var = make_field("Email", target.email)

        role_var = tk.StringVar(value=target.role)
        role_row = tk.Frame(frame, bg=Theme.BG_SURFACE)
        role_row.pack(fill="x", pady=(2, 12))
        tk.Label(role_row, text="Role:", font=Theme.FONT_SMALL, bg=Theme.BG_SURFACE).pack(side="left", padx=(0, 10))
        tk.Radiobutton(role_row, text="User", variable=role_var, value="user", bg=Theme.BG_SURFACE).pack(side="left", padx=(0, 8))
        tk.Radiobutton(role_row, text="Admin", variable=role_var, value="admin", bg=Theme.BG_SURFACE).pack(side="left")

        def submit() -> None:
            try:
                updated = self._auth.update_user(
                    username=target.username,
                    full_name=full_name_var.get(),
                    email=email_var.get(),
                    role=role_var.get(),
                    new_username=username_var.get(),
                    actor=self._user.username,
                )
                if self._user.username.lower() == target.username.lower():
                    self._user = updated
                self._checked_users.discard(target.username)
                messagebox.showinfo("Updated", f"User '{updated.username}' updated successfully.", parent=dialog)
                dialog.destroy()
                self._refresh_all()
            except AuthError as exc:
                messagebox.showerror("Error", str(exc), parent=dialog)

        tk.Button(
            frame,
            text="Save Changes",
            font=Theme.FONT_BUTTON,
            bg=Theme.INDIGO,
            fg=Theme.TEXT_LIGHT,
            relief="flat",
            cursor="hand2",
            pady=8,
            command=submit,
        ).pack(fill="x")

    def _open_create_user_dialog(self) -> None:
        dialog = tk.Toplevel(self)
        dialog.title("Create New User")
        dialog.geometry("380x400")
        dialog.configure(bg=Theme.BG_SURFACE)
        dialog.resizable(False, False)
        dialog.grab_set()

        frame = tk.Frame(dialog, bg=Theme.BG_SURFACE, padx=24, pady=20)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text="Create New Account",
            font=Theme.FONT_HEADING,
            bg=Theme.BG_SURFACE,
            fg=Theme.TEXT_PRIMARY,
        ).pack(anchor="w", pady=(0, 12))

        def make_field(label: str, show: str = "") -> tk.StringVar:
            tk.Label(frame, text=label, font=Theme.FONT_SMALL, bg=Theme.BG_SURFACE, fg=Theme.TEXT_SECONDARY).pack(anchor="w")
            var = tk.StringVar()
            tk.Entry(
                frame,
                textvariable=var,
                show=show,
                font=Theme.FONT_BODY,
                bg=Theme.BG_INPUT,
                relief="flat",
                highlightbackground=Theme.BORDER,
                highlightthickness=1,
            ).pack(fill="x", ipady=5, pady=(2, 8))
            return var

        full_name_var = make_field("Full Name")
        username_var = make_field("Username")
        email_var = make_field("Email")
        password_var = make_field("Password (min 6 chars)", show="*")

        role_var = tk.StringVar(value="user")
        role_row = tk.Frame(frame, bg=Theme.BG_SURFACE)
        role_row.pack(fill="x", pady=(2, 12))
        tk.Label(role_row, text="Role:", font=Theme.FONT_SMALL, bg=Theme.BG_SURFACE).pack(side="left", padx=(0, 10))
        tk.Radiobutton(role_row, text="User", variable=role_var, value="user", bg=Theme.BG_SURFACE).pack(side="left", padx=(0, 8))
        tk.Radiobutton(role_row, text="Admin", variable=role_var, value="admin", bg=Theme.BG_SURFACE).pack(side="left")

        def submit() -> None:
            try:
                user = self._auth.register(
                    full_name=full_name_var.get(),
                    username=username_var.get(),
                    email=email_var.get(),
                    password=password_var.get(),
                    role=role_var.get(),
                )
                messagebox.showinfo("Created", f"User '{user.username}' created successfully.", parent=dialog)
                dialog.destroy()
                self._refresh_all()
            except AuthError as exc:
                messagebox.showerror("Error", str(exc), parent=dialog)

        tk.Button(
            frame,
            text="Create User",
            font=Theme.FONT_BUTTON,
            bg=Theme.PRIMARY,
            fg=Theme.TEXT_LIGHT,
            relief="flat",
            cursor="hand2",
            pady=8,
            command=submit,
        ).pack(fill="x")

    def _open_change_password_dialog(self) -> None:
        dialog = tk.Toplevel(self)
        dialog.title("Change Password")
        dialog.geometry("360x320")
        dialog.configure(bg=Theme.BG_SURFACE)
        dialog.resizable(False, False)
        dialog.grab_set()

        frame = tk.Frame(dialog, bg=Theme.BG_SURFACE, padx=24, pady=20)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text="Change Your Password",
            font=Theme.FONT_HEADING,
            bg=Theme.BG_SURFACE,
            fg=Theme.TEXT_PRIMARY,
        ).pack(anchor="w", pady=(0, 12))

        def make_pw_field(label: str) -> tk.StringVar:
            tk.Label(frame, text=label, font=Theme.FONT_SMALL, bg=Theme.BG_SURFACE, fg=Theme.TEXT_SECONDARY).pack(anchor="w")
            var = tk.StringVar()
            tk.Entry(
                frame,
                textvariable=var,
                show="*",
                font=Theme.FONT_BODY,
                bg=Theme.BG_INPUT,
                relief="flat",
                highlightbackground=Theme.BORDER,
                highlightthickness=1,
            ).pack(fill="x", ipady=5, pady=(2, 8))
            return var

        current_var = make_pw_field("Current Password")
        new_var = make_pw_field("New Password (min 6 chars)")
        confirm_var = make_pw_field("Confirm New Password")

        def submit() -> None:
            if new_var.get() != confirm_var.get():
                messagebox.showerror("Error", "New passwords do not match.", parent=dialog)
                return
            try:
                self._auth.change_password(self._user.username, current_var.get(), new_var.get())
                messagebox.showinfo("Success", "Your password has been updated.", parent=dialog)
                dialog.destroy()
                self._refresh_all()
            except AuthError as exc:
                messagebox.showerror("Error", str(exc), parent=dialog)

        tk.Button(
            frame,
            text="Update Password",
            font=Theme.FONT_BUTTON,
            bg=Theme.PRIMARY,
            fg=Theme.TEXT_LIGHT,
            relief="flat",
            cursor="hand2",
            pady=8,
            command=submit,
        ).pack(fill="x", pady=(6, 0))

    def _handle_logout(self) -> None:
        self._auth.logout()
        self._on_logout()
