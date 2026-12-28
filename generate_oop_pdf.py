"""Generates OOP_Concepts_SecureLogin.pdf explaining all OOP concepts used in the project.

Run:
    py -3 -m pip install reportlab
    py -3 generate_oop_pdf.py
"""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


OUTPUT_PATH = Path(__file__).resolve().parent / "OOP_Concepts_SecureLogin.pdf"


def build_pdf(output_path: Path = OUTPUT_PATH) -> None:
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title="OOP Concepts - Secure Login & Authentication System",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Title"],
        fontSize=20,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#475569"),
        spaceAfter=18,
    )
    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#2563EB"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=8,
    )

    story = [
        Paragraph("Secure Login & Authentication System", title_style),
        Paragraph(
            "Object-Oriented Programming (OOP) Documentation — Python + Tkinter + JSON Storage",
            subtitle_style,
        ),
        Paragraph(
            "This document explains which OOP concepts are used in the project, "
            "<b>why</b> they were chosen, and <b>how</b> they are implemented across the codebase.",
            body_style,
        ),
    ]

    sections = [
        (
            "1. Inheritance",
            "<b>Why:</b> Avoids duplicating shared user fields and error-handling logic while "
            "supporting role-based behavior.<br/>"
            "<b>How:</b><br/>"
            "• <b>User Hierarchy</b> (<code>Backend/models/user.py</code>): "
            "<code>BaseModel</code> → <code>BaseUser</code> → <code>StandardUser</code> &amp; <code>AdminUser</code>.<br/>"
            "• <b>Exception Hierarchy</b> (<code>Backend/exceptions.py</code>): "
            "<code>Exception</code> → <code>AuthError</code> → <code>ValidationError</code>, "
            "<code>UserAlreadyExistsError</code>, <code>InvalidCredentialsError</code>, <code>AccountLockedError</code>.<br/>"
            "• <b>Tkinter UI Screens</b> (<code>Frontend/*.py</code>): "
            "<code>SplashScreen</code>, <code>LoginScreen</code>, <code>RegisterScreen</code>, and "
            "<code>DashboardScreen</code> all inherit from <code>tk.Frame</code>.",
        ),
        (
            "2. Encapsulation",
            "<b>Why:</b> Protects sensitive account state from accidental or unauthorized direct modification.<br/>"
            "<b>How:</b><br/>"
            "• Private attributes in <code>BaseUser</code> (<code>__password</code>, "
            "<code>__failed_attempts</code>, <code>__locked_until</code>) cannot be overwritten directly.<br/>"
            "• Controlled access via read-only <code>@property</code> getters and state methods: "
            "<code>verify_password()</code>, <code>set_password()</code>, "
            "<code>record_failed_attempt()</code>, <code>reset_failed_attempts()</code>, and <code>is_locked()</code>.<br/>"
            "• <code>StorageService</code> hides file paths (<code>_users_file</code>, <code>_logs_file</code>) "
            "and low-level JSON helpers behind public methods.",
        ),
        (
            "3. Polymorphism",
            "<b>Why:</b> Allows the app to treat different user roles and error types uniformly.<br/>"
            "<b>How:</b><br/>"
            "• <code>BaseUser.get_permissions()</code> returns standard permissions, while "
            "<code>AdminUser.get_permissions()</code> overrides it to add "
            "<code>view_all_logs</code> and <code>unlock_accounts</code>.<br/>"
            "• <code>DashboardScreen</code> adapts its UI automatically based on the logged-in user's permissions.<br/>"
            "• Frontend forms catch <code>AuthError</code> uniformly to display validation, credential, and lockout messages.",
        ),
        (
            "4. Abstraction",
            "<b>Why:</b> Enforces a clean serialization contract and hides implementation details.<br/>"
            "<b>How:</b><br/>"
            "• <code>BaseModel.to_dict()</code> raises <code>NotImplementedError</code>, forcing subclasses "
            "to define how they convert to JSON dictionaries.<br/>"
            "• <code>AuthService</code> calls <code>StorageService</code> without needing to know how JSON files are read or written.",
        ),
        (
            "5. File Handling (JSON Persistence)",
            "<b>Why:</b> Persists users, lockout states, and audit logs without requiring an external database.<br/>"
            "<b>How:</b><br/>"
            "• <code>Backend/services/storage_service.py</code> reads and writes "
            "<code>Backend/storage/users.json</code> and <code>Backend/storage/auth_logs.json</code> "
            "using Python's <code>json</code> and <code>pathlib</code> modules.<br/>"
            "• Automatically creates missing JSON files initialized with <code>[]</code>.",
        ),
        (
            "6. Composition & Dependency Injection",
            "<b>Why:</b> Keeps Backend, Storage, and Frontend loosely coupled and easy to maintain.<br/>"
            "<b>How:</b><br/>"
            "• In <code>main.py</code>, <code>StorageService</code> is injected into <code>AuthService</code>, "
            "and <code>AuthService</code> is injected into <code>AuthApp</code>.",
        ),
    ]

    for heading, text in sections:
        story.append(Paragraph(heading, heading_style))
        story.append(Paragraph(text, body_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("File-to-OOP Concept Summary", heading_style))

    table_data = [
        ["File", "Primary OOP Concepts"],
        ["Backend/exceptions.py", "Inheritance, Encapsulation, Polymorphism"],
        ["Backend/models/user.py", "Abstraction, Inheritance, Encapsulation, Polymorphism"],
        ["Backend/services/storage_service.py", "Encapsulation, File Handling (JSON)"],
        ["Backend/services/auth_service.py", "Composition, Encapsulation, Polymorphism"],
        ["Frontend/splash.py, login.py, register.py, dashboard.py", "Inheritance (tk.Frame), Encapsulation"],
        ["Frontend/main.py & main.py", "Composition, Dependency Injection"],
    ]

    table = Table(table_data, colWidths=[8.5 * cm, 8.5 * cm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#F8FAFC"), colors.white]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(table)

    doc.build(story)
    print(f"PDF generated: {output_path}")


if __name__ == "__main__":
    build_pdf()
