"""Detección de topología de CPU (Intel y AMD) mediante Win32 API y Registro.

Usa exclusivamente la librería estándar de Python:
- ctypes para invocar kernel32.GetLogicalProcessorInformationEx (RelationProcessorCore)
- winreg para leer HKLM\\HARDWARE\\DESCRIPTION\\System\\CentralProcessor\\0\\ProcessorNameString
"""

from __future__ import annotations

import ctypes
from ctypes import wintypes
from dataclasses import dataclass, field
import sys
from typing import Iterable, List, Optional, Sequence, Tuple

RELATION_PROCESSOR_CORE = 0
ERROR_INSUFFICIENT_BUFFER = 122
GROUP0_MASK_LIMIT = (1 << 64) - 1


class _GROUP_AFFINITY(ctypes.Structure):
    _fields_ = [
        ("Mask", ctypes.c_size_t),
        ("Group", wintypes.WORD),
        ("Reserved", wintypes.WORD * 3),
    ]


class _PROCESSOR_RELATIONSHIP(ctypes.Structure):
    _fields_ = [
        ("Flags", wintypes.BYTE),
        ("EfficiencyClass", wintypes.BYTE),
        ("Reserved", wintypes.BYTE * 20),
        ("GroupCount", wintypes.WORD),
        ("GroupMask", _GROUP_AFFINITY * 1),
    ]


class _SYSTEM_LOGICAL_PROCESSOR_INFORMATION_EX_HEADER(ctypes.Structure):
    _fields_ = [
        ("Relationship", wintypes.DWORD),
        ("Size", wintypes.DWORD),
    ]


class _SYSTEM_LOGICAL_PROCESSOR_INFORMATION_EX_CORE(ctypes.Structure):
    _fields_ = [
        ("Relationship", wintypes.DWORD),
        ("Size", wintypes.DWORD),
        ("Processor", _PROCESSOR_RELATIONSHIP),
    ]


_GROUP_MASK_ARRAY_OFFSET = _SYSTEM_LOGICAL_PROCESSOR_INFORMATION_EX_CORE.Processor.offset + _PROCESSOR_RELATIONSHIP.GroupMask.offset


@dataclass
class CoreInfo:
    """Información de un núcleo físico devuelta por RelationProcessorCore."""

    core_index: int
    efficiency_class: int
    group: int
    mask: int
    thread_indices: List[int]
    is_smt: bool
    is_high_perf: bool


@dataclass
class CPUInfo:
    """Resumen de la CPU y máscara de afinidad recomendada (grupo 0, 64 bits)."""

    model_name: str
    vendor: str
    total_cores: int
    total_threads: int
    group0_threads: int
    high_perf_cores: int
    high_perf_threads: int
    efficiency_classes: List[int]
    highest_efficiency_class: int
    is_hybrid: bool
    recommended_mask: int
    recommended_mask_hex: str
    cores: List[CoreInfo] = field(default_factory=list)
    has_multiple_groups: bool = False
    detection_source: str = "GetLogicalProcessorInformationEx"
    error: Optional[str] = None


def format_affinity_mask(mask: int) -> str:
    """Limita una máscara a 64 bits (grupo 0) y la formatea como 0xXXXXXXXXXXXXXXXX."""
    clamped = int(mask) & GROUP0_MASK_LIMIT
    return f"0x{clamped:016X}"


def threads_from_mask(mask: int) -> List[int]:
    """Devuelve los índices de hilos lógicos (0..63) activos en una máscara."""
    clamped = int(mask) & GROUP0_MASK_LIMIT
    return [bit for bit in range(64) if (clamped >> bit) & 1]


def mask_from_threads(threads: Iterable[int]) -> int:
    """Construye una máscara de 64 bits (grupo 0) a partir de índices de hilo."""
    mask = 0
    for t in threads:
        idx = int(t)
        if 0 <= idx < 64:
            mask |= 1 << idx
    return mask & GROUP0_MASK_LIMIT


def detect_vendor(model_name: str, registry_vendor: str = "") -> str:
    """Identifica el fabricante principal ('Intel', 'AMD' u otro)."""
    combined = f"{model_name} {registry_vendor}".lower()
    if "intel" in combined or "genuineintel" in combined:
        return "Intel"
    if "amd" in combined or "ryzen" in combined or "authenticamd" in combined:
        return "AMD"
    if model_name.strip():
        return model_name.strip().split()[0]
    return "Desconocido"


