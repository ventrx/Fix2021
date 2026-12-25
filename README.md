# Fix2021 v1.0.0 - made with AI (Antigravity)

Windows desktop application built in Python **using only the standard library** (`tkinter`/`ttk`, `ctypes`, `winreg`, `struct`, `zlib`, `subprocess`), with zero external runtime dependencies.

Prevents unexpected crashes in **eFootball PES 2021** on hybrid **Intel** (P-Cores / E-Cores) and **AMD** (Zen / Zen c) processors by generating a `jugar.bat` launcher with a 64-bit affinity mask (`start "" /Affinity 0x...`).

## Features

- **Native CPU detection**: queries `GetLogicalProcessorInformationEx` with `RelationProcessorCore` and reads `HKLM\HARDWARE\DESCRIPTION\System\CentralProcessor\0\ProcessorNameString` from the Windows Registry.
- **Hybrid and non-hybrid architectures**:
  - When multiple `EfficiencyClass` levels are detected, it automatically selects only the logical threads from the highest `EfficiencyClass` (group 0).
  - When all cores share the same `EfficiencyClass`, it selects all logical threads in group 0 and reports on screen that the CPU is non-hybrid (while keeping `jugar.bat` generation and manual selection available).
- **64-bit mask**: strictly limited to group 0 and formatted as a 16-digit hexadecimal value with the `0x` prefix (for example, `0x00000000000000FF`).
- **PES 2021-inspired dark UI**: `#0A0E1A`, `#12192B`, `#1F2C47`, `#00A8FF`, `#E6007E`, `#FFFFFF`, and `#A8B3C7` color palette, top navigation (`Inicio`, `Ayuda`, `Acerca de`), and a multi-resolution icon generated at `assets/fix2021.ico`.
- **Practical options**:
  - Optional detection and launch of `SiderAddons\sider.exe` before starting the game.
  - Optional desktop shortcut creation via PowerShell and `WScript.Shell`, inheriting the `.exe` icon (`EXE_PATH,0`).
  - Interactive manual logical thread adjustment with presets (`Solo alto rendimiento`, `Todos (Grupo 0)`, `Sin SMT`, `Invertir`).
- **Multilingual (7 languages)**: built-in language selector in the header (`Español`, `English`, `Русский`, `简体中文`, `日本語`, `Türkçe`, `Français`) with live switching and persistence in `%APPDATA%\Fix2021\config.json`.
- **Safe**: never modifies original game files.

## Project Structure

```text
Fix2021/
├── main.py                # GUI application entry point
├── generate_icon.py       # Multi-resolution icon generator (16, 32, 48, 256)
├── assets/
│   └── fix2021.ico        # Automatically generated icon
├── fix2021/
│   ├── __init__.py        # Metadata (name and version)
│   ├── cpu_info.py        # CPU detection via Win32 API and Registry
│   ├── generator.py       # Generator for jugar.bat, Sider, and desktop shortcut (.lnk)
│   ├── i18n.py            # Translations (es, en, ru, zh, ja, tr, fr) and persistence
│   ├── theme.py           # Dark palette and ttk styles
│   └── ui.py              # Main window (Inicio, Ayuda, Acerca de)
└── tests/
    └── test_fix2021.py    # Unit tests and simulated integration tests
```

## Running and Testing

```powershell
# Regenerate the icon (16x16, 32x32, 48x48, and 256x256)
python generate_icon.py

# Run the application
python main.py

# Run automated tests (simulates .bat and .lnk in a temporary folder)
python -m unittest discover -s tests -v
```

## Build a Single Executable with PyInstaller
```powershell
pip install pyinstaller
pyinstaller --onefile --windowed --icon assets/fix2021.ico --name Fix2021 main.py
```

