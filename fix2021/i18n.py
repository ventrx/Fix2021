"""Internacionalización (i18n) de Fix2021 sin dependencias externas.

Idiomas soportados:
- es: Español
- en: English (Inglés)
- ru: Русский (Ruso)
- zh: 简体中文 (Chino simplificado)
- ja: 日本語 (Japonés)
- tr: Türkçe (Turco)
- fr: Français (Francés)
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple

DEFAULT_LANGUAGE = "es"

SUPPORTED_LANGUAGES: List[Tuple[str, str]] = [
    ("es", "Español"),
    ("en", "English"),
    ("ru", "Русский"),
    ("zh", "简体中文"),
    ("ja", "日本語"),
    ("tr", "Türkçe"),
    ("fr", "Français"),
]

LANGUAGE_NAME_TO_CODE: Dict[str, str] = {name: code for code, name in SUPPORTED_LANGUAGES}
LANGUAGE_CODE_TO_NAME: Dict[str, str] = dict(SUPPORTED_LANGUAGES)

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "es": {
        "subtitle": "Selector de afinidad de CPU para eFootball PES 2021",
        "header_badge": "INTEL & AMD HYBRID FIX",
        "lang_label": "IDIOMA",
        "nav_inicio": "INICIO",
        "nav_ayuda": "AYUDA",
        "nav_acerca": "ACERCA DE",
        "cpu_section": "RESUMEN DEL PROCESADOR",
        "cpu_badge_hybrid": "ARQUITECTURA HÍBRIDA",
        "cpu_badge_non_hybrid": "CPU NO HÍBRIDA",
        "cpu_badge_error": "ERROR DE DETECCIÓN",
        "btn_rescan": "Reescanear",
        "metric_total": "NÚCLEOS / HILOS TOTALES",
        "metric_total_sub": "{cores} núcleos · {threads} hilos{group_note}",
        "group_note_single": " (grupo 0)",
        "group_note_multi": " ({group0} en grupo 0)",
        "metric_hp": "ALTO RENDIMIENTO",
        "metric_hp_sub_hybrid": "EfficiencyClass {cls} (máximo)",
        "metric_hp_sub_all": "Todos clase {cls}",
        "metric_hp_na": "No disponible",
        "metric_mask": "MÁSCARA DE AFINIDAD (GRUPO 0)",
        "btn_copy": "Copiar",
        "btn_copied": "¡Copiada!",
        "mask_none": "Ningún hilo seleccionado",
        "mask_auto_hybrid": "{count} hilos · Recomendado (automático)",
        "mask_auto_non_hybrid": "{count} hilos · Todos (grupo 0)",
        "mask_manual": "{count} hilos · Selección manual",
        "notice_error": "No se pudo completar la lectura de núcleos: {error}",
        "notice_hybrid": (
            "CPU híbrida detectada (niveles EfficiencyClass: {classes}). "
            "Se han seleccionado automáticamente solo los {threads} hilos lógicos "
            "de alto rendimiento (clase {highest}).{extra}"
        ),
        "notice_multi_group_extra": " Se limitó la máscara al grupo 0 (máximo 64 bits).",
        "notice_non_hybrid": (
            "Tu CPU no es híbrida: todos los núcleos comparten el mismo EfficiencyClass. "
            "Se han seleccionado todos los hilos lógicos disponibles del grupo 0; puedes generar "
            "jugar.bat igualmente o elegir los hilos de forma manual."
        ),
        "thread_map_title": "Mapa de hilos lógicos (Grupo 0)",
        "thread_map_legend": "■ Activo   ■ Inactivo   ● Alto rendimiento",
        "exe_section": "EJECUTABLE DEL JUEGO Y OPCIONES",
        "btn_browse": "Examinar .exe...",
        "dialog_select_exe_title": "Seleccionar ejecutable del juego (.exe)",
        "dialog_ft_exe": "Ejecutables de Windows",
        "dialog_ft_all": "Todos los archivos",
        "dest_folder_label": "Carpeta destino:",
        "dest_folder_none": "Ninguna carpeta seleccionada",
        "sider_none": "Sider: sin seleccionar",
        "sider_found": "SiderAddons\\sider.exe: DETECTADO",
        "sider_missing": "SiderAddons\\sider.exe: no encontrado",
        "opt_sider": "Detectar y lanzar automáticamente SiderAddons\\sider.exe si existe en la carpeta del juego",
        "opt_shortcut": "Crear acceso directo en el escritorio de Windows apuntando a jugar.bat (hereda el icono del .exe)",
        "opt_manual": "Ajustar manualmente qué hilos lógicos incluir antes de generar el archivo",
        "manual_title": "Selección manual de hilos (Grupo 0, máximo 64 bits)",
        "manual_empty": "No hay hilos disponibles para seleccionar manualmente.",
        "preset_hp": "Solo alto rendimiento",
        "preset_all": "Todos (Grupo 0)",
        "preset_no_smt": "Sin SMT",
        "preset_invert": "Invertir",
        "preview_section": "VISTA PREVIA DE {bat} Y GENERACIÓN",
        "preview_safe_note": "No modifica archivos originales del juego",
        "preview_zero_mask": "⚠ Selecciona al menos un hilo lógico para generar jugar.bat.",
        "btn_generate": "Generar jugar.bat",
        "warn_no_exe_banner": "Primero selecciona el archivo ejecutable del juego (.exe).",
        "warn_no_exe_dialog": "Por favor, selecciona primero el ejecutable del juego (por ejemplo, PES2021.exe).",
        "err_zero_mask_banner": "La máscara de afinidad es 0. Selecciona al menos un hilo.",
        "err_zero_mask_dialog": "Debes incluir al menos un hilo lógico antes de generar jugar.bat.",
        "err_gen_banner": "Error al generar jugar.bat: {error}",
        "err_gen_dialog": "No se pudo generar {bat}:\n{error}",
        "res_sider_yes": "Sí (SiderAddons\\sider.exe)",
        "res_sider_no": "No",
        "res_shortcut_ok": "\nAcceso directo creado: {path}",
        "res_shortcut_err": "\nAviso: no se pudo crear el acceso directo ({error}).",
        "res_summary": "✓ {bat} generado en: {bat_path}\nMáscara: {mask}  ·  Lanzar Sider: {sider}{shortcut}",
        "shortcut_desc": "Lanzar {exe} con afinidad de CPU ({app} v{version})",
        # Ayuda
        "help_title": "GUÍA RÁPIDA DE USO",
        "help_intro": "Sigue estos pasos para lanzar eFootball PES 2021 sin cierres en procesadores híbridos Intel o AMD.",
        "help_s1_title": "Elegir el ejecutable PES2021.exe",
        "help_s1_desc": (
            "En la pestaña Inicio, pulsa «Examinar .exe...» y selecciona PES2021.exe dentro de la carpeta "
            "de instalación del juego (habitualmente ...\\steamapps\\common\\eFootball PES 2021\\PES2021.exe). "
            "Fix2021 comprobará automáticamente si existe SiderAddons\\sider.exe en esa misma carpeta."
        ),
        "help_s2_title": "Revisar la afinidad y opciones",
        "help_s2_desc": (
            "Si tu CPU es híbrida (Intel P-Cores/E-Cores o AMD Zen/Zen c), Fix2021 selecciona automáticamente "
            "solo los hilos del EfficiencyClass más alto. Si tu CPU no es híbrida, selecciona todos los hilos "
            "del grupo 0 y te permite igualmente generar el .bat o ajustar hilos manualmente."
        ),
        "help_s3_title": "Generar jugar.bat (y acceso directo opcional)",
        "help_s3_desc": (
            "Pulsa el botón magenta «Generar jugar.bat». Se creará únicamente un archivo de arranque en la "
            "carpeta del juego (sin alterar PES2021.exe). Si dejaste marcada la opción del acceso directo, "
            "se creará en tu escritorio heredando directamente el icono del ejecutable del juego."
        ),
        "help_s4_title": "Abrir Steam antes y lanzar desde jugar.bat",
        "help_s4_desc": (
            "Si usas la versión de Steam, abre e inicia sesión en Steam primero. Después ejecuta jugar.bat "
            "(o el acceso directo creado en el escritorio). Si usas Sider y estaba presente, se iniciará "
            "antes del juego automáticamente."
        ),
        "help_tips_title": "¿QUÉ HACER SI SIGUE FALLANDO?",
        "help_tips_body": (
            "• Prueba a desactivar SMT / Hyper-Threading desde «Ajustar manualmente» usando el botón «Sin SMT».\n"
            "• Comprueba que no falten archivos de Sider o módulos incompatibles en SiderAddons.\n"
            "• Si Windows impide crear jugar.bat en Archivos de programa, revisa permisos o ejecuta como administrador.\n"
            "• Asegúrate de que tu antivirus no bloquee sider.exe ni el acceso directo creado.\n"
            "• Para revertir el cambio, simplemente borra jugar.bat y el acceso directo; el juego original sigue intacto."
        ),
        # Acerca de
        "about_meta": "Versión {version}  •  Librería estándar de Python (sin dependencias externas)",
        "about_how_title": "¿CÓMO FUNCIONA FIX2021?",
        "about_how_body": (
            "Los procesadores híbridos modernos —como Intel Core de 12.ª generación en adelante (P-Cores y "
            "E-Cores) o AMD con núcleos Zen y Zen c— combinan núcleos con distinto nivel de rendimiento "
            "(EfficiencyClass). Algunos motores antiguos como el de eFootball PES 2021 pueden experimentar "
            "cierres inesperados al programar hilos en núcleos de menor rendimiento.\n\n"
            "Fix2021 consulta directamente la API nativa de Windows GetLogicalProcessorInformationEx "
            "(RelationProcessorCore) y el registro del sistema para identificar los núcleos de mayor "
            "EfficiencyClass y generar un archivo jugar.bat que inicia el juego mediante una máscara "
            "de afinidad de 64 bits (grupo 0) con start /Affinity."
        ),
        "about_safe_title": "✓  NO MODIFICA ARCHIVOS ORIGINALES DEL JUEGO",
        "about_safe_body": (
            "Esta herramienta nunca edita, parchea ni reemplaza PES2021.exe ni ningún archivo interno del juego. "
            "Únicamente genera un script jugar.bat externo y, si lo deseas, un acceso directo en el escritorio."
        ),
        "about_build_title": "COMPILACIÓN EN EJECUTABLE ÚNICO (PYINSTALLER)",
        "about_disclaimer": (
            "Aviso: Fix2021 es una utilidad independiente sin afiliación oficial ni uso de marcas gráficas "
            "protegidas de terceros. Su diseño visual está inspirado únicamente en la paleta cromática oscura."
        ),
    },
    "en": {
        "subtitle": "CPU Affinity Selector for eFootball PES 2021",
        "header_badge": "INTEL & AMD HYBRID FIX",
        "lang_label": "LANGUAGE",
        "nav_inicio": "HOME",
        "nav_ayuda": "HELP",
        "nav_acerca": "ABOUT",
        "cpu_section": "PROCESSOR SUMMARY",
        "cpu_badge_hybrid": "HYBRID ARCHITECTURE",
        "cpu_badge_non_hybrid": "NON-HYBRID CPU",
        "cpu_badge_error": "DETECTION ERROR",
        "btn_rescan": "Rescan",
        "metric_total": "TOTAL CORES / THREADS",
        "metric_total_sub": "{cores} cores · {threads} threads{group_note}",
        "group_note_single": " (group 0)",
        "group_note_multi": " ({group0} in group 0)",
        "metric_hp": "HIGH PERFORMANCE",
        "metric_hp_sub_hybrid": "EfficiencyClass {cls} (highest)",
        "metric_hp_sub_all": "All class {cls}",
        "metric_hp_na": "Unavailable",
        "metric_mask": "AFFINITY MASK (GROUP 0)",
        "btn_copy": "Copy",
        "btn_copied": "Copied!",
        "mask_none": "No threads selected",
        "mask_auto_hybrid": "{count} threads · Recommended (auto)",
        "mask_auto_non_hybrid": "{count} threads · All (group 0)",
        "mask_manual": "{count} threads · Manual selection",
        "notice_error": "Could not read CPU core topology: {error}",
        "notice_hybrid": (
            "Hybrid CPU detected (EfficiencyClass levels: {classes}). "
            "Automatically selected only the {threads} high-performance logical threads "
            "(class {highest}).{extra}"
        ),
        "notice_multi_group_extra": " Mask limited to group 0 (max 64 bits).",
        "notice_non_hybrid": (
            "Your CPU is not hybrid: all cores share the same EfficiencyClass. "
            "All available logical threads in group 0 have been selected; you can still "
            "generate jugar.bat or select threads manually."
        ),
        "thread_map_title": "Logical thread map (Group 0)",
        "thread_map_legend": "■ Active   ■ Inactive   ● High performance",
        "exe_section": "GAME EXECUTABLE & OPTIONS",
        "btn_browse": "Browse .exe...",
        "dialog_select_exe_title": "Select game executable (.exe)",
        "dialog_ft_exe": "Windows Executables",
        "dialog_ft_all": "All files",
        "dest_folder_label": "Target folder:",
        "dest_folder_none": "No folder selected",
        "sider_none": "Sider: not selected",
        "sider_found": "SiderAddons\\sider.exe: DETECTED",
        "sider_missing": "SiderAddons\\sider.exe: not found",
        "opt_sider": "Automatically detect and launch SiderAddons\\sider.exe if present in the game folder",
        "opt_shortcut": "Create a Windows desktop shortcut pointing to jugar.bat (inherits the .exe icon)",
        "opt_manual": "Manually adjust which logical threads to include before generating the file",
        "manual_title": "Manual thread selection (Group 0, max 64 bits)",
        "manual_empty": "No threads available for manual selection.",
        "preset_hp": "High perf only",
        "preset_all": "All (Group 0)",
        "preset_no_smt": "No SMT",
        "preset_invert": "Invert",
        "preview_section": "{bat} PREVIEW & GENERATION",
        "preview_safe_note": "Does not modify original game files",
        "preview_zero_mask": "⚠ Select at least one logical thread to generate jugar.bat.",
        "btn_generate": "Generate jugar.bat",
        "warn_no_exe_banner": "Please select the game executable (.exe) first.",
        "warn_no_exe_dialog": "Please select the game executable first (for example, PES2021.exe).",
        "err_zero_mask_banner": "Affinity mask is 0. Select at least one thread.",
        "err_zero_mask_dialog": "You must include at least one logical thread before generating jugar.bat.",
        "err_gen_banner": "Error generating jugar.bat: {error}",
        "err_gen_dialog": "Could not generate {bat}:\n{error}",
        "res_sider_yes": "Yes (SiderAddons\\sider.exe)",
        "res_sider_no": "No",
        "res_shortcut_ok": "\nShortcut created: {path}",
        "res_shortcut_err": "\nWarning: could not create shortcut ({error}).",
        "res_summary": "✓ {bat} generated at: {bat_path}\nMask: {mask}  ·  Launch Sider: {sider}{shortcut}",
        "shortcut_desc": "Launch {exe} with CPU affinity ({app} v{version})",
        # Help
        "help_title": "QUICK START GUIDE",
        "help_intro": "Follow these steps to launch eFootball PES 2021 without crashes on hybrid Intel or AMD CPUs.",
        "help_s1_title": "Select PES2021.exe",
        "help_s1_desc": (
            "On the Home tab, click «Browse .exe...» and pick PES2021.exe inside the game's installation "
            "folder (usually ...\\steamapps\\common\\eFootball PES 2021\\PES2021.exe). "
            "Fix2021 will automatically check whether SiderAddons\\sider.exe exists in that folder."
        ),
        "help_s2_title": "Review affinity and options",
        "help_s2_desc": (
            "If your CPU is hybrid (Intel P-Cores/E-Cores or AMD Zen/Zen c), Fix2021 automatically selects "
            "only the highest EfficiencyClass threads. If your CPU is non-hybrid, it selects all group 0 "
            "threads and still lets you generate the .bat or pick threads manually."
        ),
        "help_s3_title": "Generate jugar.bat (and optional shortcut)",
        "help_s3_desc": (
            "Click the magenta «Generate jugar.bat» button. Only a launcher script is created inside the "
            "game folder (PES2021.exe is untouched). If the shortcut option is checked, a desktop shortcut "
            "is created inheriting the game executable's icon directly."
        ),
        "help_s4_title": "Open Steam first and launch via jugar.bat",
        "help_s4_desc": (
            "If you own the Steam version, open and sign in to Steam first. Then run jugar.bat "
            "(or the desktop shortcut). If Sider was detected and enabled, it starts automatically before the game."
        ),
        "help_tips_title": "STILL CRASHING?",
        "help_tips_body": (
            "• Try disabling SMT / Hyper-Threading under «Manually adjust» using the «No SMT» preset.\n"
            "• Verify no Sider files or incompatible modules are missing inside SiderAddons.\n"
            "• If Windows blocks writing jugar.bat in Program Files, check permissions or run as administrator.\n"
            "• Make sure your antivirus is not blocking sider.exe or the created shortcut.\n"
            "• To revert, simply delete jugar.bat and the shortcut; original game files remain untouched."
        ),
        # About
        "about_meta": "Version {version}  •  Python standard library (no external dependencies)",
        "about_how_title": "HOW DOES FIX2021 WORK?",
        "about_how_body": (
            "Modern hybrid processors —such as 12th Gen+ Intel Core (P-Cores and E-Cores) or AMD Zen/Zen c— "
            "mix cores with different performance levels (EfficiencyClass). Older engines like eFootball PES 2021 "
            "may crash unexpectedly when threads are scheduled on lower-efficiency cores.\n\n"
            "Fix2021 queries the native Windows API GetLogicalProcessorInformationEx (RelationProcessorCore) "
            "and the Windows registry to detect the highest EfficiencyClass cores and generate a jugar.bat "
            "launcher using a 64-bit group 0 affinity mask with start /Affinity."
        ),
        "about_safe_title": "✓  DOES NOT MODIFY ORIGINAL GAME FILES",
        "about_safe_body": (
            "This tool never edits, patches, or replaces PES2021.exe or any internal game file. "
            "It only creates an external jugar.bat script and, optionally, a desktop shortcut."
        ),
        "about_build_title": "SINGLE-EXECUTABLE BUILD (PYINSTALLER)",
        "about_disclaimer": (
            "Notice: Fix2021 is an independent utility with no official affiliation or use of protected "
            "third-party trademarks. Its visual design is inspired solely by the dark color palette."
        ),
    },
    "ru": {
        "subtitle": "Настройка привязки ядер ЦП для eFootball PES 2021",
        "header_badge": "INTEL & AMD HYBRID FIX",
        "lang_label": "ЯЗЫК",
        "nav_inicio": "ГЛАВНАЯ",
        "nav_ayuda": "СПРАВКА",
        "nav_acerca": "О ПРОГРАММЕ",
        "cpu_section": "СВОДКА ПРОЦЕССОРА",
        "cpu_badge_hybrid": "ГИБРИДНАЯ АРХИТЕКТУРА",
        "cpu_badge_non_hybrid": "НЕГИБРИДНЫЙ ЦП",
        "cpu_badge_error": "ОШИБКА ОПРЕДЕЛЕНИЯ",
        "btn_rescan": "Обновить",
        "metric_total": "ВСЕГО ЯДЕР / ПОТОКОВ",
        "metric_total_sub": "{cores} ядер · {threads} потоков{group_note}",
        "group_note_single": " (группа 0)",
        "group_note_multi": " ({group0} в группе 0)",
        "metric_hp": "ВЫСОКАЯ ПРОИЗВОДИТЕЛЬНОСТЬ",
        "metric_hp_sub_hybrid": "EfficiencyClass {cls} (максимум)",
        "metric_hp_sub_all": "Все класс {cls}",
        "metric_hp_na": "Недоступно",
        "metric_mask": "МАСКА ПРИВЯЗКИ (ГРУППА 0)",
        "btn_copy": "Копировать",
        "btn_copied": "Скопировано!",
        "mask_none": "Потоки не выбраны",
        "mask_auto_hybrid": "{count} пот. · Рекомендуется (авто)",
        "mask_auto_non_hybrid": "{count} пот. · Все (группа 0)",
        "mask_manual": "{count} пот. · Ручной выбор",
        "notice_error": "Не удалось получить топологию ядер: {error}",
        "notice_hybrid": (
            "Обнаружен гибридный ЦП (уровни EfficiencyClass: {classes}). "
            "Автоматически выбраны только {threads} высокопроизводительных потоков "
            "(класс {highest}).{extra}"
        ),
        "notice_multi_group_extra": " Маска ограничена группой 0 (максимум 64 бита).",
        "notice_non_hybrid": (
            "Ваш ЦП не является гибридным: все ядра имеют одинаковый EfficiencyClass. "
            "Выбраны все доступные логические потоки группы 0; вы по-прежнему можете создать "
            "jugar.bat или выбрать потоки вручную."
        ),
        "thread_map_title": "Карта логических потоков (Группа 0)",
        "thread_map_legend": "■ Активен   ■ Неактивен   ● Высокая произв.",
        "exe_section": "ИСПОЛНЯЕМЫЙ ФАЙЛ ИГРЫ И ОПЦИИ",
        "btn_browse": "Обзор .exe...",
        "dialog_select_exe_title": "Выберите исполняемый файл игры (.exe)",
        "dialog_ft_exe": "Исполняемые файлы Windows",
        "dialog_ft_all": "Все файлы",
        "dest_folder_label": "Папка назначения:",
        "dest_folder_none": "Папка не выбрана",
        "sider_none": "Sider: не выбрано",
        "sider_found": "SiderAddons\\sider.exe: НАЙДЕН",
        "sider_missing": "SiderAddons\\sider.exe: не найден",
        "opt_sider": "Автоматически находить и запускать SiderAddons\\sider.exe в папке игры",
        "opt_shortcut": "Создать ярлык на рабочем столе для jugar.bat (с иконкой .exe игры)",
        "opt_manual": "Вручную настроить логические потоки перед созданием файла",
        "manual_title": "Ручной выбор потоков (Группа 0, максимум 64 бита)",
        "manual_empty": "Нет доступных потоков для ручного выбора.",
        "preset_hp": "Только произв.",
        "preset_all": "Все (Группа 0)",
        "preset_no_smt": "Без SMT",
        "preset_invert": "Инвертировать",
        "preview_section": "ПРЕДПРОСМОТР {bat} И СОЗДАНИЕ",
        "preview_safe_note": "Не изменяет оригинальные файлы игры",
        "preview_zero_mask": "⚠ Выберите хотя бы один логический поток для создания jugar.bat.",
        "btn_generate": "Создать jugar.bat",
        "warn_no_exe_banner": "Сначала выберите исполняемый файл игры (.exe).",
        "warn_no_exe_dialog": "Пожалуйста, сначала выберите исполняемый файл игры (например, PES2021.exe).",
        "err_zero_mask_banner": "Маска привязки равна 0. Выберите хотя бы один поток.",
        "err_zero_mask_dialog": "Необходимо выбрать хотя бы один логический поток перед созданием jugar.bat.",
        "err_gen_banner": "Ошибка при создании jugar.bat: {error}",
        "err_gen_dialog": "Не удалось создать {bat}:\n{error}",
        "res_sider_yes": "Да (SiderAddons\\sider.exe)",
        "res_sider_no": "Нет",
        "res_shortcut_ok": "\nСоздан ярлык: {path}",
        "res_shortcut_err": "\nВнимание: не удалось создать ярлык ({error}).",
        "res_summary": "✓ {bat} создан: {bat_path}\nМаска: {mask}  ·  Запуск Sider: {sider}{shortcut}",
        "shortcut_desc": "Запуск {exe} с привязкой ЦП ({app} v{version})",
        # Help
        "help_title": "КРАТКОЕ РУКОВОДСТВО",
        "help_intro": "Выполните эти шаги, чтобы запускать eFootball PES 2021 без вылетов на гибридных ЦП Intel и AMD.",
        "help_s1_title": "Выберите PES2021.exe",
        "help_s1_desc": (
            "На вкладке «Главная» нажмите «Обзор .exe...» и выберите PES2021.exe в папке игры "
            "(обычно ...\\steamapps\\common\\eFootball PES 2021\\PES2021.exe). "
            "Fix2021 автоматически проверит наличие SiderAddons\\sider.exe."
        ),
        "help_s2_title": "Проверьте маску и параметры",
        "help_s2_desc": (
            "Если ЦП гибридный (Intel P-Cores/E-Cores или AMD Zen/Zen c), Fix2021 автоматически выбирает "
            "только потоки с наивысшим EfficiencyClass. Для негибридного ЦП выбираются все потоки группы 0."
        ),
        "help_s3_title": "Создайте jugar.bat (и ярлык при желании)",
        "help_s3_desc": (
            "Нажмите кнопку «Создать jugar.bat». В папке игры появится только скрипт запуска (PES2021.exe "
            "не изменяется). Если включено создание ярлыка, он унаследует иконку исполняемого файла игры."
        ),
        "help_s4_title": "Сначала откройте Steam, затем запустите jugar.bat",
        "help_s4_desc": (
            "Для версии Steam сначала откройте и войдите в Steam. Затем запустите jugar.bat "
            "(или ярлык на рабочем столе). При наличии Sider он запустится автоматически перед игрой."
        ),
        "help_tips_title": "ЕСЛИ ВЫЛЕТЫ ПРОДОЛЖАЮТСЯ",
        "help_tips_body": (
            "• Попробуйте отключить SMT / Hyper-Threading в ручной настройке (кнопка «Без SMT»).\n"
            "• Проверьте целостность файлов и модулей в SiderAddons.\n"
            "• Если Windows блокирует запись в Program Files, проверьте права или запустите от администратора.\n"
            "• Убедитесь, что антивирус не блокирует sider.exe или созданный ярлык.\n"
            "• Чтобы отменить изменения, просто удалите jugar.bat и ярлык; сама игра остаётся нетронутой."
        ),
        # About
        "about_meta": "Версия {version}  •  Стандартная библиотека Python (без внешних зависимостей)",
        "about_how_title": "КАК РАБОТАЕТ FIX2021?",
        "about_how_body": (
            "Современные гибридные процессоры — Intel Core 12-го поколения и новее (P-Cores и E-Cores) "
            "или AMD Zen / Zen c — объединяют ядра с разной производительностью (EfficiencyClass). "
            "Старые движки, такие как eFootball PES 2021, могут аварийно завершаться при назначении потоков "
            "на энергоэффективные ядра.\n\n"
            "Fix2021 напрямую вызывает Windows API GetLogicalProcessorInformationEx (RelationProcessorCore) "
            "и читает реестр Windows, чтобы определить ядра с высшим EfficiencyClass и создать jugar.bat "
            "с 64-битной маской привязки группы 0 через start /Affinity."
        ),
        "about_safe_title": "✓  НЕ ИЗМЕНЯЕТ ОРИГИНАЛЬНЫЕ ФАЙЛЫ ИГРЫ",
        "about_safe_body": (
            "Эта утилита никогда не редактирует, не патчит и не заменяет PES2021.exe или другие файлы игры. "
            "Она создаёт только внешний скрипт jugar.bat и, по желанию, ярлык на рабочем столе."
        ),
        "about_build_title": "СБОРКА В ОДИН ФАЙЛ (PYINSTALLER)",
        "about_disclaimer": (
            "Примечание: Fix2021 — независимая утилита без официальной связи с правообладателями и без "
            "использования защищённых товарных знаков. Дизайн вдохновлён только тёмной цветовой палитрой."
        ),
    },
    "zh": {
        "subtitle": "eFootball PES 2021 CPU 亲和性优化工具",
        "header_badge": "INTEL & AMD HYBRID FIX",
        "lang_label": "语言",
        "nav_inicio": "主页",
        "nav_ayuda": "帮助",
        "nav_acerca": "关于",
        "cpu_section": "处理器摘要",
        "cpu_badge_hybrid": "混合架构",
        "cpu_badge_non_hybrid": "非混合 CPU",
        "cpu_badge_error": "检测错误",
        "btn_rescan": "重新检测",
        "metric_total": "总核心 / 线程数",
        "metric_total_sub": "{cores} 核 · {threads} 线程{group_note}",
        "group_note_single": "（组 0）",
        "group_note_multi": "（组 0 中 {group0} 线程）",
        "metric_hp": "高性能核心",
        "metric_hp_sub_hybrid": "EfficiencyClass {cls}（最高）",
        "metric_hp_sub_all": "全部为类别 {cls}",
        "metric_hp_na": "不可用",
        "metric_mask": "亲和性掩码（组 0）",
        "btn_copy": "复制",
        "btn_copied": "已复制!",
        "mask_none": "未选择任何线程",
        "mask_auto_hybrid": "{count} 线程 · 推荐（自动）",
        "mask_auto_non_hybrid": "{count} 线程 · 全部（组 0）",
        "mask_manual": "{count} 线程 · 手动选择",
        "notice_error": "无法读取 CPU 核心拓扑：{error}",
        "notice_hybrid": (
            "检测到混合架构 CPU（EfficiencyClass 等级：{classes}）。"
            "已自动仅选择 {threads} 个高性能逻辑线程（等级 {highest}）。{extra}"
        ),
        "notice_multi_group_extra": " 掩码已限制在组 0（最多 64 位）。",
        "notice_non_hybrid": (
            "您的 CPU 不是混合架构：所有核心共享相同的 EfficiencyClass。"
            "已选择组 0 中所有可用逻辑线程；您仍可生成 jugar.bat 或手动选择线程。"
        ),
        "thread_map_title": "逻辑线程分布（组 0）",
        "thread_map_legend": "■ 已启用   ■ 未启用   ● 高性能",
        "exe_section": "游戏可执行文件与选项",
        "btn_browse": "浏览 .exe...",
        "dialog_select_exe_title": "选择游戏可执行文件 (.exe)",
        "dialog_ft_exe": "Windows 可执行文件",
        "dialog_ft_all": "所有文件",
        "dest_folder_label": "目标文件夹：",
        "dest_folder_none": "未选择文件夹",
        "sider_none": "Sider：未选择",
        "sider_found": "SiderAddons\\sider.exe：已检测到",
        "sider_missing": "SiderAddons\\sider.exe：未找到",
        "opt_sider": "如果游戏目录存在 SiderAddons\\sider.exe，则自动检测并启动",
        "opt_shortcut": "在桌面创建指向 jugar.bat 的快捷方式（继承游戏 .exe 图标）",
        "opt_manual": "生成前手动调整要包含的逻辑线程",
        "manual_title": "手动选择线程（组 0，最多 64 位）",
        "manual_empty": "没有可供手动选择的线程。",
        "preset_hp": "仅高性能",
        "preset_all": "全部（组 0）",
        "preset_no_smt": "关闭 SMT",
        "preset_invert": "反选",
        "preview_section": "{bat} 预览与生成",
        "preview_safe_note": "不会修改任何游戏原始文件",
        "preview_zero_mask": "⚠ 请至少选择一个逻辑线程以生成 jugar.bat。",
        "btn_generate": "生成 jugar.bat",
        "warn_no_exe_banner": "请先选择游戏可执行文件 (.exe)。",
        "warn_no_exe_dialog": "请先选择游戏可执行文件（例如 PES2021.exe）。",
        "err_zero_mask_banner": "亲和性掩码为 0，请至少选择一个线程。",
        "err_zero_mask_dialog": "在生成 jugar.bat 之前必须至少包含一个逻辑线程。",
        "err_gen_banner": "生成 jugar.bat 失败：{error}",
        "err_gen_dialog": "无法生成 {bat}：\n{error}",
        "res_sider_yes": "是（SiderAddons\\sider.exe）",
        "res_sider_no": "否",
        "res_shortcut_ok": "\n已创建快捷方式：{path}",
        "res_shortcut_err": "\n提示：无法创建快捷方式（{error}）。",
        "res_summary": "✓ 已生成 {bat}：{bat_path}\n掩码：{mask}  ·  启动 Sider：{sider}{shortcut}",
        "shortcut_desc": "使用 CPU 亲和性启动 {exe}（{app} v{version}）",
        # Help
        "help_title": "快速使用指南",
        "help_intro": "按照以下步骤即可在 Intel 或 AMD 混合架构 CPU 上稳定启动 eFootball PES 2021。",
        "help_s1_title": "选择 PES2021.exe",
        "help_s1_desc": (
            "在“主页”中点击「浏览 .exe...」，选择游戏安装目录中的 PES2021.exe"
            "（通常位于 ...\\steamapps\\common\\eFootball PES 2021\\PES2021.exe）。"
            "Fix2021 会自动检查同目录下是否存在 SiderAddons\\sider.exe。"
        ),
        "help_s2_title": "检查亲和性掩码和选项",
        "help_s2_desc": (
            "如果 CPU 为混合架构（Intel 大小核或 AMD Zen/Zen c），Fix2021 会自动只选择最高 "
            "EfficiencyClass 的线程。如果不是混合架构，则选择组 0 的所有线程，仍可生成或手动调整。"
        ),
        "help_s3_title": "生成 jugar.bat（及可选快捷方式）",
        "help_s3_desc": (
            "点击洋红色按钮「生成 jugar.bat」。程序只会在游戏目录生成启动脚本（不会修改 PES2021.exe）。"
            "若勾选了快捷方式选项，桌面快捷方式将直接继承游戏可执行文件的图标。"
        ),
        "help_s4_title": "先打开 Steam，再通过 jugar.bat 启动",
        "help_s4_desc": (
            "如果使用 Steam 版本，请先打开并登录 Steam，然后运行 jugar.bat 或桌面快捷方式。"
            "若检测并启用了 Sider，它会在游戏前自动启动。"
        ),
        "help_tips_title": "如果仍然闪退怎么办？",
        "help_tips_body": (
            "• 在“手动调整”中点击「关闭 SMT」尝试仅使用物理核心。\n"
            "• 检查 SiderAddons 目录是否缺少文件或存在不兼容插件。\n"
            "• 如果 Windows 阻止在 Program Files 中写入，请检查权限或以管理员身份运行。\n"
            "• 确保杀毒软件未拦截 sider.exe 或生成的快捷方式。\n"
            "• 如需恢复原状，只需删除 jugar.bat 和快捷方式，游戏原文件完全未动。"
        ),
        # About
        "about_meta": "版本 {version}  •  Python 标准库（无外部依赖）",
        "about_how_title": "FIX2021 的工作原理",
        "about_how_body": (
            "现代混合架构处理器（如第 12 代及更新的 Intel Core 大小核或 AMD Zen/Zen c）"
            "包含不同性能等级（EfficiencyClass）的核心。像 eFootball PES 2021 这样的较旧引擎，"
            "在线程调度到低能效核心时可能会意外闪退。\n\n"
            "Fix2021 直接调用 Windows 原生 API GetLogicalProcessorInformationEx（RelationProcessorCore）"
            "并读取系统注册表，以识别最高 EfficiencyClass 的核心，然后生成使用 start /Affinity "
            "64 位组 0 亲和性掩码的 jugar.bat 启动脚本。"
        ),
        "about_safe_title": "✓  不会修改任何游戏原始文件",
        "about_safe_body": (
            "本工具绝不会编辑、打补丁或替换 PES2021.exe 或任何游戏内部文件。"
            "它只会生成外部 jugar.bat 脚本，以及可选的桌面快捷方式。"
        ),
        "about_build_title": "打包为单文件可执行程序（PYINSTALLER）",
        "about_disclaimer": (
            "声明：Fix2021 为独立工具，与任何官方机构无关联，亦未使用受保护的第三方商标。"
            "界面配色灵感仅来源于深色菜单风格。"
        ),
    },
    "ja": {
        "subtitle": "eFootball PES 2021 用 CPU アフィニティ設定ツール",
        "header_badge": "INTEL & AMD HYBRID FIX",
        "lang_label": "言語",
        "nav_inicio": "ホーム",
        "nav_ayuda": "ヘルプ",
        "nav_acerca": "情報",
        "cpu_section": "プロセッサ概要",
        "cpu_badge_hybrid": "ハイブリッド構成",
        "cpu_badge_non_hybrid": "非ハイブリッド CPU",
        "cpu_badge_error": "検出エラー",
        "btn_rescan": "再スキャン",
        "metric_total": "総コア / スレッド数",
        "metric_total_sub": "{cores} コア · {threads} スレッド{group_note}",
        "group_note_single": "（グループ 0）",
        "group_note_multi": "（グループ 0: {group0} スレッド）",
        "metric_hp": "高性能コア",
        "metric_hp_sub_hybrid": "EfficiencyClass {cls}（最高）",
        "metric_hp_sub_all": "すべてクラス {cls}",
        "metric_hp_na": "利用不可",
        "metric_mask": "アフィニティマスク（グループ 0）",
        "btn_copy": "コピー",
        "btn_copied": "完了!",
        "mask_none": "スレッド未選択",
        "mask_auto_hybrid": "{count} スレッド · 推奨（自動）",
        "mask_auto_non_hybrid": "{count} スレッド · すべて（グループ 0）",
        "mask_manual": "{count} スレッド · 手動選択",
        "notice_error": "CPU コア構成を取得できませんでした: {error}",
        "notice_hybrid": (
            "ハイブリッド CPU を検出しました（EfficiencyClass: {classes}）。"
            "高性能な {threads} 論理スレッド（クラス {highest}）のみを自動選択しました。{extra}"
        ),
        "notice_multi_group_extra": " マスクはグループ 0（最大 64 ビット）に制限されています。",
        "notice_non_hybrid": (
            "お使いの CPU はハイブリッド構成ではありません（全コアが同一の EfficiencyClass）。"
            "グループ 0 の全スレッドを選択しています。このまま jugar.bat を生成することも、手動選択も可能です。"
        ),
        "thread_map_title": "論理スレッドマップ（グループ 0）",
        "thread_map_legend": "■ 有効   ■ 無効   ● 高性能",
        "exe_section": "ゲーム実行ファイルと設定",
        "btn_browse": "参照 .exe...",
        "dialog_select_exe_title": "ゲームの実行ファイル (.exe) を選択",
        "dialog_ft_exe": "Windows 実行ファイル",
        "dialog_ft_all": "すべてのファイル",
        "dest_folder_label": "出力フォルダ:",
        "dest_folder_none": "フォルダ未選択",
        "sider_none": "Sider: 未選択",
        "sider_found": "SiderAddons\\sider.exe: 検出済み",
        "sider_missing": "SiderAddons\\sider.exe: 見つかりません",
        "opt_sider": "ゲームフォルダ内に SiderAddons\\sider.exe があれば自動検出して起動する",
        "opt_shortcut": "jugar.bat へのデスクトップショートカットを作成（ゲームの .exe アイコンを継承）",
        "opt_manual": "生成前に含める論理スレッドを手動で調整する",
        "manual_title": "スレッド手動選択（グループ 0・最大 64 ビット）",
        "manual_empty": "手動選択できるスレッドがありません。",
        "preset_hp": "高性能のみ",
        "preset_all": "すべて（G0）",
        "preset_no_smt": "SMT 無効",
        "preset_invert": "反転",
        "preview_section": "{bat} プレビューと生成",
        "preview_safe_note": "ゲームの元ファイルは変更しません",
        "preview_zero_mask": "⚠ jugar.bat を生成するには少なくとも 1 つのスレッドを選択してください。",
        "btn_generate": "jugar.bat を生成",
        "warn_no_exe_banner": "先にゲームの実行ファイル (.exe) を選択してください。",
        "warn_no_exe_dialog": "先にゲームの実行ファイル（例: PES2021.exe）を選択してください。",
        "err_zero_mask_banner": "アフィニティマスクが 0 です。1 つ以上のスレッドを選択してください。",
        "err_zero_mask_dialog": "jugar.bat を生成する前に少なくとも 1 つの論理スレッドを含める必要があります。",
        "err_gen_banner": "jugar.bat の生成エラー: {error}",
        "err_gen_dialog": "{bat} を生成できませんでした:\n{error}",
        "res_sider_yes": "はい（SiderAddons\\sider.exe）",
        "res_sider_no": "いいえ",
        "res_shortcut_ok": "\nショートカット作成: {path}",
        "res_shortcut_err": "\n注意: ショートカットを作成できませんでした（{error}）。",
        "res_summary": "✓ {bat} を生成しました: {bat_path}\nマスク: {mask}  ·  Sider 起動: {sider}{shortcut}",
        "shortcut_desc": "CPU アフィニティ付きで {exe} を起動（{app} v{version}）",
        # Help
        "help_title": "クイックガイド",
        "help_intro": "Intel / AMD ハイブリッド CPU で eFootball PES 2021 を安定して起動する手順です。",
        "help_s1_title": "PES2021.exe を選択",
        "help_s1_desc": (
            "「ホーム」タブで「参照 .exe...」を押し、インストール先の PES2021.exe を選択します"
            "（通常 ...\\steamapps\\common\\eFootball PES 2021\\PES2021.exe）。"
            "同じフォルダ内の SiderAddons\\sider.exe を自動で検出します。"
        ),
        "help_s2_title": "アフィニティとオプションを確認",
        "help_s2_desc": (
            "ハイブリッド CPU（Intel P/E コアや AMD Zen/Zen c）の場合、最高 EfficiencyClass のスレッドのみを"
            "自動選択します。非ハイブリッド CPU ではグループ 0 の全スレッドを選択し、手動調整も可能です。"
        ),
        "help_s3_title": "jugar.bat を生成（ショートカットは任意）",
        "help_s3_desc": (
            "「jugar.bat を生成」ボタンを押します。ゲームフォルダに起動スクリプトのみ作成され、"
            "PES2021.exe は変更されません。ショートカットを作成するとゲーム本体のアイコンを継承します。"
        ),
        "help_s4_title": "Steam を先に開いてから jugar.bat を実行",
        "help_s4_desc": (
            "Steam 版の場合は先に Steam を起動・ログインしてください。その後 jugar.bat またはデスクトップの"
            "ショートカットを実行します。Sider が検出・有効ならゲームより先に自動起動します。"
        ),
        "help_tips_title": "それでもクラッシュする場合は？",
        "help_tips_body": (
            "• 「手動調整」の「SMT 無効」で物理コアのみを試してみてください。\n"
            "• SiderAddons 内に不足ファイルや非互換モジュールがないか確認してください。\n"
            "• Program Files への書き込みが制限される場合は管理者権限で実行してください。\n"
            "• ウイルス対策ソフトが sider.exe やショートカットを遮断していないか確認してください。\n"
            "• 元に戻すには jugar.bat とショートカットを削除するだけで、元ファイルは無傷です。"
        ),
        # About
        "about_meta": "バージョン {version}  •  Python 標準ライブラリのみ（外部依存なし）",
        "about_how_title": "FIX2021 の仕組み",
        "about_how_body": (
            "最新のハイブリッド CPU（Intel 第 12 世代以降の P/E コアや AMD Zen/Zen c）は、"
            "性能レベルの異なるコア（EfficiencyClass）を組み合わせています。eFootball PES 2021 のような"
            "旧世代エンジンでは、省電力コアへのスレッド割り当てにより予期しない終了が起きることがあります。\n\n"
            "Fix2021 は Windows ネイティブ API の GetLogicalProcessorInformationEx（RelationProcessorCore）と"
            "レジストリを参照して最高 EfficiencyClass のコアを特定し、start /Affinity による 64 ビット"
            "（グループ 0）アフィニティマスク付き jugar.bat を生成します。"
        ),
        "about_safe_title": "✓  ゲームの元ファイルは変更しません",
        "about_safe_body": (
            "このツールは PES2021.exe やゲーム内部ファイルを編集・パッチ・置換することは一切ありません。"
            "外部の jugar.bat と、任意でデスクトップショートカットのみを作成します。"
        ),
        "about_build_title": "単一実行ファイルへのビルド（PYINSTALLER）",
        "about_disclaimer": (
            "注意: Fix2021 は独立したユーティリティであり、公式提携や保護された商標の使用はありません。"
            "デザインはダークカラー配色のみを着想源としています。"
        ),
    },
    "tr": {
        "subtitle": "eFootball PES 2021 için CPU Benzeşim (Affinity) Aracı",
        "header_badge": "INTEL & AMD HYBRID FIX",
        "lang_label": "DİL",
        "nav_inicio": "ANA SAYFA",
        "nav_ayuda": "YARDIM",
        "nav_acerca": "HAKKINDA",
        "cpu_section": "İŞLEMCİ ÖZETİ",
        "cpu_badge_hybrid": "HİBRİT MİMARİ",
        "cpu_badge_non_hybrid": "HİBRİT OLMAYAN CPU",
        "cpu_badge_error": "ALGILAMA HATASI",
        "btn_rescan": "Yeniden Tara",
        "metric_total": "TOPLAM ÇEKİRDEK / İŞ PARÇACIĞI",
        "metric_total_sub": "{cores} çekirdek · {threads} iş parçacığı{group_note}",
        "group_note_single": " (grup 0)",
        "group_note_multi": " (grup 0'da {group0})",
        "metric_hp": "YÜKSEK PERFORMANS",
        "metric_hp_sub_hybrid": "EfficiencyClass {cls} (en yüksek)",
        "metric_hp_sub_all": "Tümü sınıf {cls}",
        "metric_hp_na": "Kullanılamıyor",
        "metric_mask": "BENZEŞİM MASKESİ (GRUP 0)",
        "btn_copy": "Kopyala",
        "btn_copied": "Kopyalandı!",
        "mask_none": "Hiçbir iş parçacığı seçilmedi",
        "mask_auto_hybrid": "{count} iş parçacığı · Önerilen (oto)",
        "mask_auto_non_hybrid": "{count} iş parçacığı · Tümü (grup 0)",
        "mask_manual": "{count} iş parçacığı · Manuel seçim",
        "notice_error": "CPU çekirdek yapısı okunamadı: {error}",
        "notice_hybrid": (
            "Hibrit CPU algılandı (EfficiencyClass seviyeleri: {classes}). "
            "Yalnızca en yüksek performansa sahip {threads} mantıksal iş parçacığı "
            "(sınıf {highest}) otomatik seçildi.{extra}"
        ),
        "notice_multi_group_extra": " Maske grup 0 ile sınırlandırıldı (en fazla 64 bit).",
        "notice_non_hybrid": (
            "CPU'nuz hibrit değil: tüm çekirdekler aynı EfficiencyClass değerini paylaşıyor. "
            "Grup 0'daki tüm kullanılabilir mantıksal iş parçacıkları seçildi; yine de jugar.bat "
            "oluşturabilir veya seçimi manuel yapabilirsiniz."
        ),
        "thread_map_title": "Mantıksal iş parçacığı haritası (Grup 0)",
        "thread_map_legend": "■ Etkin   ■ Devre dışı   ● Yüksek perf.",
        "exe_section": "OYUN ÇALIŞTIRILABİLİR DOSYASI VE SEÇENEKLER",
        "btn_browse": "Gözat .exe...",
        "dialog_select_exe_title": "Oyun çalıştırılabilir dosyasını (.exe) seçin",
        "dialog_ft_exe": "Windows Çalıştırılabilir Dosyaları",
        "dialog_ft_all": "Tüm dosyalar",
        "dest_folder_label": "Hedef klasör:",
        "dest_folder_none": "Klasör seçilmedi",
        "sider_none": "Sider: seçilmedi",
        "sider_found": "SiderAddons\\sider.exe: BULUNDU",
        "sider_missing": "SiderAddons\\sider.exe: bulunamadı",
        "opt_sider": "Oyun klasöründe varsa SiderAddons\\sider.exe dosyasını otomatik algıla ve başlat",
        "opt_shortcut": "jugar.bat için masaüstü kısayolu oluştur (oyunun .exe simgesini devralır)",
        "opt_manual": "Dosyayı oluşturmadan önce dahil edilecek iş parçacıklarını manuel ayarla",
        "manual_title": "Manuel iş parçacığı seçimi (Grup 0, en fazla 64 bit)",
        "manual_empty": "Manuel seçim için kullanılabilir iş parçacığı yok.",
        "preset_hp": "Sadece yüksek perf.",
        "preset_all": "Tümü (Grup 0)",
        "preset_no_smt": "SMT Kapalı",
        "preset_invert": "Ters çevir",
        "preview_section": "{bat} ÖNİZLEME VE OLUŞTURMA",
        "preview_safe_note": "Orijinal oyun dosyalarını değiştirmez",
        "preview_zero_mask": "⚠ jugar.bat oluşturmak için en az bir mantıksal iş parçacığı seçin.",
        "btn_generate": "jugar.bat Oluştur",
        "warn_no_exe_banner": "Lütfen önce oyun çalıştırılabilir dosyasını (.exe) seçin.",
        "warn_no_exe_dialog": "Lütfen önce oyun çalıştırılabilir dosyasını (ör. PES2021.exe) seçin.",
        "err_zero_mask_banner": "Benzeşim maskesi 0. En az bir iş parçacığı seçin.",
        "err_zero_mask_dialog": "jugar.bat oluşturmadan önce en az bir mantıksal iş parçacığı seçmelisiniz.",
        "err_gen_banner": "jugar.bat oluşturma hatası: {error}",
        "err_gen_dialog": "{bat} oluşturulamadı:\n{error}",
        "res_sider_yes": "Evet (SiderAddons\\sider.exe)",
        "res_sider_no": "Hayır",
        "res_shortcut_ok": "\nKısayol oluşturuldu: {path}",
        "res_shortcut_err": "\nUyarı: kısayol oluşturulamadı ({error}).",
        "res_summary": "✓ {bat} oluşturuldu: {bat_path}\nMaske: {mask}  ·  Sider başlatma: {sider}{shortcut}",
        "shortcut_desc": "{exe} dosyasını CPU benzeşimi ile başlat ({app} v{version})",
        # Help
        "help_title": "HIZLI KULLANIM REHBERİ",
        "help_intro": "Hibrit Intel veya AMD işlemcilerde eFootball PES 2021'i çökmeden başlatmak için bu adımları izleyin.",
        "help_s1_title": "PES2021.exe dosyasını seçin",
        "help_s1_desc": (
            "Ana Sayfa sekmesinde «Gözat .exe...» düğmesine tıklayın ve oyun klasöründeki PES2021.exe dosyasını "
            "seçin (genellikle ...\\steamapps\\common\\eFootball PES 2021\\PES2021.exe). "
            "Fix2021 aynı klasörde SiderAddons\\sider.exe olup olmadığını otomatik kontrol eder."
        ),
        "help_s2_title": "Benzeşim ve seçenekleri gözden geçirin",
        "help_s2_desc": (
            "İşlemciniz hibrit ise (Intel P-Cores/E-Cores veya AMD Zen/Zen c), Fix2021 yalnızca en yüksek "
            "EfficiencyClass iş parçacıklarını otomatik seçer. Hibrit değilse grup 0'daki tüm iş parçacıkları seçilir."
        ),
        "help_s3_title": "jugar.bat oluşturun (ve isteğe bağlı kısayol)",
        "help_s3_desc": (
            "Pembe «jugar.bat Oluştur» düğmesine basın. Oyun klasöründe yalnızca bir başlatıcı betik oluşturulur "
            "(PES2021.exe değiştirilmez). Kısayol seçeneği işaretliyse simge doğrudan oyunun .exe dosyasından alınır."
        ),
        "help_s4_title": "Önce Steam'i açın, ardından jugar.bat ile başlatın",
        "help_s4_desc": (
            "Steam sürümünü kullanıyorsanız önce Steam'i açıp oturum açın. Ardından jugar.bat veya masaüstü "
            "kısayolunu çalıştırın. Sider algılandıysa ve etkinse oyundan önce otomatik başlatılır."
        ),
        "help_tips_title": "SORUN DEVAM EDERSE NE YAPMALI?",
        "help_tips_body": (
            "• «Manuel ayarla» bölümünden «SMT Kapalı» seçeneğini deneyin.\n"
            "• SiderAddons içinde eksik dosya veya uyumsuz modül olmadığını kontrol edin.\n"
            "• Windows Program Files içine yazmayı engellerse izinleri kontrol edin veya yönetici olarak çalıştırın.\n"
            "• Antivirüs programınızın sider.exe veya kısayolu engellemediğinden emin olun.\n"
            "• Geri almak için jugar.bat ve kısayolu silmeniz yeterlidir; orijinal dosyalar sağlam kalır."
        ),
        # About
        "about_meta": "Sürüm {version}  •  Python standart kütüphanesi (harici bağımlılık yok)",
        "about_how_title": "FIX2021 NASIL ÇALIŞIR?",
        "about_how_body": (
            "Modern hibrit işlemciler —12. nesil ve üzeri Intel Core (P-Cores ve E-Cores) veya AMD Zen/Zen c— "
            "farklı performans düzeylerine (EfficiencyClass) sahip çekirdekleri birleştirir. eFootball PES 2021 "
            "gibi eski motorlar verimlilik çekirdeklerine iş parçacığı atandığında beklenmedik şekilde kapanabilir.\n\n"
            "Fix2021, en yüksek EfficiencyClass çekirdeklerini belirlemek için doğrudan Windows API "
            "GetLogicalProcessorInformationEx (RelationProcessorCore) ve kayıt defterini sorgular; ardından "
            "start /Affinity ile 64 bit grup 0 maskesi kullanan bir jugar.bat oluşturur."
        ),
        "about_safe_title": "✓  ORİJİNAL OYUN DOSYALARINI DEĞİŞTİRMEZ",
        "about_safe_body": (
            "Bu araç PES2021.exe veya herhangi bir dahili oyun dosyasını asla düzenlemez, yamalamaz veya değiştirmez. "
            "Yalnızca harici bir jugar.bat betiği ve isteğe bağlı masaüstü kısayolu oluşturur."
        ),
        "about_build_title": "TEK DOSYA DERLEME (PYINSTALLER)",
        "about_disclaimer": (
            "Not: Fix2021 resmi bir bağlantısı olmayan ve üçüncü taraf tescilli markalarını kullanmayan bağımsız "
            "bir yardımcı programdır. Tasarımı yalnızca koyu renk paletinden esinlenmiştir."
        ),
    },
    "fr": {
        "subtitle": "Sélecteur d'affinité CPU pour eFootball PES 2021",
        "header_badge": "INTEL & AMD HYBRID FIX",
        "lang_label": "LANGUE",
        "nav_inicio": "ACCUEIL",
        "nav_ayuda": "AIDE",
        "nav_acerca": "À PROPOS",
        "cpu_section": "RÉSUMÉ DU PROCESSEUR",
        "cpu_badge_hybrid": "ARCHITECTURE HYBRIDE",
        "cpu_badge_non_hybrid": "CPU NON HYBRIDE",
        "cpu_badge_error": "ERREUR DE DÉTECTION",
        "btn_rescan": "Analyser",
        "metric_total": "CŒURS / THREADS TOTAUX",
        "metric_total_sub": "{cores} cœurs · {threads} threads{group_note}",
        "group_note_single": " (groupe 0)",
        "group_note_multi": " ({group0} dans groupe 0)",
        "metric_hp": "HAUTES PERFORMANCES",
        "metric_hp_sub_hybrid": "EfficiencyClass {cls} (maximum)",
        "metric_hp_sub_all": "Tous classe {cls}",
        "metric_hp_na": "Indisponible",
        "metric_mask": "MASQUE D'AFFINITÉ (GROUPE 0)",
        "btn_copy": "Copier",
        "btn_copied": "Copié !",
        "mask_none": "Aucun thread sélectionné",
        "mask_auto_hybrid": "{count} threads · Recommandé (auto)",
        "mask_auto_non_hybrid": "{count} threads · Tous (groupe 0)",
        "mask_manual": "{count} threads · Sélection manuelle",
        "notice_error": "Impossible de lire la topologie des cœurs : {error}",
        "notice_hybrid": (
            "CPU hybride détecté (niveaux EfficiencyClass : {classes}). "
            "Sélection automatique des {threads} threads logiques hautes performances uniquement "
            "(classe {highest}).{extra}"
        ),
        "notice_multi_group_extra": " Masque limité au groupe 0 (max 64 bits).",
        "notice_non_hybrid": (
            "Votre CPU n'est pas hybride : tous les cœurs partagent la même EfficiencyClass. "
            "Tous les threads logiques du groupe 0 ont été sélectionnés ; vous pouvez tout de même "
            "générer jugar.bat ou choisir les threads manuellement."
        ),
        "thread_map_title": "Carte des threads logiques (Groupe 0)",
        "thread_map_legend": "■ Actif   ■ Inactif   ● Hautes perf.",
        "exe_section": "EXÉCUTABLE DU JEU ET OPTIONS",
        "btn_browse": "Parcourir .exe...",
        "dialog_select_exe_title": "Sélectionner l'exécutable du jeu (.exe)",
        "dialog_ft_exe": "Exécutables Windows",
        "dialog_ft_all": "Tous les fichiers",
        "dest_folder_label": "Dossier cible :",
        "dest_folder_none": "Aucun dossier sélectionné",
        "sider_none": "Sider : non sélectionné",
        "sider_found": "SiderAddons\\sider.exe : DÉTECTÉ",
        "sider_missing": "SiderAddons\\sider.exe : introuvable",
        "opt_sider": "Détecter et lancer automatiquement SiderAddons\\sider.exe s'il est présent",
        "opt_shortcut": "Créer un raccourci bureau vers jugar.bat (hérite de l'icône du .exe)",
        "opt_manual": "Ajuster manuellement les threads logiques inclus avant la génération",
        "manual_title": "Sélection manuelle des threads (Groupe 0, max 64 bits)",
        "manual_empty": "Aucun thread disponible pour la sélection manuelle.",
        "preset_hp": "Hautes perf.",
        "preset_all": "Tous (Groupe 0)",
        "preset_no_smt": "Sans SMT",
        "preset_invert": "Inverser",
        "preview_section": "APERÇU DE {bat} ET GÉNÉRATION",
        "preview_safe_note": "Ne modifie aucun fichier original du jeu",
        "preview_zero_mask": "⚠ Sélectionnez au moins un thread logique pour générer jugar.bat.",
        "btn_generate": "Générer jugar.bat",
        "warn_no_exe_banner": "Veuillez d'abord sélectionner l'exécutable du jeu (.exe).",
        "warn_no_exe_dialog": "Veuillez d'abord sélectionner l'exécutable du jeu (par exemple, PES2021.exe).",
        "err_zero_mask_banner": "Le masque d'affinité est 0. Sélectionnez au moins un thread.",
        "err_zero_mask_dialog": "Vous devez inclure au moins un thread logique avant de générer jugar.bat.",
        "err_gen_banner": "Erreur lors de la génération de jugar.bat : {error}",
        "err_gen_dialog": "Impossible de générer {bat} :\n{error}",
        "res_sider_yes": "Oui (SiderAddons\\sider.exe)",
        "res_sider_no": "Non",
        "res_shortcut_ok": "\nRaccourci créé : {path}",
        "res_shortcut_err": "\nAvertissement : impossible de créer le raccourci ({error}).",
        "res_summary": "✓ {bat} généré : {bat_path}\nMasque : {mask}  ·  Lancer Sider : {sider}{shortcut}",
        "shortcut_desc": "Lancer {exe} avec affinité CPU ({app} v{version})",
        # Help
        "help_title": "GUIDE RAPIDE",
        "help_intro": "Suivez ces étapes pour lancer eFootball PES 2021 sans plantage sur les CPU hybrides Intel et AMD.",
        "help_s1_title": "Sélectionner PES2021.exe",
        "help_s1_desc": (
            "Dans l'onglet Accueil, cliquez sur « Parcourir .exe... » et sélectionnez PES2021.exe dans le dossier "
            "du jeu (généralement ...\\steamapps\\common\\eFootball PES 2021\\PES2021.exe). "
            "Fix2021 vérifie automatiquement la présence de SiderAddons\\sider.exe."
        ),
        "help_s2_title": "Vérifier l'affinité et les options",
        "help_s2_desc": (
            "Si votre CPU est hybride (Intel P-Cores/E-Cores ou AMD Zen/Zen c), Fix2021 sélectionne uniquement "
            "les threads de la plus haute EfficiencyClass. Sinon, tous les threads du groupe 0 sont sélectionnés."
        ),
        "help_s3_title": "Générer jugar.bat (et raccourci optionnel)",
        "help_s3_desc": (
            "Cliquez sur le bouton magenta « Générer jugar.bat ». Seul un script de lancement est créé dans le "
            "dossier du jeu (PES2021.exe reste intact). Le raccourci bureau hérite de l'icône du jeu."
        ),
        "help_s4_title": "Ouvrir Steam avant et lancer via jugar.bat",
        "help_s4_desc": (
            "Pour la version Steam, ouvrez et connectez-vous d'abord à Steam. Exécutez ensuite jugar.bat "
            "ou le raccourci bureau. Si Sider est détecté et activé, il démarre automatiquement avant le jeu."
        ),
        "help_tips_title": "SI LE PROBLÈME PERSISTE",
        "help_tips_body": (
            "• Essayez de désactiver SMT / Hyper-Threading via « Ajuster manuellement » (« Sans SMT »).\n"
            "• Vérifiez qu'il ne manque aucun fichier ou module incompatible dans SiderAddons.\n"
            "• Si Windows bloque l'écriture dans Program Files, vérifiez les droits ou lancez en administrateur.\n"
            "• Vérifiez que votre antivirus ne bloque pas sider.exe ni le raccourci créé.\n"
            "• Pour annuler, supprimez simplement jugar.bat et le raccourci ; le jeu original reste intact."
        ),
        # About
        "about_meta": "Version {version}  •  Bibliothèque standard Python (aucune dépendance externe)",
        "about_how_title": "COMMENT FONCTIONNE FIX2021 ?",
        "about_how_body": (
            "Les processeurs hybrides modernes — Intel Core 12e gén. et plus (P-Cores et E-Cores) ou AMD Zen/Zen c — "
            "combinent des cœurs aux performances différentes (EfficiencyClass). Les moteurs plus anciens comme "
            "eFootball PES 2021 peuvent se fermer brutalement lorsque des threads s'exécutent sur des cœurs d'efficacité.\n\n"
            "Fix2021 interroge directement l'API Windows GetLogicalProcessorInformationEx (RelationProcessorCore) "
            "et le registre système pour identifier les cœurs les plus rapides et générer jugar.bat avec un masque "
            "d'affinité 64 bits (groupe 0) via start /Affinity."
        ),
        "about_safe_title": "✓  NE MODIFIE PAS LES FICHIERS ORIGINAUX DU JEU",
        "about_safe_body": (
            "Cet outil ne modifie, ne patche ni ne remplace jamais PES2021.exe ni aucun fichier interne du jeu. "
            "Il crée uniquement un script externe jugar.bat et, en option, un raccourci bureau."
        ),
        "about_build_title": "COMPILATION EN EXÉCUTABLE UNIQUE (PYINSTALLER)",
        "about_disclaimer": (
            "Avis : Fix2021 est un utilitaire indépendant sans affiliation officielle ni utilisation de marques "
            "protégées. Son interface s'inspire uniquement de la palette de couleurs sombres."
        ),
    },
}


def get_text(lang: str, key: str, **kwargs: object) -> str:
    """Devuelve la cadena localizada para `key`, con respaldo seguro a español."""
    table = TRANSLATIONS.get(lang) or TRANSLATIONS[DEFAULT_LANGUAGE]
    template = table.get(key) or TRANSLATIONS[DEFAULT_LANGUAGE].get(key, key)
    if kwargs:
        return template.format(**kwargs)
    return template


def default_config_path() -> Path:
    """Ruta ligera de configuración en %APPDATA%\\Fix2021\\config.json."""
    appdata = os.environ.get("APPDATA")
    if appdata:
        return Path(appdata) / "Fix2021" / "config.json"
    return Path.home() / ".fix2021_config.json"


def load_saved_language(config_path: Optional[Path] = None) -> str:
    """Carga el idioma guardado o devuelve el idioma por defecto ('es')."""
    path = config_path or default_config_path()
    try:
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            lang = str(data.get("language", DEFAULT_LANGUAGE))
            if lang in TRANSLATIONS:
                return lang
    except (OSError, ValueError, TypeError):
        pass
    return DEFAULT_LANGUAGE


def save_language(lang: str, config_path: Optional[Path] = None) -> None:
    """Guarda la preferencia de idioma de forma silenciosa."""
    if lang not in TRANSLATIONS:
        return
    path = config_path or default_config_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"language": lang}
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass
