# Fix2021 v1.0.0

Aplicación de escritorio para Windows desarrollada en Python **usando únicamente la librería estándar** (`tkinter`/`ttk`, `ctypes`, `winreg`, `struct`, `zlib`, `subprocess`), sin dependencias externas de ejecución.

Evita cierres inesperados en **eFootball PES 2021** en procesadores híbridos **Intel** (P-Cores / E-Cores) y **AMD** (Zen / Zen c) generando un lanzador `jugar.bat` con una máscara de afinidad de 64 bits (`start "" /Affinity 0x...`).

## Características

- **Detección nativa de CPU**: consulta `GetLogicalProcessorInformationEx` con `RelationProcessorCore` y lee `HKLM\HARDWARE\DESCRIPTION\System\CentralProcessor\0\ProcessorNameString` desde el registro de Windows.
- **Arquitecturas híbridas y no híbridas**:
  - Si detecta varios niveles de `EfficiencyClass`, selecciona automáticamente solo los hilos lógicos del `EfficiencyClass` más alto (grupo 0).
  - Si todos los núcleos comparten el mismo `EfficiencyClass`, selecciona todos los hilos lógicos del grupo 0 e informa en pantalla de que la CPU no es híbrida (manteniendo la generación de `jugar.bat` y la selección manual).
- **Máscara de 64 bits**: limitada estrictamente al grupo 0 y formateada como hexadecimal de 16 dígitos con prefijo `0x` (por ejemplo, `0x00000000000000FF`).
- **Interfaz oscura inspirada en PES 2021**: paleta `#0A0E1A`, `#12192B`, `#1F2C47`, `#00A8FF`, `#E6007E`, `#FFFFFF` y `#A8B3C7`, navegación superior (`Inicio`, `Ayuda`, `Acerca de`) e icono multirresolución generado en `assets/fix2021.ico`.
- **Opciones prácticas**:
  - Detección y lanzamiento opcional de `SiderAddons\sider.exe` antes del juego.
  - Creación opcional de acceso directo en el escritorio mediante PowerShell y `WScript.Shell`, heredando el icono del `.exe` (`RUTA_DEL_EXE,0`).
  - Ajuste manual interactivo de hilos lógicos con preajustes (`Solo alto rendimiento`, `Todos (Grupo 0)`, `Sin SMT`, `Invertir`).
- **Multilenguaje (7 idiomas)**: selector de idioma integrado en la cabecera (`Español`, `English`, `Русский`, `简体中文`, `日本語`, `Türkçe`, `Français`) con cambio en vivo y persistencia en `%APPDATA%\Fix2021\config.json`.
- **Seguro**: nunca modifica archivos originales del juego.

## Estructura del proyecto

```text
Fix2021/
├── main.py                # Punto de entrada de la aplicación GUI
├── generate_icon.py       # Generador del icono multirresolución (16, 32, 48, 256)
├── assets/
│   └── fix2021.ico        # Icono generado automáticamente
├── fix2021/
│   ├── __init__.py        # Metadatos (nombre y versión)
│   ├── cpu_info.py        # Detección de CPU vía Win32 API y Registro
│   ├── generator.py       # Generador de jugar.bat, Sider y acceso directo (.lnk)
│   ├── i18n.py            # Traducciones (es, en, ru, zh, ja, tr, fr) y persistencia
│   ├── theme.py           # Paleta oscura y estilos ttk
│   └── ui.py              # Ventana principal (Inicio, Ayuda, Acerca de)
└── tests/
    └── test_fix2021.py    # Pruebas unitarias e integración simulada
```

## Ejecución y pruebas

```powershell
# Regenerar el icono (16x16, 32x32, 48x48 y 256x256)
python generate_icon.py

# Ejecutar la aplicación
python main.py

# Ejecutar las pruebas automatizadas (simula .bat y .lnk en carpeta temporal)
python -m unittest discover -s tests -v
```

## Compilar en un único ejecutable con PyInstaller

```powershell
pyinstaller --onefile --windowed --icon assets/fix2021.ico --name Fix2021 main.py
```

El ejecutable resultante se guardará en `dist\Fix2021.exe`.
