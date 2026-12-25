"""Generador del icono multirresolución assets/fix2021.ico usando solo stdlib.

Diseño inspirado en la estética visual de eFootball PES 2021:
- Fondo azul marino muy oscuro (#0A0E1A) con degradado sutil hacia #12192B
- Franjas diagonales en azul eléctrico (#00A8FF) y magenta neón (#E6007E)
- Emblema tipográfico geométrico "21" estilizado en blanco puro (#FFFFFF)
- Sin marcas registradas ni archivos protegidos

Resoluciones incluidas: 16x16, 32x32, 48x48 y 256x256.
Formato: DIB/BMP 32-bit BGRA para 16/32/48 (máxima compatibilidad Win32/Tkinter)
y PNG 32-bit RGBA para 256x256 (estándar Vista+/Explorer/PyInstaller).
"""

from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path
from typing import List, Tuple

SIZES: Tuple[int, ...] = (16, 32, 48, 256)

# Paleta PES 2021-inspired
BG_DARK = (10, 14, 26, 255)        # #0A0E1A
BG_SLATE = (18, 25, 43, 255)       # #12192B
BORDER_BLUE = (31, 44, 71, 255)    # #1F2C47
ELECTRIC_BLUE = (0, 168, 255, 255) # #00A8FF
NEON_MAGENTA = (230, 0, 126, 255)  # #E6007E
PURE_WHITE = (255, 255, 255, 255)  # #FFFFFF
SHADOW_DARK = (5, 7, 14, 210)


def _clamp01(v: float) -> float:
    return 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)


def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    t = _clamp01((x - edge0) / (edge1 - edge0))
    return t * t * (3.0 - 2.0 * t)


def _sd_rounded_box(px: float, py: float, cx: float, cy: float, hx: float, hy: float, r: float) -> float:
    dx = abs(px - cx) - hx + r
    dy = abs(py - cy) - hy + r
    out = math.hypot(max(dx, 0.0), max(dy, 0.0))
    inside = min(max(dx, dy), 0.0)
    return out + inside - r


def _sd_segment(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    pax = px - ax
    pay = py - ay
    bax = bx - ax
    bay = by - ay
    denom = bax * bax + bay * bay
    h = 0.0 if denom == 0.0 else _clamp01((pax * bax + pay * bay) / denom)
    return math.hypot(pax - bax * h, pay - bay * h)


def _sd_polygon(px: float, py: float, verts: List[Tuple[float, float]]) -> float:
    """Distancia con signo a un polígono cerrado (negativa en el interior)."""
    n = len(verts)
    d_sq = float("inf")
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = verts[i]
        xj, yj = verts[j]
        # Distancia al segmento i-j
        ex, ey = xj - xi, yj - yi
        wx, wy = px - xi, py - yi
        denom = ex * ex + ey * ey
        t = 0.0 if denom == 0.0 else _clamp01((wx * ex + wy * ey) / denom)
        cx, cy = wx - ex * t, wy - ey * t
        seg_sq = cx * cx + cy * cy
        if seg_sq < d_sq:
            d_sq = seg_sq
        # Regla even-odd
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / ((yj - yi) or 1e-12) + xi):
            inside = not inside
        j = i
    dist = math.sqrt(d_sq)
    return -dist if inside else dist


def _blend(dst: Tuple[float, float, float, float], src: Tuple[float, float, float, float], alpha: float) -> Tuple[float, float, float, float]:
    sa = _clamp01(alpha * src[3])
    if sa <= 0.0:
        return dst
    da = dst[3]
    oa = sa + da * (1.0 - sa)
    if oa <= 1e-6:
        return (0.0, 0.0, 0.0, 0.0)
    r = (src[0] * sa + dst[0] * da * (1.0 - sa)) / oa
    g = (src[1] * sa + dst[1] * da * (1.0 - sa)) / oa
    b = (src[2] * sa + dst[2] * da * (1.0 - sa)) / oa
    return (r, g, b, oa)


def _norm_rgba(c: Tuple[int, int, int, int]) -> Tuple[float, float, float, float]:
    return (c[0] / 255.0, c[1] / 255.0, c[2] / 255.0, c[3] / 255.0)


# Polígonos normalizados en [0, 1] para las franjas diagonales estilizadas
_STRIPE_BLUE_MAIN = [(-0.08, 0.80), (0.76, -0.08), (0.98, -0.08), (-0.08, 1.03)]
_STRIPE_BLUE_THIN = [(0.16, 1.08), (1.08, 0.14), (1.08, 0.23), (0.25, 1.08)]
_STRIPE_MAGENTA_MAIN = [(0.34, 1.08), (1.08, 0.31), (1.08, 0.56), (0.58, 1.08)]
_STRIPE_MAGENTA_TOP = [(-0.08, 0.16), (0.16, -0.08), (0.33, -0.08), (-0.08, 0.33)]

