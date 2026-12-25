"""Pruebas unitarias e integración simulada para Fix2021 v1.0.0."""

from __future__ import annotations

from pathlib import Path
import struct
import sys
import tempfile
import tkinter as tk
import unittest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fix2021.cpu_info import (
    analyze_cores,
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
    read_shortcut_properties,
)
from fix2021.i18n import (
    SUPPORTED_LANGUAGES,
    TRANSLATIONS,
    get_text,
    load_saved_language,
    save_language,
)
from fix2021.ui import Fix2021App


class TestCPUDetection(unittest.TestCase):
    def test_format_affinity_mask_64bit_hex(self) -> None:
        self.assertEqual(format_affinity_mask(0xFF), "0x00000000000000FF")
        self.assertEqual(format_affinity_mask(0x1_00000000_0000000F), "0x000000000000000F")
        self.assertEqual(format_affinity_mask(0), "0x0000000000000000")

    def test_hybrid_intel_simulation(self) -> None:
        # 4 P-Cores con SMT (8 hilos, clase 1) + 4 E-Cores (4 hilos, clase 0)
        raw = [
            (1, [(0, 0b000000000011)]),
            (1, [(0, 0b000000001100)]),
            (1, [(0, 0b000000110000)]),
            (1, [(0, 0b000011000000)]),
            (0, [(0, 0b000100000000)]),
            (0, [(0, 0b001000000000)]),
            (0, [(0, 0b010000000000)]),
            (0, [(0, 0b100000000000)]),
        ]
        info = analyze_cores(raw, "12th Gen Intel(R) Core(TM) i5-12450H", "GenuineIntel")
        self.assertEqual(info.vendor, "Intel")
        self.assertTrue(info.is_hybrid)
        self.assertEqual(info.total_cores, 8)
        self.assertEqual(info.total_threads, 12)
        self.assertEqual(info.high_perf_cores, 4)
        self.assertEqual(info.high_perf_threads, 8)
        self.assertEqual(info.highest_efficiency_class, 1)
        self.assertEqual(info.recommended_mask_hex, "0x00000000000000FF")

    def test_hybrid_amd_zen_simulation(self) -> None:
        # 2 núcleos Zen (clase 1, 4 hilos) + 4 núcleos Zen c (clase 0, 8 hilos)
        raw = [
            (1, [(0, 0x0003)]),
            (1, [(0, 0x000C)]),
            (0, [(0, 0x0030)]),
            (0, [(0, 0x00C0)]),
            (0, [(0, 0x0300)]),
            (0, [(0, 0x0C00)]),
        ]
        info = analyze_cores(raw, "AMD Ryzen 5 8500G w/ Radeon 740M Graphics", "AuthenticAMD")
        self.assertEqual(info.vendor, "AMD")
        self.assertTrue(info.is_hybrid)
        self.assertEqual(info.high_perf_cores, 2)
        self.assertEqual(info.high_perf_threads, 4)
        self.assertEqual(info.recommended_mask_hex, "0x000000000000000F")

    def test_non_hybrid_cpu_selects_all_group0(self) -> None:
        raw = [(0, [(0, 0x0003 << (i * 2))]) for i in range(6)]
        info = analyze_cores(raw, "AMD Ryzen 5 5600X 6-Core Processor", "AuthenticAMD")
        self.assertFalse(info.is_hybrid)
        self.assertEqual(info.total_cores, 6)
        self.assertEqual(info.total_threads, 12)
        self.assertEqual(info.group0_threads, 12)
        self.assertEqual(info.recommended_mask_hex, "0x0000000000000FFF")

    def test_multiple_groups_limited_to_group0(self) -> None:
        raw = [
            (1, [(0, 0x0003)]),
            (1, [(1, 0x0003)]),  # Grupo 1 debe quedar fuera de la máscara de 64 bits
            (0, [(0, 0x0004)]),
        ]
        info = analyze_cores(raw, "Intel Xeon Hybrid", "GenuineIntel")
        self.assertTrue(info.has_multiple_groups)
        self.assertEqual(info.total_threads, 5)
        self.assertEqual(info.group0_threads, 3)
        self.assertEqual(info.recommended_mask_hex, "0x0000000000000003")

    def test_real_host_cpu_detection(self) -> None:
        info = detect_cpu()
        print(
            f"\n[CPU REAL] {info.vendor} | {info.model_name} | "
            f"núcleos={info.total_cores}, hilos={info.total_threads}, "
            f"híbrida={info.is_hybrid}, alto_rend={info.high_perf_cores}/{info.high_perf_threads}, "
            f"clases={info.efficiency_classes}, máscara={info.recommended_mask_hex}"
        )
        self.assertIsNone(info.error)
        self.assertGreater(info.total_cores, 0)
        self.assertGreater(info.total_threads, 0)
        self.assertTrue(info.recommended_mask_hex.startswith("0x"))
        self.assertEqual(len(info.recommended_mask_hex), 18)
        self.assertNotEqual(info.recommended_mask, 0)

    def test_thread_mask_roundtrip(self) -> None:
        threads = [0, 2, 4, 6, 11]
        mask = mask_from_threads(threads)
        self.assertEqual(threads_from_mask(mask), threads)


