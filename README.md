# Fix2021

Desktop utility for Windows (UI in Spanish) that generates a `jugar.bat` launcher with the right CPU affinity mask to prevent **eFootball PES 2021** from crashing at startup on hybrid Intel and AMD processors.

## Features
- Detects CPU core topology via the Windows API (`GetLogicalProcessorInformationEx` with `RelationProcessorCore` and `EfficiencyClass`) and reads the processor model from the Windows Registry.
- Automatically selects high-performance logical threads on hybrid CPUs (or all logical threads in processor group 0 on non-hybrid CPUs), with optional manual thread selection.
- Generates a 64-bit hexadecimal affinity mask formatted for `start "" /Affinity 0x...`.
- Optional launch of `SiderAddons\sider.exe` before starting the game when detected.
- Optional desktop shortcut pointing to `jugar.bat` that inherits the selected game executable's icon.
- Zero external runtime dependencies (Python standard library only: `tkinter`, `ctypes`, and `winreg`).
- Never modifies `PES2021.exe` or any original game files.

## Quick Start
1. Download `Fix2021.exe` from **Releases** (or run `python main.py` from source).
2. Select your game executable (for example, `PES2021.exe`).
3. Toggle the optional settings you need (Sider launch, desktop shortcut, or manual thread adjustment).
4. Click **Generar jugar.bat**.
5. If your installation uses Steam, open Steam first and then launch `jugar.bat` or the desktop shortcut.

## Project Structure
- `main.py` — Application entry point.
- `fix2021/` — Core application package.
- `generate_icon.py` — Script that generates `assets/fix2021.ico`.
- `assets/` — Icon assets (`fix2021.ico`).
- `tests/` — Test suite.

## Build from Source
```bat
pyinstaller --onefile --windowed --icon assets/fix2021.ico --name Fix2021 main.py
```

## Compatibility & Notes
- Tested on Intel Core i5-12450H (Windows).
- Automatic filtering on other Intel and AMD CPUs depends on the `EfficiencyClass` values reported by Windows; you can always adjust threads manually before generating `jugar.bat`.
- Standalone executables built with PyInstaller may trigger antivirus false positives. You can inspect the full Python source code here or build `Fix2021.exe` yourself.

## License
Distributed under the [MIT License](LICENSE).

