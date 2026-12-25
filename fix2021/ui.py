"""Interfaz gráfica principal de Fix2021 (tema oscuro inspirado en eFootball PES 2021)."""

from __future__ import annotations

import ctypes
from pathlib import Path
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Dict, List, Optional, Set

from fix2021 import APP_NAME, APP_TITLE, APP_VERSION
from fix2021.cpu_info import (
    CPUInfo,
    CoreInfo,
    detect_cpu,
    format_affinity_mask,
    mask_from_threads,
    threads_from_mask,
)
from fix2021.generator import (
    BAT_FILENAME,
    build_bat_content,
    create_desktop_shortcut,
    detect_sider,
    generate_bat,
    get_resource_path,
)
from fix2021.i18n import (
    LANGUAGE_CODE_TO_NAME,
    LANGUAGE_NAME_TO_CODE,
    SUPPORTED_LANGUAGES,
    get_text,
    load_saved_language,
    save_language,
)
from fix2021 import theme as T

PYINSTALLER_CMD = "pyinstaller --onefile --windowed --icon assets/fix2021.ico --name Fix2021 main.py"


def _enable_windows_dark_titlebar(root: tk.Tk) -> None:
    """Solicita barra de título oscura en Windows 10/11 (DWMWA_USE_IMMERSIVE_DARK_MODE)."""
    if sys.platform != "win32":
        return
    try:
        root.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
        if not hwnd:
            hwnd = root.winfo_id()
        dark = ctypes.c_int(1)
        # Atributo 20 (Win10 2004+ / Win11), con fallback al 19 (Win10 1809/1903)
        res = ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, 20, ctypes.byref(dark), ctypes.sizeof(dark)
        )
        if res != 0:
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, 19, ctypes.byref(dark), ctypes.sizeof(dark)
            )
    except Exception:
        pass


def _draw_mini_logo(canvas: tk.Canvas, size: int = 40) -> None:
    """Dibuja el emblema diagonal '21' inspirado en la paleta PES 2021."""
    canvas.delete("all")
    s = size
    canvas.create_rectangle(1, 1, s - 1, s - 1, fill=T.BG_CARD, outline=T.BORDER, width=1)
    canvas.create_polygon(
        0, int(s * 0.78), int(s * 0.76), 0, int(s * 0.98), 0, 0, s,
        fill=T.ACCENT_BLUE, outline=""
    )
    canvas.create_polygon(
        int(s * 0.36), s, s, int(s * 0.32), s, int(s * 0.62), int(s * 0.62), s,
        fill=T.ACCENT_MAGENTA, outline=""
    )
    canvas.create_rectangle(
        int(s * 0.14), int(s * 0.18), int(s * 0.86), int(s * 0.82),
        fill=T.BG_DARK, outline=""
    )
    canvas.create_text(
        s // 2 + 1, s // 2 + 1, text="21",
        fill="#05070E", font=(T.FONT_FAMILY, int(s * 0.40), "bold")
    )
    canvas.create_text(
        s // 2, s // 2, text="21",
        fill=T.TEXT_PRIMARY, font=(T.FONT_FAMILY, int(s * 0.40), "bold")
    )


class CardFrame(tk.Frame):
    """Panel tipo tarjeta en azul pizarra oscuro con borde sutil #1F2C47."""

    def __init__(self, master: tk.Widget, padding: tuple[int, int] = (16, 14), **kwargs: object) -> None:
        super().__init__(
            master,
            bg=T.BG_CARD,
            highlightbackground=T.BORDER,
            highlightthickness=1,
            bd=0,
            **kwargs,
        )
        self.body = tk.Frame(self, bg=T.BG_CARD, bd=0)
        self.body.pack(fill="both", expand=True, padx=padding[0], pady=padding[1])


class FlatButton(tk.Label):
    """Botón rectangular moderno con colores planos, hover y estado deshabilitado."""

    def __init__(
        self,
        master: tk.Widget,
        text: str,
        command,
        bg: str = T.ACCENT_BLUE,
        hover_bg: str = T.ACCENT_BLUE_HOVER,
        press_bg: Optional[str] = None,
        fg: str = T.TEXT_PRIMARY,
        font=T.FONT_BODY_BOLD,
        padx: int = 16,
        pady: int = 8,
        border_color: Optional[str] = None,
    ) -> None:
        super().__init__(
            master,
            text=text,
            bg=bg,
            fg=fg,
            font=font,
            padx=padx,
            pady=pady,
            cursor="hand2",
            highlightbackground=border_color or bg,
            highlightthickness=1,
            bd=0,
        )
        self._bg = bg
        self._hover_bg = hover_bg
        self._press_bg = press_bg or hover_bg
        self._fg = fg
        self._border_color = border_color or bg
        self._command = command
        self._enabled = True

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    def set_enabled(self, enabled: bool) -> None:
        self._enabled = enabled
        if enabled:
            self.configure(bg=self._bg, fg=self._fg, cursor="hand2")
        else:
            self.configure(bg=T.BG_CARD_ALT, fg=T.TEXT_MUTED, cursor="arrow")

    def _on_enter(self, _event: tk.Event) -> None:
        if self._enabled:
            self.configure(bg=self._hover_bg)

    def _on_leave(self, _event: tk.Event) -> None:
        if self._enabled:
            self.configure(bg=self._bg)

    def _on_press(self, _event: tk.Event) -> None:
        if self._enabled:
            self.configure(bg=self._press_bg)

    def _on_release(self, event: tk.Event) -> None:
        if not self._enabled:
            return
        self.configure(bg=self._hover_bg)
        x, y = event.x, event.y
        if 0 <= x <= self.winfo_width() and 0 <= y <= self.winfo_height():
            if self._command:
                self._command()