class TestIconAsset(unittest.TestCase):
    def test_ico_contains_required_resolutions(self) -> None:
        ico_path = PROJECT_ROOT / "assets" / "fix2021.ico"
        self.assertTrue(ico_path.is_file(), "assets/fix2021.ico debe existir")
        data = ico_path.read_bytes()
        reserved, img_type, count = struct.unpack_from("<HHH", data, 0)
        self.assertEqual(reserved, 0)
        self.assertEqual(img_type, 1)
        self.assertEqual(count, 4)

        dims = []
        for i in range(count):
            w, h, _cc, _res, _planes, bpp, size_in_res, offset = struct.unpack_from(
                "<BBBBHHII", data, 6 + i * 16
            )
            dims.append((256 if w == 0 else w, 256 if h == 0 else h))
            self.assertEqual(bpp, 32)
            self.assertGreater(size_in_res, 0)
            self.assertLessEqual(offset + size_in_res, len(data))

        self.assertEqual(dims, [(16, 16), (32, 32), (48, 48), (256, 256)])
        print(f"[ICO OK] {ico_path} ({len(data)} bytes) resoluciones={dims}")


class TestBatAndShortcutSimulation(unittest.TestCase):
    def test_build_bat_content_without_and_with_sider(self) -> None:
        plain = build_bat_content("PES2021.exe", 0xFF, include_sider=False)
        self.assertEqual(plain, '@echo off\r\nstart "" /Affinity 0x00000000000000FF "PES2021.exe"\r\n')

        with_sider = build_bat_content("PES2021.exe", 0xFF, include_sider=True)
        self.assertIn('start "" /D "%~dp0SiderAddons" "sider.exe"\r\n', with_sider)
        self.assertTrue(
            with_sider.endswith('start "" /Affinity 0x00000000000000FF "PES2021.exe"\r\n')
        )

    def test_simulated_generation_and_shortcut_in_temp_dir(self) -> None:
        with tempfile.TemporaryDirectory(prefix="fix2021_test_") as tmp:
            tmp_root = Path(tmp)
            game_dir = tmp_root / "eFootball PES 2021 (Simulación)"
            fake_desktop = tmp_root / "Desktop_Simulado"
            sider_dir = game_dir / "SiderAddons"
            sider_dir.mkdir(parents=True)
            fake_desktop.mkdir(parents=True)

            exe_path = game_dir / "PES2021.exe"
            sider_exe = sider_dir / "sider.exe"
            exe_path.write_bytes(b"MZ")  # Simulado
            sider_exe.write_bytes(b"MZ")

            self.assertEqual(detect_sider(exe_path), sider_exe)

            # 1) Con Sider habilitado
            res_sider = generate_bat(exe_path, 0xFF, use_sider_if_present=True)
            self.assertEqual(res_sider.bat_path, game_dir / BAT_FILENAME)
            self.assertTrue(res_sider.sider_detected)
            self.assertTrue(res_sider.sider_included)
            self.assertIn('sider.exe', res_sider.bat_path.read_text(encoding="utf-8"))

            # 2) Crear acceso directo en escritorio simulado (no toca el escritorio real)
            lnk_path = create_desktop_shortcut(
                bat_path=res_sider.bat_path,
                exe_path=exe_path,
                shortcut_name="PES2021 (Fix2021 Sim)",
                shortcut_dir=fake_desktop,
            )
            self.assertTrue(lnk_path.is_file())
            props = read_shortcut_properties(lnk_path)
            print(f"[SHORTCUT OK] {props}")

            self.assertEqual(Path(props["TargetPath"]).resolve(), res_sider.bat_path.resolve())
            self.assertEqual(Path(props["WorkingDirectory"]).resolve(), game_dir.resolve())
            self.assertEqual(props["IconLocation"], f"{exe_path.resolve()},0")

            # 3) Sin Sider (opción desmarcada)
            res_plain = generate_bat(exe_path, 0xFF, use_sider_if_present=False)
            self.assertFalse(res_plain.sider_included)
            plain_text = res_plain.bat_path.read_text(encoding="utf-8")
            self.assertNotIn("sider.exe", plain_text)
            self.assertEqual(
                plain_text.replace("\r\n", "\n"),
                '@echo off\nstart "" /Affinity 0x00000000000000FF "PES2021.exe"\n',
            )