def read_processor_name_from_registry() -> Tuple[str, str]:
    """Lee ProcessorNameString y VendorIdentifier desde el registro de Windows."""
    if sys.platform != "win32":
        return ("Procesador desconocido", "")
    import winreg

    key_path = r"HARDWARE\DESCRIPTION\System\CentralProcessor\0"
    model_name = ""
    vendor_id = ""
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path, 0, winreg.KEY_READ) as key:
            try:
                value, _ = winreg.QueryValueEx(key, "ProcessorNameString")
                model_name = " ".join(str(value).strip().split())
            except OSError:
                pass
            try:
                value, _ = winreg.QueryValueEx(key, "VendorIdentifier")
                vendor_id = str(value).strip()
            except OSError:
                pass
    except OSError:
        pass
    return (model_name or "Procesador desconocido", vendor_id)


def analyze_cores(
    raw_cores: Sequence[Tuple[int, Sequence[Tuple[int, int]]]],
    model_name: str,
    registry_vendor: str = "",
    detection_source: str = "GetLogicalProcessorInformationEx",
) -> CPUInfo:
    """Analiza la lista de núcleos físicos y calcula la máscara óptima del grupo 0.

    Parámetros:
        raw_cores: secuencia de (efficiency_class, [(group, mask), ...]) por núcleo físico.
        model_name: nombre comercial del procesador (ProcessorNameString).
    """
    vendor = detect_vendor(model_name, registry_vendor)
    if not raw_cores:
        return CPUInfo(
            model_name=model_name,
            vendor=vendor,
            total_cores=0,
            total_threads=0,
            group0_threads=0,
            high_perf_cores=0,
            high_perf_threads=0,
            efficiency_classes=[],
            highest_efficiency_class=0,
            is_hybrid=False,
            recommended_mask=0,
            recommended_mask_hex=format_affinity_mask(0),
            cores=[],
            has_multiple_groups=False,
            detection_source=detection_source,
            error="No se detectaron núcleos mediante GetLogicalProcessorInformationEx.",
        )

    eff_classes = sorted({int(ec) for ec, _ in raw_cores})
    highest_eff = eff_classes[-1]
    is_hybrid = len(eff_classes) > 1

    cores: List[CoreInfo] = []
    total_threads = 0
    group0_mask_all = 0
    group0_mask_hp = 0
    high_perf_cores = 0
    high_perf_threads = 0
    has_multiple_groups = False

    for core_idx, (ec, group_masks) in enumerate(raw_cores):
        ec_int = int(ec)
        is_hp = ec_int == highest_eff
        core_threads_total = 0
        core_g0_mask = 0
        first_group = 0

        for gm_idx, (group, mask) in enumerate(group_masks):
            group_int = int(group)
            mask_int = int(mask)
            if gm_idx == 0:
                first_group = group_int
            if group_int != 0:
                has_multiple_groups = True
            bit_count = mask_int.bit_count()
            core_threads_total += bit_count
            if group_int == 0:
                clamped = mask_int & GROUP0_MASK_LIMIT
                core_g0_mask |= clamped
                group0_mask_all |= clamped
                if is_hp:
                    group0_mask_hp |= clamped

        total_threads += core_threads_total
        if is_hp:
            high_perf_cores += 1
            high_perf_threads += core_threads_total

        cores.append(
            CoreInfo(
                core_index=core_idx,
                efficiency_class=ec_int,
                group=first_group,
                mask=core_g0_mask,
                thread_indices=threads_from_mask(core_g0_mask),
                is_smt=core_threads_total > 1,
                is_high_perf=is_hp,
            )
        )

    # Si es híbrida, solo los hilos del EfficiencyClass más alto (grupo 0).
    # Si no es híbrida, todos los hilos lógicos disponibles del grupo 0.
    recommended_mask = (group0_mask_hp if is_hybrid else group0_mask_all) & GROUP0_MASK_LIMIT

    return CPUInfo(
        model_name=model_name,
        vendor=vendor,
        total_cores=len(raw_cores),
        total_threads=total_threads,
        group0_threads=group0_mask_all.bit_count(),
        high_perf_cores=high_perf_cores,
        high_perf_threads=high_perf_threads,
        efficiency_classes=eff_classes,
        highest_efficiency_class=highest_eff,
        is_hybrid=is_hybrid,
        recommended_mask=recommended_mask,
        recommended_mask_hex=format_affinity_mask(recommended_mask),
        cores=cores,
        has_multiple_groups=has_multiple_groups,
        detection_source=detection_source,
        error=None,
    )


def _query_raw_cores_win32() -> List[Tuple[int, List[Tuple[int, int]]]]:
    """Consulta GetLogicalProcessorInformationEx(RelationProcessorCore) en Windows."""
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    func = kernel32.GetLogicalProcessorInformationEx
    func.argtypes = [wintypes.DWORD, ctypes.c_void_p, ctypes.POINTER(wintypes.DWORD)]
    func.restype = wintypes.BOOL

    buf_len = wintypes.DWORD(0)
    ok = func(RELATION_PROCESSOR_CORE, None, ctypes.byref(buf_len))
    if not ok:
        err = ctypes.get_last_error()
        if err != ERROR_INSUFFICIENT_BUFFER or buf_len.value == 0:
            raise OSError(err, "Fallo al consultar tamaño de GetLogicalProcessorInformationEx.")

    buffer = ctypes.create_string_buffer(buf_len.value)
    ok = func(RELATION_PROCESSOR_CORE, buffer, ctypes.byref(buf_len))
    if not ok:
        err = ctypes.get_last_error()
        raise OSError(err, "Fallo al ejecutar GetLogicalProcessorInformationEx.")

    raw_bytes = buffer.raw[: buf_len.value]
    base_addr = ctypes.addressof(buffer)
    offset = 0
    raw_cores: List[Tuple[int, List[Tuple[int, int]]]] = []
    gm_size = ctypes.sizeof(_GROUP_AFFINITY)

    while offset + ctypes.sizeof(_SYSTEM_LOGICAL_PROCESSOR_INFORMATION_EX_HEADER) <= len(raw_bytes):
        header = _SYSTEM_LOGICAL_PROCESSOR_INFORMATION_EX_HEADER.from_address(base_addr + offset)
        if header.Size == 0 or offset + header.Size > len(raw_bytes):
            break
        if header.Relationship == RELATION_PROCESSOR_CORE:
            entry = _SYSTEM_LOGICAL_PROCESSOR_INFORMATION_EX_CORE.from_address(base_addr + offset)
            eff_class = int(entry.Processor.EfficiencyClass)
            group_count = int(entry.Processor.GroupCount)
            group_masks: List[Tuple[int, int]] = []
            for i in range(group_count):
                gm_offset = offset + _GROUP_MASK_ARRAY_OFFSET + i * gm_size
                if gm_offset + gm_size <= offset + header.Size:
                    gm = _GROUP_AFFINITY.from_address(base_addr + gm_offset)
                    group_masks.append((int(gm.Group), int(gm.Mask)))
            raw_cores.append((eff_class, group_masks))
        offset += header.Size

    return raw_cores


def detect_cpu() -> CPUInfo:
    """Detecta la CPU actual usando Win32 API y Registro de Windows."""
    model_name, vendor_id = read_processor_name_from_registry()
    if sys.platform != "win32":
        return CPUInfo(
            model_name=model_name,
            vendor=detect_vendor(model_name, vendor_id),
            total_cores=0,
            total_threads=0,
            group0_threads=0,
            high_perf_cores=0,
            high_perf_threads=0,
            efficiency_classes=[],
            highest_efficiency_class=0,
            is_hybrid=False,
            recommended_mask=0,
            recommended_mask_hex=format_affinity_mask(0),
            error="Esta detección requiere Windows (GetLogicalProcessorInformationEx).",
        )

    try:
        raw_cores = _query_raw_cores_win32()
    except OSError as exc:
        return CPUInfo(
            model_name=model_name,
            vendor=detect_vendor(model_name, vendor_id),
            total_cores=0,
            total_threads=0,
            group0_threads=0,
            high_perf_cores=0,
            high_perf_threads=0,
            efficiency_classes=[],
            highest_efficiency_class=0,
            is_hybrid=False,
            recommended_mask=0,
            recommended_mask_hex=format_affinity_mask(0),
            error=str(exc),
        )

    return analyze_cores(
        raw_cores=raw_cores,
        model_name=model_name,
        registry_vendor=vendor_id,
        detection_source="GetLogicalProcessorInformationEx + Registro de Windows",
    )