class Fix2021App:
    """Aplicación de escritorio Fix2021 v1.0.0 con soporte multilenguaje (7 idiomas)."""

    def __init__(
        self,
        root: tk.Tk,
        cpu_info: Optional[CPUInfo] = None,
        language: Optional[str] = None,
        persist_language: bool = True,
    ) -> None:
        self.root = root
        self.root.title(APP_TITLE)
        self.root.configure(bg=T.BG_DARK)
        self.root.geometry("920x770")
        self.root.minsize(840, 660)

        T.configure_ttk_styles(self.root)
        self._load_window_icon()
        _enable_windows_dark_titlebar(self.root)

        self._persist_language = persist_language
        initial_lang = language if language in LANGUAGE_CODE_TO_NAME else load_saved_language()
        self.lang: str = initial_lang
        self.lang_var = tk.StringVar(value=LANGUAGE_CODE_TO_NAME[self.lang])

        self.cpu_info: CPUInfo = cpu_info if cpu_info is not None else detect_cpu()

        # Estado interactivo persistente entre cambios de idioma
        self.exe_path_var = tk.StringVar(value="")
        self.game_dir_var = tk.StringVar(value="")
        self.sider_opt_var = tk.BooleanVar(value=True)
        self.shortcut_opt_var = tk.BooleanVar(value=True)
        self.manual_opt_var = tk.BooleanVar(value=False)
        self.active_mask: int = self.cpu_info.recommended_mask
        self.thread_vars: Dict[int, tk.BooleanVar] = {}
        self.thread_meta: Dict[int, CoreInfo] = {}
        self.active_tab: str = "inicio"

        # Referencias a widgets de layout raíz
        self._nav_items: Dict[str, tuple[tk.Frame, tk.Label, tk.Frame]] = {}
        self._pages: Dict[str, tk.Frame] = {}
        self._header_frame: Optional[tk.Frame] = None
        self._nav_frame: Optional[tk.Frame] = None
        self._nav_divider: Optional[tk.Frame] = None
        self._container: Optional[tk.Frame] = None
        self._canvas: Optional[tk.Canvas] = None

        self._rebuild_ui()

    def t(self, key: str, **kwargs: object) -> str:
        """Devuelve la cadena localizada actual."""
        return get_text(self.lang, key, **kwargs)

    # ------------------------------------------------------------------
    # Construcción y reconstrucción completa al cambiar idioma
    # ------------------------------------------------------------------
    def _rebuild_ui(self) -> None:
        current_tab = self.active_tab
        manual_open = self.manual_opt_var.get()

        # Limpiar contenedores previos preservando las BooleanVar / StringVar
        for w in (self._header_frame, self._nav_frame, self._nav_divider, self._container):
            if w is not None:
                w.destroy()
        self._nav_items.clear()
        self._pages.clear()
        self.root.unbind_all("<MouseWheel>")

        self._build_header()
        self._build_navbar()
        self._build_content_container()
        self._build_tab_inicio()
        self._build_tab_ayuda()
        self._build_tab_acerca()

        self._refresh_cpu_widgets()
        if manual_open:
            self._manual_panel.pack(fill="x", pady=(8, 2))
            self._sync_manual_checkboxes_from_mask()
        self._refresh_exe_status()
        self._update_preview()
        self._switch_tab(current_tab)

    def set_language(self, lang_code: str) -> None:
        """Cambia el idioma de la interfaz al vuelo preservando el estado."""
        if lang_code not in LANGUAGE_CODE_TO_NAME or lang_code == self.lang:
            return
        self.lang = lang_code
        self.lang_var.set(LANGUAGE_CODE_TO_NAME[lang_code])
        if self._persist_language:
            save_language(lang_code)
        self._rebuild_ui()

    def _on_language_selected(self, _event: Optional[tk.Event] = None) -> None:
        selected_name = self.lang_var.get()
        code = LANGUAGE_NAME_TO_CODE.get(selected_name)
        if code:
            self.set_language(code)

    # ------------------------------------------------------------------
    # Carga de icono y cabecera visual
    # ------------------------------------------------------------------
    def _load_window_icon(self) -> None:
        ico_path = get_resource_path("assets/fix2021.ico")
        if ico_path.is_file():
            try:
                self.root.iconbitmap(default=str(ico_path))
            except tk.TclError:
                pass

    def _build_header(self) -> None:
        header = tk.Frame(self.root, bg=T.BG_HEADER, bd=0)
        header.pack(fill="x")
        self._header_frame = header

        inner = tk.Frame(header, bg=T.BG_HEADER)
        inner.pack(fill="x", padx=22, pady=(14, 10))

        logo = tk.Canvas(inner, width=42, height=42, bg=T.BG_HEADER, highlightthickness=0, bd=0)
        logo.pack(side="left", padx=(0, 14))
        _draw_mini_logo(logo, 42)

        title_block = tk.Frame(inner, bg=T.BG_HEADER)
        title_block.pack(side="left", fill="y")

        top_line = tk.Frame(title_block, bg=T.BG_HEADER)
        top_line.pack(anchor="w")

        tk.Label(
            top_line, text=APP_NAME, bg=T.BG_HEADER, fg=T.TEXT_PRIMARY, font=T.FONT_HERO
        ).pack(side="left")

        tk.Label(
            top_line,
            text=f"v{APP_VERSION}",
            bg=T.ACCENT_BLUE_SOFT,
            fg=T.ACCENT_BLUE,
            font=T.FONT_SMALL_BOLD,
            padx=8,
            pady=2,
            highlightbackground=T.ACCENT_BLUE,
            highlightthickness=1,
        ).pack(side="left", padx=(10, 0), pady=(4, 0))

        tk.Label(
            title_block,
            text=self.t("subtitle"),
            bg=T.BG_HEADER,
            fg=T.TEXT_SECONDARY,
            font=T.FONT_SMALL,
        ).pack(anchor="w")

        # Controles derechos: selector de idioma + distintivo
        right_tag = tk.Frame(inner, bg=T.BG_HEADER)
        right_tag.pack(side="right", anchor="center")

        lang_wrap = tk.Frame(right_tag, bg=T.BG_HEADER)
        lang_wrap.pack(side="right", padx=(10, 0))

        tk.Label(
            lang_wrap,
            text=self.t("lang_label"),
            bg=T.BG_HEADER,
            fg=T.TEXT_MUTED,
            font=T.FONT_SMALL_BOLD,
        ).pack(side="left", padx=(0, 6))

        self._lang_combo = ttk.Combobox(
            lang_wrap,
            textvariable=self.lang_var,
            values=[name for _, name in SUPPORTED_LANGUAGES],
            state="readonly",
            width=11,
            font=T.FONT_BODY_BOLD,
            style="Dark.TCombobox",
        )
        self._lang_combo.pack(side="left")
        self._lang_combo.bind("<<ComboboxSelected>>", self._on_language_selected)

        tk.Label(
            right_tag,
            text=self.t("header_badge"),
            bg=T.BG_CARD,
            fg=T.TEXT_SECONDARY,
            font=T.FONT_SMALL_BOLD,
            padx=10,
            pady=5,
            highlightbackground=T.BORDER,
            highlightthickness=1,
        ).pack(side="right")

        # Línea decorativa bicolor azul eléctrico -> magenta neón
        stripe = tk.Canvas(header, height=3, bg=T.BG_HEADER, highlightthickness=0, bd=0)
        stripe.pack(fill="x")

        def _paint_stripe(event: tk.Event) -> None:
            stripe.delete("all")
            w = max(event.width, 1)
            split = int(w * 0.62)
            stripe.create_rectangle(0, 0, split, 3, fill=T.ACCENT_BLUE, outline="")
            stripe.create_rectangle(split, 0, w, 3, fill=T.ACCENT_MAGENTA, outline="")

        stripe.bind("<Configure>", _paint_stripe)

    def _build_navbar(self) -> None:
        nav_wrap = tk.Frame(self.root, bg=T.BG_DARK)
        nav_wrap.pack(fill="x", padx=22, pady=(12, 0))
        self._nav_frame = nav_wrap

        tabs = [
            ("inicio", self.t("nav_inicio")),
            ("ayuda", self.t("nav_ayuda")),
            ("acerca", self.t("nav_acerca")),
        ]
        for key, label_text in tabs:
            item = tk.Frame(
                nav_wrap,
                bg=T.BG_NAV_IDLE,
                highlightbackground=T.BORDER,
                highlightthickness=1,
                cursor="hand2",
            )
            item.pack(side="left", padx=(0, 8))

            lbl = tk.Label(
                item,
                text=label_text,
                bg=T.BG_NAV_IDLE,
                fg=T.TEXT_SECONDARY,
                font=T.FONT_NAV,
                padx=26,
                pady=9,
                cursor="hand2",
            )
            lbl.pack(fill="x")

            indicator = tk.Frame(item, bg=T.BG_NAV_IDLE, height=3)
            indicator.pack(fill="x")

            for widget in (item, lbl, indicator):
                widget.bind("<Button-1>", lambda _e, k=key: self._switch_tab(k))
                widget.bind("<Enter>", lambda _e, k=key: self._on_nav_hover(k, True))
                widget.bind("<Leave>", lambda _e, k=key: self._on_nav_hover(k, False))

            self._nav_items[key] = (item, lbl, indicator)

        div = tk.Frame(self.root, bg=T.BORDER, height=1)
        div.pack(fill="x", padx=22, pady=(8, 0))
        self._nav_divider = div

    def _on_nav_hover(self, key: str, entering: bool) -> None:
        if key == self.active_tab:
            return
        item, lbl, indicator = self._nav_items[key]
        bg = T.BG_NAV_HOVER if entering else T.BG_NAV_IDLE
        fg = T.TEXT_PRIMARY if entering else T.TEXT_SECONDARY
        item.configure(bg=bg)
        lbl.configure(bg=bg, fg=fg)
        indicator.configure(bg=bg)

    def _switch_tab(self, key: str) -> None:
        self.active_tab = key
        for tab_key, (item, lbl, indicator) in self._nav_items.items():
            if tab_key == key:
                item.configure(bg=T.BG_CARD, highlightbackground=T.ACCENT_BLUE)
                lbl.configure(bg=T.BG_CARD, fg=T.TEXT_PRIMARY)
                indicator.configure(bg=T.ACCENT_BLUE)
            else:
                item.configure(bg=T.BG_NAV_IDLE, highlightbackground=T.BORDER)
                lbl.configure(bg=T.BG_NAV_IDLE, fg=T.TEXT_SECONDARY)
                indicator.configure(bg=T.BG_NAV_IDLE)

        for tab_key, frame in self._pages.items():
            if tab_key == key:
                frame.pack(fill="both", expand=True)
            else:
                frame.pack_forget()

    def _build_content_container(self) -> None:
        self._container = tk.Frame(self.root, bg=T.BG_DARK)
        self._container.pack(fill="both", expand=True, padx=22, pady=(12, 14))

    # ------------------------------------------------------------------
    # Pestaña 1: Inicio (con scroll limpio)
    # ------------------------------------------------------------------
    def _build_tab_inicio(self) -> None:
        page = tk.Frame(self._container, bg=T.BG_DARK)
        self._pages["inicio"] = page

        canvas = tk.Canvas(page, bg=T.BG_DARK, highlightthickness=0, bd=0)
        self._canvas = canvas
        scrollbar = ttk.Scrollbar(
            page, orient="vertical", command=canvas.yview, style="Dark.Vertical.TScrollbar"
        )
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y", padx=(6, 0))
        canvas.pack(side="left", fill="both", expand=True)

        inner = tk.Frame(canvas, bg=T.BG_DARK)
        inner_window = canvas.create_window((0, 0), window=inner, anchor="nw")

        def _sync_scroll_region(_event: Optional[tk.Event] = None) -> None:
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _sync_width(event: tk.Event) -> None:
            canvas.itemconfigure(inner_window, width=event.width)

        inner.bind("<Configure>", _sync_scroll_region)
        canvas.bind("<Configure>", _sync_width)

        def _on_mousewheel(event: tk.Event) -> None:
            if self.active_tab != "inicio" or not canvas.winfo_exists():
                return
            bbox = canvas.bbox("all")
            if bbox and (bbox[3] - bbox[1]) > canvas.winfo_height():
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        # --- Tarjeta 1: Resumen de CPU ---
        cpu_card = CardFrame(inner, padding=(16, 14))
        cpu_card.pack(fill="x", pady=(0, 12))

        cpu_hdr = tk.Frame(cpu_card.body, bg=T.BG_CARD)
        cpu_hdr.pack(fill="x", pady=(0, 10))

        tk.Label(
            cpu_hdr,
            text=self.t("cpu_section"),
            bg=T.BG_CARD,
            fg=T.ACCENT_BLUE,
            font=T.FONT_SECTION,
        ).pack(side="left")

        self._cpu_badge = tk.Label(
            cpu_hdr,
            text="",
            bg=T.ACCENT_BLUE_SOFT,
            fg=T.ACCENT_BLUE,
            font=T.FONT_SMALL_BOLD,
            padx=9,
            pady=2,
            highlightbackground=T.ACCENT_BLUE,
            highlightthickness=1,
        )
        self._cpu_badge.pack(side="left", padx=(10, 0))

        FlatButton(
            cpu_hdr,
            text=self.t("btn_rescan"),
            command=self._rescan_cpu,
            bg=T.BG_CARD_ALT,
            hover_bg=T.BG_NAV_HOVER,
            fg=T.TEXT_SECONDARY,
            border_color=T.BORDER,
            font=T.FONT_SMALL_BOLD,
            padx=10,
            pady=3,
        ).pack(side="right")

        model_row = tk.Frame(cpu_card.body, bg=T.BG_CARD_ALT, highlightbackground=T.BORDER, highlightthickness=1)
        model_row.pack(fill="x", pady=(0, 10))

        self._vendor_chip = tk.Label(
            model_row,
            text="",
            bg=T.ACCENT_BLUE,
            fg=T.TEXT_PRIMARY,
            font=T.FONT_SMALL_BOLD,
            padx=9,
            pady=5,
        )
        self._vendor_chip.pack(side="left", padx=(8, 10), pady=7)

        self._model_label = tk.Label(
            model_row,
            text="",
            bg=T.BG_CARD_ALT,
            fg=T.TEXT_PRIMARY,
            font=T.FONT_TITLE,
            anchor="w",
        )
        self._model_label.pack(side="left", fill="x", expand=True, padx=(0, 10))

        metrics = tk.Frame(cpu_card.body, bg=T.BG_CARD)
        metrics.pack(fill="x")
        for col in range(3):
            metrics.columnconfigure(col, weight=1, uniform="metrics")

        m1 = self._create_metric_tile(metrics, self.t("metric_total"))
        m1.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self._total_val = tk.Label(m1, text="-", bg=T.BG_DARK, fg=T.TEXT_PRIMARY, font=T.FONT_TITLE)
        self._total_val.pack(anchor="w")
        self._total_sub = tk.Label(m1, text="-", bg=T.BG_DARK, fg=T.TEXT_SECONDARY, font=T.FONT_SMALL)
        self._total_sub.pack(anchor="w", pady=(2, 0))

        m2 = self._create_metric_tile(metrics, self.t("metric_hp"))
        m2.grid(row=0, column=1, sticky="nsew", padx=4)
        self._hp_val = tk.Label(m2, text="-", bg=T.BG_DARK, fg=T.TEXT_PRIMARY, font=T.FONT_TITLE)
        self._hp_val.pack(anchor="w")
        self._hp_sub = tk.Label(m2, text="-", bg=T.BG_DARK, fg=T.TEXT_SECONDARY, font=T.FONT_SMALL)
        self._hp_sub.pack(anchor="w", pady=(2, 0))

        m3 = self._create_metric_tile(metrics, self.t("metric_mask"))
        m3.grid(row=0, column=2, sticky="nsew", padx=(8, 0))
        mask_row = tk.Frame(m3, bg=T.BG_DARK)
        mask_row.pack(fill="x")
        self._mask_val = tk.Label(
            mask_row, text="0x0000000000000000", bg=T.BG_DARK, fg=T.ACCENT_BLUE, font=T.FONT_MASK
        )
        self._mask_val.pack(side="left")
        self._copy_btn = FlatButton(
            mask_row,
            text=self.t("btn_copy"),
            command=self._copy_mask,
            bg=T.BG_CARD,
            hover_bg=T.BG_NAV_HOVER,
            fg=T.TEXT_SECONDARY,
            border_color=T.BORDER,
            font=T.FONT_SMALL_BOLD,
            padx=7,
            pady=2,
        )
        self._copy_btn.pack(side="right", padx=(6, 0))
        self._mask_sub = tk.Label(m3, text="-", bg=T.BG_DARK, fg=T.TEXT_SECONDARY, font=T.FONT_SMALL)
        self._mask_sub.pack(anchor="w", pady=(2, 0))

        self._cpu_notice = tk.Label(
            cpu_card.body,
            text="",
            bg=T.ACCENT_BLUE_SOFT,
            fg=T.TEXT_PRIMARY,
            font=T.FONT_SMALL,
            anchor="w",
            justify="left",
            wraplength=780,
            padx=10,
            pady=7,
            highlightbackground=T.ACCENT_BLUE,
            highlightthickness=1,
        )
        self._cpu_notice.pack(fill="x", pady=(10, 0))

        strip_hdr = tk.Frame(cpu_card.body, bg=T.BG_CARD)
        strip_hdr.pack(fill="x", pady=(10, 4))
        tk.Label(
            strip_hdr,
            text=self.t("thread_map_title"),
            bg=T.BG_CARD,
            fg=T.TEXT_SECONDARY,
            font=T.FONT_SMALL_BOLD,
        ).pack(side="left")
        tk.Label(
            strip_hdr,
            text=self.t("thread_map_legend"),
            bg=T.BG_CARD,
            fg=T.TEXT_MUTED,
            font=T.FONT_SMALL,
        ).pack(side="right")

        self._thread_strip = tk.Frame(cpu_card.body, bg=T.BG_CARD)
        self._thread_strip.pack(fill="x")

        # --- Tarjeta 2: Selector de ejecutable y opciones ---
        exe_card = CardFrame(inner, padding=(16, 14))
        exe_card.pack(fill="x", pady=(0, 12))

        tk.Label(
            exe_card.body,
            text=self.t("exe_section"),
            bg=T.BG_CARD,
            fg=T.ACCENT_BLUE,
            font=T.FONT_SECTION,
        ).pack(anchor="w", pady=(0, 8))

        picker_row = tk.Frame(exe_card.body, bg=T.BG_CARD)
        picker_row.pack(fill="x", pady=(0, 6))

        exe_entry = tk.Entry(
            picker_row,
            textvariable=self.exe_path_var,
            state="readonly",
            readonlybackground=T.BG_DARK,
            fg=T.TEXT_PRIMARY,
            font=T.FONT_MONO,
            relief="flat",
            highlightbackground=T.BORDER,
            highlightcolor=T.ACCENT_BLUE,
            highlightthickness=1,
            insertbackground=T.TEXT_PRIMARY,
        )
        exe_entry.pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 10))

        FlatButton(
            picker_row,
            text=self.t("btn_browse"),
            command=self._choose_exe,
            bg=T.ACCENT_BLUE,
            hover_bg=T.ACCENT_BLUE_HOVER,
            press_bg="#0086CC",
            fg=T.TEXT_PRIMARY,
            font=T.FONT_BODY_BOLD,
            padx=16,
            pady=7,
        ).pack(side="right")

        meta_row = tk.Frame(exe_card.body, bg=T.BG_CARD)
        meta_row.pack(fill="x", pady=(0, 10))

        tk.Label(
            meta_row, text=self.t("dest_folder_label"), bg=T.BG_CARD, fg=T.TEXT_MUTED, font=T.FONT_SMALL_BOLD
        ).pack(side="left")
        tk.Label(
            meta_row,
            textvariable=self.game_dir_var,
            bg=T.BG_CARD,
            fg=T.TEXT_SECONDARY,
            font=T.FONT_SMALL,
        ).pack(side="left", padx=(6, 12))

        self._sider_status = tk.Label(
            meta_row,
            text=self.t("sider_none"),
            bg=T.BG_CARD_ALT,
            fg=T.TEXT_MUTED,
            font=T.FONT_SMALL_BOLD,
            padx=8,
            pady=2,
            highlightbackground=T.BORDER,
            highlightthickness=1,
        )
        self._sider_status.pack(side="right")

        tk.Frame(exe_card.body, bg=T.BORDER, height=1).pack(fill="x", pady=(0, 8))

        ttk.Checkbutton(
            exe_card.body,
            text=self.t("opt_sider"),
            variable=self.sider_opt_var,
            style="Dark.TCheckbutton",
            command=self._update_preview,
        ).pack(anchor="w", pady=1)

        ttk.Checkbutton(
            exe_card.body,
            text=self.t("opt_shortcut"),
            variable=self.shortcut_opt_var,
            style="Dark.TCheckbutton",
        ).pack(anchor="w", pady=1)

        ttk.Checkbutton(
            exe_card.body,
            text=self.t("opt_manual"),
            variable=self.manual_opt_var,
            style="Dark.TCheckbutton",
            command=self._toggle_manual_panel,
        ).pack(anchor="w", pady=1)

        self._manual_panel = tk.Frame(
            exe_card.body,
            bg=T.BG_DARK,
            highlightbackground=T.BORDER,
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        manual_hdr = tk.Frame(self._manual_panel, bg=T.BG_DARK)
        manual_hdr.pack(fill="x", pady=(0, 8))
        tk.Label(
            manual_hdr,
            text=self.t("manual_title"),
            bg=T.BG_DARK,
            fg=T.TEXT_PRIMARY,
            font=T.FONT_SMALL_BOLD,
        ).pack(side="left")

        preset_bar = tk.Frame(manual_hdr, bg=T.BG_DARK)
        preset_bar.pack(side="right")

        for label, cb in (
            (self.t("preset_hp"), self._preset_high_perf),
            (self.t("preset_all"), self._preset_all),
            (self.t("preset_no_smt"), self._preset_no_smt),
            (self.t("preset_invert"), self._preset_invert),
        ):
            FlatButton(
                preset_bar,
                text=label,
                command=cb,
                bg=T.BG_CARD,
                hover_bg=T.BG_NAV_HOVER,
                fg=T.TEXT_SECONDARY,
                border_color=T.BORDER,
                font=T.FONT_SMALL_BOLD,
                padx=8,
                pady=3,
            ).pack(side="left", padx=(4, 0))

        self._manual_grid = tk.Frame(self._manual_panel, bg=T.BG_DARK)
        self._manual_grid.pack(fill="x")

        # --- Tarjeta 3: Vista previa y CTA principal ---
        gen_card = CardFrame(inner, padding=(16, 14))
        gen_card.pack(fill="x", pady=(0, 4))

        gen_hdr = tk.Frame(gen_card.body, bg=T.BG_CARD)
        gen_hdr.pack(fill="x", pady=(0, 8))
        tk.Label(
            gen_hdr,
            text=self.t("preview_section", bat=BAT_FILENAME.upper()),
            bg=T.BG_CARD,
            fg=T.ACCENT_BLUE,
            font=T.FONT_SECTION,
        ).pack(side="left")

        tk.Label(
            gen_hdr,
            text=self.t("preview_safe_note"),
            bg=T.BG_CARD,
            fg=T.TEXT_MUTED,
            font=T.FONT_SMALL,
        ).pack(side="right")

        body_row = tk.Frame(gen_card.body, bg=T.BG_CARD)
        body_row.pack(fill="x")

        self._preview_text = tk.Text(
            body_row,
            height=4,
            bg=T.BG_DARK,
            fg=T.TEXT_PRIMARY,
            font=T.FONT_MONO,
            relief="flat",
            highlightbackground=T.BORDER,
            highlightthickness=1,
            padx=10,
            pady=8,
            state="disabled",
            wrap="none",
        )
        self._preview_text.pack(side="left", fill="x", expand=True, padx=(0, 14))

        cta_wrap = tk.Frame(body_row, bg=T.BG_CARD)
        cta_wrap.pack(side="right", fill="y")

        self._generate_btn = FlatButton(
            cta_wrap,
            text=self.t("btn_generate"),
            command=self._on_generate,
            bg=T.ACCENT_MAGENTA,
            hover_bg=T.ACCENT_MAGENTA_HOVER,
            press_bg=T.ACCENT_MAGENTA_PRESS,
            fg=T.TEXT_PRIMARY,
            font=T.FONT_CTA,
            padx=26,
            pady=18,
        )
        self._generate_btn.pack(expand=True, fill="both")

        self._result_banner = tk.Label(
            gen_card.body,
            text="",
            bg=T.BG_CARD,
            fg=T.TEXT_SECONDARY,
            font=T.FONT_SMALL_BOLD,
            anchor="w",
            justify="left",
            wraplength=780,
            padx=10,
            pady=7,
        )

    def _create_metric_tile(self, parent: tk.Widget, title: str) -> tk.Frame:
        outer = tk.Frame(
            parent, bg=T.BG_DARK, highlightbackground=T.BORDER, highlightthickness=1, padx=12, pady=10
        )
        tk.Label(outer, text=title, bg=T.BG_DARK, fg=T.TEXT_MUTED, font=T.FONT_SMALL_BOLD).pack(
            anchor="w", pady=(0, 4)
        )
        return outer

    # ------------------------------------------------------------------
    # Pestaña 2: Ayuda
    # ------------------------------------------------------------------
    def _build_tab_ayuda(self) -> None:
        page = tk.Frame(self._container, bg=T.BG_DARK)
        self._pages["ayuda"] = page

        card = CardFrame(page, padding=(20, 18))
        card.pack(fill="both", expand=True)

        tk.Label(
            card.body,
            text=self.t("help_title"),
            bg=T.BG_CARD,
            fg=T.ACCENT_BLUE,
            font=T.FONT_TITLE,
        ).pack(anchor="w", pady=(0, 4))

        tk.Label(
            card.body,
            text=self.t("help_intro"),
            bg=T.BG_CARD,
            fg=T.TEXT_SECONDARY,
            font=T.FONT_BODY,
            wraplength=790,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(0, 14))

        steps = [
            ("01", self.t("help_s1_title"), self.t("help_s1_desc")),
            ("02", self.t("help_s2_title"), self.t("help_s2_desc")),
            ("03", self.t("help_s3_title"), self.t("help_s3_desc")),
            ("04", self.t("help_s4_title"), self.t("help_s4_desc")),
        ]

        for num, title, desc in steps:
            row = tk.Frame(card.body, bg=T.BG_DARK, highlightbackground=T.BORDER, highlightthickness=1)
            row.pack(fill="x", pady=(0, 8))
            tk.Label(
                row,
                text=num,
                bg=T.ACCENT_BLUE_SOFT,
                fg=T.ACCENT_BLUE,
                font=T.FONT_TITLE,
                width=4,
                pady=12,
            ).pack(side="left", fill="y")
            text_col = tk.Frame(row, bg=T.BG_DARK, padx=14, pady=9)
            text_col.pack(side="left", fill="both", expand=True)
            tk.Label(text_col, text=title, bg=T.BG_DARK, fg=T.TEXT_PRIMARY, font=T.FONT_BODY_BOLD).pack(
                anchor="w"
            )
            tk.Label(
                text_col,
                text=desc,
                bg=T.BG_DARK,
                fg=T.TEXT_SECONDARY,
                font=T.FONT_SMALL,
                wraplength=700,
                justify="left",
                anchor="w",
            ).pack(anchor="w", pady=(2, 0))

        tips_box = tk.Frame(
            card.body,
            bg=T.WARNING_BG,
            highlightbackground=T.WARNING,
            highlightthickness=1,
            padx=14,
            pady=10,
        )
        tips_box.pack(fill="x", pady=(8, 0))
        tk.Label(
            tips_box,
            text=self.t("help_tips_title"),
            bg=T.WARNING_BG,
            fg=T.WARNING,
            font=T.FONT_SECTION,
        ).pack(anchor="w", pady=(0, 4))

        tk.Label(
            tips_box,
            text=self.t("help_tips_body"),
            bg=T.WARNING_BG,
            fg=T.TEXT_PRIMARY,
            font=T.FONT_SMALL,
            justify="left",
            anchor="w",
            wraplength=760,
        ).pack(anchor="w")

    # ------------------------------------------------------------------
    # Pestaña 3: Acerca de
    # ------------------------------------------------------------------
    def _build_tab_acerca(self) -> None:
        page = tk.Frame(self._container, bg=T.BG_DARK)
        self._pages["acerca"] = page

        card = CardFrame(page, padding=(24, 22))
        card.pack(fill="both", expand=True)

        hero = tk.Frame(card.body, bg=T.BG_CARD)
        hero.pack(fill="x", pady=(0, 16))

        logo = tk.Canvas(hero, width=64, height=64, bg=T.BG_CARD, highlightthickness=0, bd=0)
        logo.pack(side="left", padx=(0, 18))
        _draw_mini_logo(logo, 64)

        info = tk.Frame(hero, bg=T.BG_CARD)
        info.pack(side="left", fill="y")
        tk.Label(info, text=APP_NAME, bg=T.BG_CARD, fg=T.TEXT_PRIMARY, font=(T.FONT_FAMILY, 22, "bold")).pack(
            anchor="w"
        )
        tk.Label(
            info,
            text=self.t("about_meta", version=APP_VERSION),
            bg=T.BG_CARD,
            fg=T.ACCENT_BLUE,
            font=T.FONT_BODY_BOLD,
        ).pack(anchor="w", pady=(2, 0))
        tk.Label(
            info,
            text=self.t("subtitle"),
            bg=T.BG_CARD,
            fg=T.TEXT_SECONDARY,
            font=T.FONT_SMALL,
        ).pack(anchor="w", pady=(2, 0))

        tk.Frame(card.body, bg=T.BORDER, height=1).pack(fill="x", pady=(0, 16))

        tk.Label(
            card.body,
            text=self.t("about_how_title"),
            bg=T.BG_CARD,
            fg=T.ACCENT_BLUE,
            font=T.FONT_SECTION,
        ).pack(anchor="w", pady=(0, 6))

        tk.Label(
            card.body,
            text=self.t("about_how_body"),
            bg=T.BG_CARD,
            fg=T.TEXT_SECONDARY,
            font=T.FONT_BODY,
            wraplength=770,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(0, 16))

        safe_box = tk.Frame(
            card.body,
            bg=T.SUCCESS_BG,
            highlightbackground=T.SUCCESS,
            highlightthickness=1,
            padx=14,
            pady=12,
        )
        safe_box.pack(fill="x", pady=(0, 16))
        tk.Label(
            safe_box,
            text=self.t("about_safe_title"),
            bg=T.SUCCESS_BG,
            fg=T.SUCCESS,
            font=T.FONT_BODY_BOLD,
        ).pack(anchor="w")
        tk.Label(
            safe_box,
            text=self.t("about_safe_body"),
            bg=T.SUCCESS_BG,
            fg=T.TEXT_PRIMARY,
            font=T.FONT_SMALL,
            wraplength=740,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(3, 0))

        build_box = tk.Frame(
            card.body,
            bg=T.BG_DARK,
            highlightbackground=T.BORDER,
            highlightthickness=1,
            padx=14,
            pady=10,
        )
        build_box.pack(fill="x")
        tk.Label(
            build_box,
            text=self.t("about_build_title"),
            bg=T.BG_DARK,
            fg=T.TEXT_MUTED,
            font=T.FONT_SMALL_BOLD,
        ).pack(anchor="w", pady=(0, 4))
        tk.Label(
            build_box,
            text=PYINSTALLER_CMD,
            bg=T.BG_DARK,
            fg=T.ACCENT_BLUE,
            font=T.FONT_MONO_SMALL,
            anchor="w",
        ).pack(anchor="w")

        tk.Label(
            card.body,
            text=self.t("about_disclaimer"),
            bg=T.BG_CARD,
            fg=T.TEXT_MUTED,
            font=T.FONT_SMALL,
            wraplength=770,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(14, 0))

    # ------------------------------------------------------------------
    # Lógica de CPU y actualización de widgets
    # ------------------------------------------------------------------
    def _rescan_cpu(self) -> None:
        self.cpu_info = detect_cpu()
        self.active_mask = self.cpu_info.recommended_mask
        self._refresh_cpu_widgets()
        self._update_preview()

    def _refresh_cpu_widgets(self) -> None:
        info = self.cpu_info
        self._model_label.configure(text=info.model_name)

        vendor_bg = T.ACCENT_BLUE if info.vendor == "Intel" else (T.ACCENT_MAGENTA if info.vendor == "AMD" else T.BORDER)
        self._vendor_chip.configure(text=info.vendor.upper(), bg=vendor_bg)

        self._total_val.configure(text=f"{info.total_cores} / {info.total_threads}")
        group_note = (
            self.t("group_note_multi", group0=info.group0_threads)
            if info.has_multiple_groups
            else self.t("group_note_single")
        )
        self._total_sub.configure(
            text=self.t(
                "metric_total_sub",
                cores=info.total_cores,
                threads=info.total_threads,
                group_note=group_note,
            )
        )

        if info.error:
            self._cpu_badge.configure(
                text=self.t("cpu_badge_error"),
                bg=T.DANGER_BG,
                fg=T.DANGER,
                highlightbackground=T.DANGER,
            )
            self._hp_val.configure(text="-")
            self._hp_sub.configure(text=self.t("metric_hp_na"))
            self._cpu_notice.configure(
                text=self.t("notice_error", error=info.error),
                bg=T.DANGER_BG,
                fg=T.DANGER,
                highlightbackground=T.DANGER,
            )
        elif info.is_hybrid:
            self._cpu_badge.configure(
                text=self.t("cpu_badge_hybrid"),
                bg=T.ACCENT_BLUE_SOFT,
                fg=T.ACCENT_BLUE,
                highlightbackground=T.ACCENT_BLUE,
            )
            self._hp_val.configure(text=f"{info.high_perf_cores} / {info.high_perf_threads}")
            self._hp_sub.configure(text=self.t("metric_hp_sub_hybrid", cls=info.highest_efficiency_class))
            classes_txt = ", ".join(str(c) for c in info.efficiency_classes)
            extra = self.t("notice_multi_group_extra") if info.has_multiple_groups else ""
            self._cpu_notice.configure(
                text=self.t(
                    "notice_hybrid",
                    classes=classes_txt,
                    threads=info.high_perf_threads,
                    highest=info.highest_efficiency_class,
                    extra=extra,
                ),
                bg=T.ACCENT_BLUE_SOFT,
                fg=T.TEXT_PRIMARY,
                highlightbackground=T.ACCENT_BLUE,
            )
        else:
            self._cpu_badge.configure(
                text=self.t("cpu_badge_non_hybrid"),
                bg=T.WARNING_BG,
                fg=T.WARNING,
                highlightbackground=T.WARNING,
            )
            self._hp_val.configure(text=f"{info.total_cores} / {info.group0_threads}")
            self._hp_sub.configure(text=self.t("metric_hp_sub_all", cls=info.highest_efficiency_class))
            self._cpu_notice.configure(
                text=self.t("notice_non_hybrid"),
                bg=T.WARNING_BG,
                fg=T.TEXT_PRIMARY,
                highlightbackground=T.WARNING,
            )

        self._rebuild_manual_grid()
        self._update_mask_display()

    def _rebuild_manual_grid(self) -> None:
        for w in self._manual_grid.winfo_children():
            w.destroy()
        self.thread_vars.clear()
        self.thread_meta.clear()

        for core in self.cpu_info.cores:
            for tid in core.thread_indices:
                if 0 <= tid < 64:
                    self.thread_meta[tid] = core

        selected_set: Set[int] = set(threads_from_mask(self.active_mask))
        all_threads = sorted(self.thread_meta.keys())

        if not all_threads:
            tk.Label(
                self._manual_grid,
                text=self.t("manual_empty"),
                bg=T.BG_DARK,
                fg=T.TEXT_MUTED,
                font=T.FONT_SMALL,
            ).pack(anchor="w")
            return

        cols = 8 if len(all_threads) >= 8 else max(len(all_threads), 1)
        for i, tid in enumerate(all_threads):
            core = self.thread_meta[tid]
            var = tk.BooleanVar(value=(tid in selected_set))
            self.thread_vars[tid] = var

            r, c = divmod(i, cols)
            cell = tk.Frame(self._manual_grid, bg=T.BG_DARK, padx=2, pady=2)
            cell.grid(row=r, column=c, sticky="w")

            dot_color = T.ACCENT_BLUE if core.is_high_perf else T.TEXT_MUTED
            kind = "P" if (self.cpu_info.is_hybrid and core.is_high_perf) else ("E" if self.cpu_info.is_hybrid else "C")
            cb = tk.Checkbutton(
                cell,
                text=f"T{tid:02d} {kind}{core.core_index}",
                variable=var,
                bg=T.BG_CARD,
                fg=dot_color,
                activebackground=T.BG_CARD_ALT,
                activeforeground=T.TEXT_PRIMARY,
                selectcolor=T.BG_DARK,
                font=T.FONT_MONO_SMALL,
                highlightbackground=T.BORDER,
                highlightthickness=1,
                padx=5,
                pady=2,
                command=self._on_manual_thread_change,
            )
            cb.pack()

    def _refresh_thread_strip(self) -> None:
        for w in self._thread_strip.winfo_children():
            w.destroy()

        all_threads = sorted(self.thread_meta.keys())
        if not all_threads:
            return
        active_set = set(threads_from_mask(self.active_mask))
        per_row = 16 if len(all_threads) <= 32 else 24
        row_frame: Optional[tk.Frame] = None
        for idx, tid in enumerate(all_threads):
            if idx % per_row == 0:
                row_frame = tk.Frame(self._thread_strip, bg=T.BG_CARD)
                row_frame.pack(fill="x", pady=(0, 3))
            core = self.thread_meta[tid]
            is_on = tid in active_set
            if is_on:
                bg = T.ACCENT_BLUE if core.is_high_perf else T.ACCENT_MAGENTA
                fg = T.TEXT_PRIMARY
                border = bg
            else:
                bg = T.BG_DARK
                fg = T.TEXT_MUTED
                border = T.BORDER
            chip = tk.Label(
                row_frame,
                text=f"{tid}",
                bg=bg,
                fg=fg,
                font=T.FONT_MONO_SMALL,
                width=3,
                pady=3,
                highlightbackground=border,
                highlightthickness=1,
            )
            chip.pack(side="left", padx=(0, 3))

    def _update_mask_display(self) -> None:
        mask_hex = format_affinity_mask(self.active_mask)
        count = len(threads_from_mask(self.active_mask))
        self._mask_val.configure(text=mask_hex)
        if count == 0:
            self._mask_sub.configure(text=self.t("mask_none"), fg=T.DANGER)
        elif self.active_mask == self.cpu_info.recommended_mask:
            key = "mask_auto_hybrid" if self.cpu_info.is_hybrid else "mask_auto_non_hybrid"
            self._mask_sub.configure(text=self.t(key, count=count), fg=T.TEXT_SECONDARY)
        else:
            self._mask_sub.configure(text=self.t("mask_manual", count=count), fg=T.ACCENT_MAGENTA)
        self._refresh_thread_strip()

    def _toggle_manual_panel(self) -> None:
        if self.manual_opt_var.get():
            self._manual_panel.pack(fill="x", pady=(8, 2))
            self._sync_manual_checkboxes_from_mask()
        else:
            self._manual_panel.pack_forget()
            self.active_mask = self.cpu_info.recommended_mask
            self._update_mask_display()
            self._update_preview()

    def _sync_manual_checkboxes_from_mask(self) -> None:
        active_set = set(threads_from_mask(self.active_mask))
        for tid, var in self.thread_vars.items():
            var.set(tid in active_set)

    def _on_manual_thread_change(self) -> None:
        chosen = [tid for tid, var in self.thread_vars.items() if var.get()]
        self.active_mask = mask_from_threads(chosen)
        self._update_mask_display()
        self._update_preview()

    def _preset_high_perf(self) -> None:
        self.active_mask = self.cpu_info.recommended_mask
        self._sync_manual_checkboxes_from_mask()
        self._update_mask_display()
        self._update_preview()

    def _preset_all(self) -> None:
        self.active_mask = mask_from_threads(self.thread_meta.keys())
        self._sync_manual_checkboxes_from_mask()
        self._update_mask_display()
        self._update_preview()

    def _preset_no_smt(self) -> None:
        chosen: List[int] = []
        target_cores = [c for c in self.cpu_info.cores if c.is_high_perf] or list(self.cpu_info.cores)
        for core in target_cores:
            if core.thread_indices:
                chosen.append(core.thread_indices[0])
        self.active_mask = mask_from_threads(chosen)
        self._sync_manual_checkboxes_from_mask()
        self._update_mask_display()
        self._update_preview()

    def _preset_invert(self) -> None:
        chosen = [tid for tid, var in self.thread_vars.items() if not var.get()]
        self.active_mask = mask_from_threads(chosen)
        self._sync_manual_checkboxes_from_mask()
        self._update_mask_display()
        self._update_preview()

    def _copy_mask(self) -> None:
        mask_hex = format_affinity_mask(self.active_mask)
        self.root.clipboard_clear()
        self.root.clipboard_append(mask_hex)
        self._copy_btn.configure(text=self.t("btn_copied"), fg=T.SUCCESS)
        self.root.after(
            1400,
            lambda: self._copy_btn.winfo_exists()
            and self._copy_btn.configure(text=self.t("btn_copy"), fg=T.TEXT_SECONDARY),
        )

    # ------------------------------------------------------------------
    # Selección de ejecutable, vista previa y generación
    # ------------------------------------------------------------------
    def _choose_exe(self) -> None:
        current = self.exe_path_var.get().strip()
        initial_dir = str(Path(current).parent) if current and Path(current).parent.exists() else None
        selected = filedialog.askopenfilename(
            title=self.t("dialog_select_exe_title"),
            initialdir=initial_dir,
            filetypes=[(self.t("dialog_ft_exe"), "*.exe"), (self.t("dialog_ft_all"), "*.*")],
        )
        if not selected:
            return
        self.exe_path_var.set(selected)
        self._refresh_exe_status()
        self._update_preview()
        self._hide_result_banner()

    def _refresh_exe_status(self) -> None:
        raw = self.exe_path_var.get().strip()
        if not raw:
            self.game_dir_var.set(self.t("dest_folder_none"))
            self._sider_status.configure(
                text=self.t("sider_none"),
                bg=T.BG_CARD_ALT,
                fg=T.TEXT_MUTED,
                highlightbackground=T.BORDER,
            )
            return

        exe = Path(raw)
        self.game_dir_var.set(str(exe.parent))
        sider = detect_sider(exe)
        if sider is not None:
            self._sider_status.configure(
                text=self.t("sider_found"),
                bg=T.SUCCESS_BG,
                fg=T.SUCCESS,
                highlightbackground=T.SUCCESS,
            )
        else:
            self._sider_status.configure(
                text=self.t("sider_missing"),
                bg=T.BG_CARD_ALT,
                fg=T.TEXT_MUTED,
                highlightbackground=T.BORDER,
            )

    def _update_preview(self) -> None:
        raw = self.exe_path_var.get().strip()
        exe_name = Path(raw).name if raw else "PES2021.exe"
        include_sider = bool(raw and self.sider_opt_var.get() and detect_sider(raw) is not None)

        if self.active_mask == 0:
            preview = self.t("preview_zero_mask")
        else:
            preview = build_bat_content(
                exe_name=exe_name,
                affinity_mask=self.active_mask,
                include_sider=include_sider,
            ).replace("\r\n", "\n").rstrip("\n")

        self._preview_text.configure(state="normal")
        self._preview_text.delete("1.0", "end")
        self._preview_text.insert("1.0", preview)
        self._preview_text.configure(state="disabled")

    def _show_result_banner(self, message: str, kind: str = "success") -> None:
        styles = {
            "success": (T.SUCCESS_BG, T.SUCCESS, T.SUCCESS),
            "warning": (T.WARNING_BG, T.WARNING, T.WARNING),
            "error": (T.DANGER_BG, T.DANGER, T.DANGER),
        }
        bg, fg, border = styles.get(kind, styles["success"])
        self._result_banner.configure(
            text=message,
            bg=bg,
            fg=fg,
            highlightbackground=border,
            highlightthickness=1,
        )
        self._result_banner.pack(fill="x", pady=(10, 0))

    def _hide_result_banner(self) -> None:
        self._result_banner.pack_forget()

    def _on_generate(self) -> None:
        raw = self.exe_path_var.get().strip()
        if not raw:
            self._show_result_banner(self.t("warn_no_exe_banner"), "warning")
            messagebox.showwarning(APP_TITLE, self.t("warn_no_exe_dialog"))
            return

        if self.active_mask == 0:
            self._show_result_banner(self.t("err_zero_mask_banner"), "error")
            messagebox.showerror(APP_TITLE, self.t("err_zero_mask_dialog"))
            return

        try:
            gen = generate_bat(
                exe_path=raw,
                affinity_mask=self.active_mask,
                use_sider_if_present=self.sider_opt_var.get(),
            )
        except Exception as exc:
            self._show_result_banner(self.t("err_gen_banner", error=exc), "error")
            messagebox.showerror(APP_TITLE, self.t("err_gen_dialog", bat=BAT_FILENAME, error=exc))
            return

        shortcut_line = ""
        banner_kind = "success"

        if self.shortcut_opt_var.get():
            try:
                shortcut_name = f"{gen.exe_path.stem} (Fix2021)"
                desc = self.t("shortcut_desc", exe=gen.exe_path.name, app=APP_NAME, version=APP_VERSION)
                lnk_path = create_desktop_shortcut(
                    bat_path=gen.bat_path,
                    exe_path=gen.exe_path,
                    shortcut_name=shortcut_name,
                    description=desc,
                )
                gen.shortcut_path = lnk_path
                shortcut_line = self.t("res_shortcut_ok", path=lnk_path)
            except Exception as exc:
                gen.shortcut_error = str(exc)
                banner_kind = "warning"
                shortcut_line = self.t("res_shortcut_err", error=exc)

        sider_msg = self.t("res_sider_yes") if gen.sider_included else self.t("res_sider_no")
        summary = self.t(
            "res_summary",
            bat=BAT_FILENAME,
            bat_path=gen.bat_path,
            mask=gen.affinity_mask_hex,
            sider=sider_msg,
            shortcut=shortcut_line,
        )
        self._show_result_banner(summary, banner_kind)
        messagebox.showinfo(APP_TITLE, summary.replace("✓ ", ""))
