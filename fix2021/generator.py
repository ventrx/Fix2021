"""Generación de jugar.bat, detección de Sider y creación de acceso directo (.lnk)."""

from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Dict, Optional

from fix2021 import APP_NAME, APP_VERSION
from fix2021.cpu_info import GROUP0_MASK_LIMIT, format_affinity_mask

BAT_FILENAME = "jugar.bat"
DEFAULT_SHORTCUT_NAME = "eFootball PES 2021 (Fix2021)"
SIDER_RELATIVE_PATH = Path("SiderAddons") / "sider.exe"


@dataclass
class GenerationResult:
    """Resultado de generar jugar.bat (y opcionalmente el acceso directo)."""

    bat_path: Path
    exe_path: Path
    affinity_mask_hex: str
    sider_detected: bool
    sider_included: bool
    content: str
    shortcut_path: Optional[Path] = None
    shortcut_error: Optional[str] = None


def get_resource_path(relative_path: str) -> Path:
    """Resuelve rutas de recursos tanto en desarrollo como empaquetado con PyInstaller."""
    if hasattr(sys, "_MEIPASS"):
        base_dir = Path(getattr(sys, "_MEIPASS"))
    else:
        base_dir = Path(__file__).resolve().parent.parent
    return base_dir / relative_path


def detect_sider(exe_path: Path | str) -> Optional[Path]:
    """Devuelve la ruta a SiderAddons\\sider.exe si existe en la carpeta del juego."""
    if not exe_path:
        return None
    game_dir = Path(exe_path).parent
    candidate = game_dir / SIDER_RELATIVE_PATH
    if candidate.is_file():
        return candidate
    return None


def build_bat_content(exe_name: str, affinity_mask: int, include_sider: bool = False) -> str:
    """Construye el contenido exacto de jugar.bat con saltos de línea Windows (CRLF)."""
    clean_name = Path(exe_name).name.strip()
    if not clean_name:
        raise ValueError("Debes indicar un nombre de ejecutable válido.")

    clamped = int(affinity_mask) & GROUP0_MASK_LIMIT
    if clamped == 0:
        raise ValueError("La máscara de afinidad no puede ser 0. Selecciona al menos un hilo.")

    mask_hex = format_affinity_mask(clamped)
    lines = ["@echo off"]
    if include_sider:
        lines.append('start "" /D "%~dp0SiderAddons" "sider.exe"')
        lines.append("timeout /t 2 /nobreak >nul")
    lines.append(f'start "" /Affinity {mask_hex} "{clean_name}"')
    return "\r\n".join(lines) + "\r\n"


def generate_bat(
    exe_path: Path | str,
    affinity_mask: int,
    use_sider_if_present: bool = True,
) -> GenerationResult:
    """Genera jugar.bat en la misma carpeta del ejecutable seleccionado."""
    target_exe = Path(exe_path).resolve()
    if not target_exe.is_file():
        raise FileNotFoundError(f"No se encontró el ejecutable seleccionado:\n{target_exe}")

    sider_path = detect_sider(target_exe)
    sider_detected = sider_path is not None
    sider_included = bool(use_sider_if_present and sider_detected)

    content = build_bat_content(
        exe_name=target_exe.name,
        affinity_mask=affinity_mask,
        include_sider=sider_included,
    )

    bat_path = target_exe.parent / BAT_FILENAME
    bat_path.write_bytes(content.encode("utf-8"))

    return GenerationResult(
        bat_path=bat_path,
        exe_path=target_exe,
        affinity_mask_hex=format_affinity_mask(affinity_mask),
        sider_detected=sider_detected,
        sider_included=sider_included,
        content=content,
    )


def _hidden_subprocess_kwargs() -> Dict[str, object]:
    """Oculta la consola transitoria de PowerShell al invocarlo desde la GUI."""
    kwargs: Dict[str, object] = {}
    if sys.platform == "win32":
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        kwargs["startupinfo"] = startupinfo
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    return kwargs