class TestTkinterUISmoke(unittest.TestCase):
    def test_app_renders_and_switches_tabs_hybrid_and_non_hybrid(self) -> None:
        root = tk.Tk()
        root.withdraw()
        try:
            app = Fix2021App(root, persist_language=False)
            root.update_idletasks()
            self.assertEqual(root.title(), "Fix2021 v1.0.0")
            for tab in ("ayuda", "acerca", "inicio"):
                app._switch_tab(tab)
                root.update_idletasks()
                self.assertEqual(app.active_tab, tab)

            # Activar panel manual y probar presets
            app.manual_opt_var.set(True)
            app._toggle_manual_panel()
            app._preset_no_smt()
            self.assertNotEqual(app.active_mask, 0)
            saved_mask = app.active_mask
            app._switch_tab("ayuda")

            # Cambiar idioma en vivo por los 7 idiomas preservando pestaña y máscara manual
            for code, _name in SUPPORTED_LANGUAGES:
                app.set_language(code)
                root.update_idletasks()
                self.assertEqual(app.lang, code)
                self.assertEqual(app.active_tab, "ayuda")
                self.assertEqual(app.active_mask, saved_mask)
                self.assertEqual(app._generate_btn.cget("text"), get_text(code, "btn_generate"))

            app._switch_tab("inicio")
            app._preset_all()
            app._preset_high_perf()
            app.manual_opt_var.set(False)
            app._toggle_manual_panel()
            root.update_idletasks()

            # Simular CPU no híbrida en UI (español)
            app.set_language("es")
            non_hybrid = analyze_cores([(0, [(0, 0x3 << (i * 2))]) for i in range(4)], "AMD Ryzen 3 3300X")
            app.cpu_info = non_hybrid
            app.active_mask = non_hybrid.recommended_mask
            app._refresh_cpu_widgets()
            app._update_preview()
            self.assertIn("no es híbrida", app._cpu_notice.cget("text").lower())
        finally:
            root.destroy()


class TestI18n(unittest.TestCase):
    def test_all_languages_have_identical_keys_and_placeholders(self) -> None:
        import re

        codes = [code for code, _ in SUPPORTED_LANGUAGES]
        self.assertEqual(codes, ["es", "en", "ru", "zh", "ja", "tr", "fr"])
        base_keys = set(TRANSLATIONS["es"].keys())
        ph_re = re.compile(r"\{[a-zA-Z0-9_]+\}")

        for code in codes:
            self.assertIn(code, TRANSLATIONS)
            lang_keys = set(TRANSLATIONS[code].keys())
            self.assertEqual(lang_keys, base_keys, f"Claves distintas en idioma {code}")
            for key in base_keys:
                self.assertTrue(TRANSLATIONS[code][key].strip(), f"Texto vacío: {code}.{key}")
                base_ph = set(ph_re.findall(TRANSLATIONS["es"][key]))
                lang_ph = set(ph_re.findall(TRANSLATIONS[code][key]))
                self.assertEqual(lang_ph, base_ph, f"Placeholders distintos en {code}.{key}")

    def test_language_persistence_in_temp_config(self) -> None:
        with tempfile.TemporaryDirectory(prefix="fix2021_i18n_") as tmp:
            cfg = Path(tmp) / "config.json"
            self.assertEqual(load_saved_language(cfg), "es")
            for code, _ in SUPPORTED_LANGUAGES:
                save_language(code, cfg)
                self.assertEqual(load_saved_language(cfg), code)
            save_language("xx_invalid", cfg)
            self.assertEqual(load_saved_language(cfg), "fr")


if __name__ == "__main__":
    unittest.main(verbosity=2)
