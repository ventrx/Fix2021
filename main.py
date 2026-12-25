"""Punto de entrada de Fix2021 v1.0.0."""

from __future__ import annotations

import ctypes
import sys
import tkinter as tk

from fix2021.ui import Fix2021App


def _configure_dpi_awareness() -> None:
    """Activa escalado DPI nítido en pantallas Windows HiDPI."""
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def main() -> None:
    _configure_dpi_awareness()
    root = tk.Tk()
    Fix2021App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