# Emblema geométrico "21" estilizado en estilo deportivo/broadcast (polígonos continuos sin muescas)
# Coordenadas normalizadas en [0, 1], centradas visualmente.
_DIGIT_2_POLYS = [
    # Barra superior + bajada derecha + diagonal continua en una sola pieza limpia
    [
        (0.18, 0.25), (0.54, 0.25), (0.51, 0.48),
        (0.28, 0.66), (0.49, 0.66), (0.47, 0.76),
        (0.11, 0.76), (0.13, 0.66), (0.39, 0.45),
        (0.41, 0.35), (0.16, 0.35),
    ],
]

_DIGIT_1_POLYS = [
    # Silueta única continua del "1" deportivo inclinado con serifa superior y base
    [
        (0.59, 0.31), (0.74, 0.25), (0.85, 0.25),
        (0.77, 0.66), (0.86, 0.66), (0.84, 0.76),
        (0.55, 0.76), (0.57, 0.66), (0.66, 0.66),
        (0.71, 0.37), (0.62, 0.41),
    ],
]


def _sd_emblem_21(u: float, v: float) -> float:
    d = float("inf")
    for poly in _DIGIT_2_POLYS:
        dp = _sd_polygon(u, v, poly)
        if dp < d:
            d = dp
    for poly in _DIGIT_1_POLYS:
        dp = _sd_polygon(u, v, poly)
        if dp < d:
            d = dp
    return d


def _render_icon_rgba(size: int) -> bytes:
    """Renderiza el icono RGBA (size x size) con anti-aliasing analítico SDF."""
    aa = max(1.0 / (size * 1.4), 0.004)
    # En iconos muy pequeños, engrosamos ligeramente el "21" para máxima legibilidad
    stroke_boost = 0.018 if size <= 16 else (0.010 if size <= 32 else (0.004 if size <= 48 else 0.0))

    bg_dark = _norm_rgba(BG_DARK)
    bg_slate = _norm_rgba(BG_SLATE)
    blue = _norm_rgba(ELECTRIC_BLUE)
    magenta = _norm_rgba(NEON_MAGENTA)
    white = _norm_rgba(PURE_WHITE)
    shadow = _norm_rgba(SHADOW_DARK)

    # Sombra ligera dentro del badge para que el "21" destaque
    pad = 0.04 if size >= 32 else 0.02
    corner_r = 0.20 if size >= 32 else 0.18
    half = 0.5 - pad

    buf = bytearray(size * size * 4)
    idx = 0

    for y in range(size):
        v = (y + 0.5) / size
        for x in range(size):
            u = (x + 0.5) / size

            # Máscara del escudo redondeado
            d_box = _sd_rounded_box(u, v, 0.5, 0.5, half, half, corner_r)
            outer_alpha = 1.0 - _smoothstep(-aa, aa, d_box)
            if outer_alpha <= 0.0:
                buf[idx : idx + 4] = b"\x00\x00\x00\x00"
                idx += 4
                continue

            # Degradado de fondo azul marino -> azul pizarra oscuro
            grad_t = _clamp01((u * 0.45 + v * 0.65) - 0.10)
            col = (
                bg_dark[0] * (1.0 - grad_t) + bg_slate[0] * grad_t,
                bg_dark[1] * (1.0 - grad_t) + bg_slate[1] * grad_t,
                bg_dark[2] * (1.0 - grad_t) + bg_slate[2] * grad_t,
                1.0,
            )

            # Resplandor sutil radial azul arriba-izq y magenta abajo-der
            glow_b = max(0.0, 1.0 - math.hypot(u - 0.18, v - 0.20) * 1.45)
            glow_m = max(0.0, 1.0 - math.hypot(u - 0.85, v - 0.84) * 1.40)
            col = _blend(col, blue, glow_b * glow_b * 0.28)
            col = _blend(col, magenta, glow_m * glow_m * 0.28)

            # Franjas diagonales dinámicas
            d_bm = _sd_polygon(u, v, _STRIPE_BLUE_MAIN)
            col = _blend(col, blue, (1.0 - _smoothstep(-aa, aa, d_bm)) * 0.90)

            d_bt = _sd_polygon(u, v, _STRIPE_BLUE_THIN)
            col = _blend(col, blue, (1.0 - _smoothstep(-aa, aa, d_bt)) * 0.55)

            d_mm = _sd_polygon(u, v, _STRIPE_MAGENTA_MAIN)
            col = _blend(col, magenta, (1.0 - _smoothstep(-aa, aa, d_mm)) * 0.95)

            d_mt = _sd_polygon(u, v, _STRIPE_MAGENTA_TOP)
            col = _blend(col, magenta, (1.0 - _smoothstep(-aa, aa, d_mt)) * 0.90)

            # Panel central sutil oscuro para contraste limpio dejando brillar las franjas
            d_band = _sd_rounded_box(u, v, 0.50, 0.50, 0.40, 0.29, 0.08)
            col = _blend(col, bg_dark, (1.0 - _smoothstep(-aa, aa, d_band)) * 0.44)

            # Sombra / contorno oscuro del "21"
            d_shadow = _sd_emblem_21(u - 0.020, v - 0.025) - (0.018 + stroke_boost)
            col = _blend(col, shadow, (1.0 - _smoothstep(-aa, aa, d_shadow)) * 0.78)

            # Emblema "21" en blanco puro
            d_text = _sd_emblem_21(u, v) - stroke_boost
            col = _blend(col, white, 1.0 - _smoothstep(-aa, aa, d_text))

            # Borde sutil metálico azul/magenta alrededor del icono
            border_w = 0.022 if size >= 32 else 0.030
            d_border = abs(d_box + border_w * 0.5) - border_w * 0.5
            b_alpha = (1.0 - _smoothstep(-aa, aa, d_border)) * 0.85
            if b_alpha > 0.0:
                mix = _clamp01(u * 0.65 + v * 0.35)
                b_col = (
                    blue[0] * (1.0 - mix) + magenta[0] * mix,
                    blue[1] * (1.0 - mix) + magenta[1] * mix,
                    blue[2] * (1.0 - mix) + magenta[2] * mix,
                    1.0,
                )
                col = _blend(col, b_col, b_alpha)

            # Aplicar máscara exterior del escudo redondeado
            final_a = outer_alpha
            buf[idx] = int(_clamp01(col[0]) * 255.0 + 0.5)
            buf[idx + 1] = int(_clamp01(col[1]) * 255.0 + 0.5)
            buf[idx + 2] = int(_clamp01(col[2]) * 255.0 + 0.5)
            buf[idx + 3] = int(_clamp01(final_a) * 255.0 + 0.5)
            idx += 4

    return bytes(buf)


def _encode_png_rgba(size: int, rgba: bytes) -> bytes:
    """Codifica una imagen RGBA en PNG usando únicamente struct y zlib."""

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    raw_rows = bytearray()
    stride = size * 4
    for y in range(size):
        raw_rows.append(0)  # Filter type 0 (None)
        raw_rows.extend(rgba[y * stride : (y + 1) * stride])

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)  # 8-bit RGBA
    idat = zlib.compress(bytes(raw_rows), level=9)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


def _encode_dib_bgra(size: int, rgba: bytes) -> bytes:
    """Codifica una imagen RGBA en entrada ICO DIB (BITMAPINFOHEADER + BGRA bottom-up + máscara AND)."""
    header_size = 40
    # En ICO, biHeight es el doble de la altura (XOR bitmap + AND mask)
    header = struct.pack(
        "<IIIHHIIIIII",
        header_size,
        size,
        size * 2,
        1,   # biPlanes
        32,  # biBitCount
        0,   # BI_RGB
        0,   # biSizeImage
        0,
        0,
        0,
        0,
    )

    xor_mask = bytearray(size * size * 4)
    stride = size * 4
    out_i = 0
    for y in range(size - 1, -1, -1):
        row = y * stride
        for x in range(size):
            si = row + x * 4
            r, g, b, a = rgba[si], rgba[si + 1], rgba[si + 2], rgba[si + 3]
            xor_mask[out_i] = b
            xor_mask[out_i + 1] = g
            xor_mask[out_i + 2] = r
            xor_mask[out_i + 3] = a
            out_i += 4

    # Máscara AND de 1 bit por píxel, filas alineadas a 4 bytes
    and_row_bytes = ((size + 31) // 32) * 4
    and_mask = bytearray(and_row_bytes * size)
    for out_y, y in enumerate(range(size - 1, -1, -1)):
        row = y * stride
        for x in range(size):
            a = rgba[row + x * 4 + 3]
            if a == 0:
                byte_idx = out_y * and_row_bytes + (x >> 3)
                and_mask[byte_idx] |= 0x80 >> (x & 7)

    return header + bytes(xor_mask) + bytes(and_mask)


def generate_ico(output_path: Path | str, save_preview_png: Path | str | None = None) -> Path:
    """Genera el archivo ICO multirresolución (16, 32, 48 y 256 px)."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    entries: List[Tuple[int, bytes]] = []
    for size in SIZES:
        rgba = _render_icon_rgba(size)
        if size == 256:
            png_bytes = _encode_png_rgba(size, rgba)
            entries.append((size, png_bytes))
            if save_preview_png is not None:
                preview = Path(save_preview_png)
                preview.parent.mkdir(parents=True, exist_ok=True)
                preview.write_bytes(png_bytes)
        else:
            entries.append((size, _encode_dib_bgra(size, rgba)))

    # Cabecera ICONDIR: reserved(0), type(1=ICO), count
    header = struct.pack("<HHH", 0, 1, len(entries))
    dir_entries = bytearray()
    offset = 6 + 16 * len(entries)

    for size, payload in entries:
        dim = 0 if size >= 256 else size
        dir_entries.extend(
            struct.pack(
                "<BBBBHHII",
                dim,            # bWidth (0 => 256)
                dim,            # bHeight (0 => 256)
                0,              # bColorCount
                0,              # bReserved
                1,              # wPlanes
                32,             # wBitCount
                len(payload),   # dwBytesInRes
                offset,         # dwImageOffset
            )
        )
        offset += len(payload)

    out.write_bytes(header + bytes(dir_entries) + b"".join(p for _, p in entries))
    return out


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent
    ico_path = project_root / "assets" / "fix2021.ico"
    generate_ico(ico_path)
    print(f"Icono generado correctamente en: {ico_path}")
