"""Paleta oscura y tipografía inspiradas en los menús de eFootball PES 2021."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

# Paleta oficial del tema Fix2021
BG_DARK = "#0A0E1A"            # Azul marino muy oscuro (fondo principal)
BG_HEADER = "#070B14"          # Franja superior ligeramente más profunda
BG_CARD = "#12192B"            # Azul pizarra oscuro (paneles tipo tarjeta)
BG_CARD_ALT = "#162038"        # Tarjeta elevada / campo de entrada
BG_NAV_IDLE = "#101728"        # Panel de navegación inactivo
BG_NAV_HOVER = "#18243E"       # Panel de navegación hover
BORDER = "#1F2C47"             # Borde sutil azul acero
BORDER_FOCUS = "#00A8FF"       # Borde activo azul eléctrico

ACCENT_BLUE = "#00A8FF"        # Acento principal (pestaña activa y selección)
ACCENT_BLUE_HOVER = "#2BC0FF"
ACCENT_BLUE_SOFT = "#0D2B45"   # Fondo tenue para etiquetas/chips azules

ACCENT_MAGENTA = "#E6007E"     # Acento secundario (botón principal de acción)
ACCENT_MAGENTA_HOVER = "#FF1C96"
ACCENT_MAGENTA_PRESS = "#B80064"
ACCENT_MAGENTA_SOFT = "#3B0D2B"

TEXT_PRIMARY = "#FFFFFF"       # Blanco puro
TEXT_SECONDARY = "#A8B3C7"     # Gris claro
TEXT_MUTED = "#6F7E99"         # Gris azulado para etiquetas secundarias

SUCCESS = "#00DF9A"
SUCCESS_BG = "#0B2E26"
WARNING = "#FFC107"
WARNING_BG = "#332608"
DANGER = "#FF4D6D"
DANGER_BG = "#38121E"

FONT_FAMILY = "Segoe UI"
MONO_FAMILY = "Consolas"

FONT_HERO = (FONT_FAMILY, 19, "bold")
FONT_TITLE = (FONT_FAMILY, 13, "bold")
FONT_SECTION = (FONT_FAMILY, 10, "bold")
FONT_NAV = (FONT_FAMILY, 10, "bold")
FONT_BODY = (FONT_FAMILY, 9)
FONT_BODY_BOLD = (FONT_FAMILY, 9, "bold")
FONT_SMALL = (FONT_FAMILY, 8)
FONT_SMALL_BOLD = (FONT_FAMILY, 8, "bold")
FONT_CTA = (FONT_FAMILY, 11, "bold")
FONT_MASK = (MONO_FAMILY, 14, "bold")
FONT_MONO = (MONO_FAMILY, 9)
FONT_MONO_SMALL = (MONO_FAMILY, 8)


def configure_ttk_styles(root: tk.Tk) -> ttk.Style:
    """Configura los estilos ttk oscuros con estética limpia PES 2021."""
    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(
        "Dark.TFrame",
        background=BG_DARK,
        borderwidth=0,
    )
    style.configure(
        "Card.TFrame",
        background=BG_CARD,
        borderwidth=0,
    )
    style.configure(
        "Dark.TCheckbutton",
        background=BG_CARD,
        foreground=TEXT_PRIMARY,
        font=FONT_BODY,
        focuscolor=BG_CARD,
        indicatorbackground=BG_DARK,
        indicatorforeground=ACCENT_BLUE,
        indicatormargin=6,
        padding=(2, 3),
    )
    style.map(
        "Dark.TCheckbutton",
        background=[("active", BG_CARD), ("disabled", BG_CARD)],
        foreground=[("disabled", TEXT_MUTED), ("active", TEXT_PRIMARY)],
        indicatorbackground=[("selected", ACCENT_BLUE), ("!selected", BG_DARK)],
        indicatorforeground=[("selected", TEXT_PRIMARY), ("!selected", BG_DARK)],
    )

    # Scrollbar oscura discreta
    style.configure(
        "Dark.Vertical.TScrollbar",
        background=BG_CARD_ALT,
        troughcolor=BG_DARK,
        bordercolor=BG_DARK,
        arrowcolor=TEXT_SECONDARY,
        lightcolor=BG_CARD_ALT,
        darkcolor=BG_CARD_ALT,
        width=10,
    )
    style.map(
        "Dark.Vertical.TScrollbar",
        background=[("active", ACCENT_BLUE), ("pressed", ACCENT_BLUE)],
    )

    # Combobox oscura para selector de idioma
    style.configure(
        "Dark.TCombobox",
        fieldbackground=BG_CARD,
        background=BG_CARD_ALT,
        foreground=TEXT_PRIMARY,
        arrowcolor=ACCENT_BLUE,
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER,
        selectbackground=BG_CARD,
        selectforeground=TEXT_PRIMARY,
        padding=(8, 4),
    )
    style.map(
        "Dark.TCombobox",
        fieldbackground=[("readonly", BG_CARD), ("focus", BG_CARD_ALT)],
        foreground=[("readonly", TEXT_PRIMARY), ("disabled", TEXT_MUTED)],
        background=[("active", BG_NAV_HOVER), ("pressed", BG_NAV_HOVER)],
        bordercolor=[("focus", ACCENT_BLUE), ("hover", ACCENT_BLUE)],
        arrowcolor=[("active", ACCENT_BLUE_HOVER)],
    )

    # Colores de la lista desplegable de TCombobox
    root.option_add("*TCombobox*Listbox.background", BG_CARD)
    root.option_add("*TCombobox*Listbox.foreground", TEXT_PRIMARY)
    root.option_add("*TCombobox*Listbox.selectBackground", ACCENT_BLUE)
    root.option_add("*TCombobox*Listbox.selectForeground", TEXT_PRIMARY)
    root.option_add("*TCombobox*Listbox.font", FONT_BODY_BOLD)
    return style