def create_desktop_shortcut(
    bat_path: Path | str,
    exe_path: Path | str,
    shortcut_name: str = DEFAULT_SHORTCUT_NAME,
    shortcut_dir: Optional[Path | str] = None,
    description: Optional[str] = None,
) -> Path:
    """Crea un acceso directo .lnk mediante PowerShell y WScript.Shell (sin librerías externas).

    - TargetPath: ruta a jugar.bat
    - WorkingDirectory: carpeta del juego (padre de exe_path)
    - IconLocation: "<RUTA_DEL_EXE>,0" para heredar directamente el icono del juego
    """
    if sys.platform != "win32":
        raise OSError("La creación de accesos directos .lnk solo está disponible en Windows.")

    bat = Path(bat_path).resolve()
    exe = Path(exe_path).resolve()
    work_dir = exe.parent
    icon_location = f"{exe},0"

    safe_name = shortcut_name.strip() or DEFAULT_SHORTCUT_NAME
    if not safe_name.lower().endswith(".lnk"):
        safe_name = f"{safe_name}.lnk"

    env = os.environ.copy()
    env["FIX2021_LNK_NAME"] = safe_name
    env["FIX2021_LNK_DIR"] = str(Path(shortcut_dir).resolve()) if shortcut_dir is not None else ""
    env["FIX2021_TARGET"] = str(bat)
    env["FIX2021_WORKDIR"] = str(work_dir)
    env["FIX2021_ICON"] = icon_location
    env["FIX2021_DESC"] = description or f"Lanzar {exe.name} con afinidad de CPU ({APP_NAME} v{APP_VERSION})"

    ps_script = (
        "$ErrorActionPreference = 'Stop'; "
        "$dir = $env:FIX2021_LNK_DIR; "
        "if ([string]::IsNullOrWhiteSpace($dir)) { $dir = [Environment]::GetFolderPath('Desktop') }; "
        "if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }; "
        "$lnkPath = Join-Path $dir $env:FIX2021_LNK_NAME; "
        "$wsh = New-Object -ComObject WScript.Shell; "
        "$sc = $wsh.CreateShortcut($lnkPath); "
        "$sc.TargetPath = $env:FIX2021_TARGET; "
        "$sc.WorkingDirectory = $env:FIX2021_WORKDIR; "
        "$sc.IconLocation = $env:FIX2021_ICON; "
        "$sc.Description = $env:FIX2021_DESC; "
        "$sc.Save(); "
        "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; "
        "Write-Output $lnkPath"
    )

    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", ps_script],
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=20,
        **_hidden_subprocess_kwargs(),
    )
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "").strip()
        raise RuntimeError(f"PowerShell no pudo crear el acceso directo: {detail}")

    created_path = result.stdout.strip().splitlines()[-1]
    return Path(created_path)


def read_shortcut_properties(lnk_path: Path | str) -> Dict[str, str]:
    """Lee TargetPath, WorkingDirectory e IconLocation de un archivo .lnk via PowerShell."""
    if sys.platform != "win32":
        raise OSError("La lectura de accesos directos .lnk solo está disponible en Windows.")

    env = os.environ.copy()
    env["FIX2021_LNK_READ"] = str(Path(lnk_path).resolve())

    ps_script = (
        "$ErrorActionPreference = 'Stop'; "
        "$wsh = New-Object -ComObject WScript.Shell; "
        "$sc = $wsh.CreateShortcut($env:FIX2021_LNK_READ); "
        "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; "
        "@{ TargetPath = $sc.TargetPath; WorkingDirectory = $sc.WorkingDirectory; "
        "IconLocation = $sc.IconLocation; Description = $sc.Description } | ConvertTo-Json -Compress"
    )

    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", ps_script],
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=20,
        **_hidden_subprocess_kwargs(),
    )
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "").strip()
        raise RuntimeError(f"PowerShell no pudo leer el acceso directo: {detail}")

    return json.loads(result.stdout.strip())
