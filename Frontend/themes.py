"""Shared color palette, font definitions, and UI helpers for Tkinter."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageTk
except ImportError:
    Image = None
    ImageDraw = None
    ImageFilter = None
    ImageTk = None

ASSETS_DIR = Path(__file__).resolve().parent.parent / "Assets"
BG_IMAGE_PATH = ASSETS_DIR / "images" / "background.jpeg"


def attach_background_image(parent: tk.Widget, image_path: Path = BG_IMAGE_PATH) -> tk.Label | None:
    """Place a responsive background photo behind child widgets using Pillow."""
    if Image is None or ImageTk is None or not image_path.exists():
        return None

    original = Image.open(image_path).convert("RGBA")
    bg_label = tk.Label(parent, bd=0, highlightthickness=0)
    bg_label.place(x=0, y=0, relwidth=1, relheight=1)
    bg_label.lower()

    def _resize(event: tk.Event) -> None:
        if event.width < 20 or event.height < 20:
            return
        resized = original.resize((event.width, event.height), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(resized)
        bg_label.config(image=photo)
        bg_label.image = photo

    parent.bind("<Configure>", _resize)
    return bg_label


def create_liquid_glass_background(
    parent: tk.Widget,
    card_w: int,
    card_h: int,
    split_x: int | None = None,
    radius: int = 22,
    blur_radius: int = 16,
    image_path: Path = BG_IMAGE_PATH,
) -> tk.Label | None:
    """Render full-screen background with a blurred, rounded liquid-glass card baked in.

    Using Pillow alpha compositing produces truly smooth rounded corners and a real
    frosted-glass blur behind the card with zero Tkinter corner artifacts.
    """
    if Image is None or ImageTk is None or not image_path.exists():
        return None

    original = Image.open(image_path).convert("RGBA")
    bg_label = tk.Label(parent, bd=0, highlightthickness=0)
    bg_label.place(x=0, y=0, relwidth=1, relheight=1)
    bg_label.lower()

    def _render(event: tk.Event) -> None:
        w, h = event.width, event.height
        if w < 40 or h < 40:
            return

        base = original.resize((w, h), Image.Resampling.LANCZOS)
        x0 = max(0, (w - card_w) // 2)
        y0 = max(0, (h - card_h) // 2)
        x1 = min(w, x0 + card_w)
        y1 = min(h, y0 + card_h)

        # Crop & blur the region directly behind the card
        region = base.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(radius=blur_radius))
        rw, rh = region.size

        # Build tinted glass overlay (optional dark-left / light-right split)
        overlay = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
        odraw = ImageDraw.Draw(overlay)
        if split_x is not None and 0 < split_x < rw:
            odraw.rectangle([0, 0, split_x, rh], fill=(15, 23, 42, 175))
            odraw.rectangle([split_x, 0, rw, rh], fill=(255, 255, 255, 212))
        else:
            odraw.rectangle([0, 0, rw, rh], fill=(15, 23, 42, 178))

        glass = Image.alpha_composite(region, overlay)

        # Smooth rounded-rectangle mask so corners are truly see-through
        mask = Image.new("L", (rw, rh), 0)
        mdraw = ImageDraw.Draw(mask)
        mdraw.rounded_rectangle([0, 0, rw - 1, rh - 1], radius=radius, fill=255)
        base.paste(glass, (x0, y0), mask)

        # Subtle liquid-glass specular border highlight
        border_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        bdraw = ImageDraw.Draw(border_layer)
        bdraw.rounded_rectangle(
            [x0, y0, x1 - 1, y1 - 1],
            radius=radius,
            outline=(255, 255, 255, 115),
            width=2,
        )
        final_img = Image.alpha_composite(base, border_layer)

        photo = ImageTk.PhotoImage(final_img)
        bg_label.config(image=photo)
        bg_label.image = photo

    parent.bind("<Configure>", _render)
    return bg_label


class Theme:
    # Backgrounds
    BG_APP = "#F1F5F9"
    BG_SURFACE = "#FFFFFF"
    BG_INPUT = "#F8FAFC"
    BG_SIDEBAR = "#1E293B"
    BG_SIDEBAR_HOVER = "#334155"

    # Brand & Accents
    PRIMARY = "#2563EB"
    PRIMARY_HOVER = "#1D4ED8"
    TEAL = "#0F766E"
    INDIGO = "#4F46E5"

    # Status
    SUCCESS = "#16A34A"
    SUCCESS_BG = "#DCFCE7"
    ERROR = "#DC2626"
    ERROR_BG = "#FEE2E2"
    WARNING = "#D97706"
    WARNING_BG = "#FEF3C7"

    # Text
    TEXT_PRIMARY = "#0F172A"
    TEXT_SECONDARY = "#334155"
    TEXT_MUTED = "#64748B"
    TEXT_LIGHT = "#F8FAFC"

    # Border
    BORDER = "#E2E8F0"

    # Fonts
    FONT_FAMILY = "Segoe UI"
    FONT_TITLE = (FONT_FAMILY, 20, "bold")
    FONT_HEADING = (FONT_FAMILY, 14, "bold")
    FONT_SUBHEADING = (FONT_FAMILY, 11, "bold")
    FONT_BODY = (FONT_FAMILY, 10)
    FONT_SMALL = (FONT_FAMILY, 9)
    FONT_BUTTON = (FONT_FAMILY, 10, "bold")
    FONT_MONO = ("Consolas", 9)
