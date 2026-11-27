"""Сценарии подбора и оценка комплектующих по их реальным характеристикам."""

from __future__ import annotations

from typing import Any


SCENARIO_ORDER = ("gaming", "workstation", "balanced")

SCENARIOS: dict[str, dict[str, Any]] = {
    "gaming": {
        "title": "Gaming",
        "label": "Для игр",
        "icon": "gamepad-variant-outline",
        "description": (
            "Игровая сборка: максимум производительности видеокарты "
            "в рамках бюджета."
        ),
        "weights": {
            "cpu": 0.17,
            "gpu": 0.64,
            "ram": 0.06,
            "storage": 0.06,
            "psu": 0.03,
            "case": 0.02,
            "cooler": 0.02,
        },
        "improvement_order": ("gpu", "cpu", "ram", "storage"),
        "min_ram_gb": 16,
        "min_storage_gb": 1000,
        "require_gpu": True,
    },
    "workstation": {
        "title": "Workstation",
        "label": "Для работы",
        "icon": "briefcase-outline",
        "description": (
            "Рабочая станция: приоритет процессора, объёма памяти "
            "и быстрого накопителя."
        ),
        "weights": {
            "cpu": 0.42,
            "gpu": 0.14,
            "ram": 0.24,
            "storage": 0.11,
            "psu": 0.04,
            "case": 0.025,
            "cooler": 0.025,
        },
        "improvement_order": ("cpu", "ram", "storage", "gpu"),
        "min_ram_gb": 32,
        "min_storage_gb": 1000,
        "require_gpu": False,
    },
    "balanced": {
        "title": "Balanced",
        "label": "Универсальная",
        "icon": "scale-balance",
        "description": (
            "Универсальная сборка: баланс процессора и видеокарты "
            "для игр и рабочих задач."
        ),
        "weights": {
            "cpu": 0.30,
            "gpu": 0.36,
            "ram": 0.15,
            "storage": 0.10,
            "psu": 0.04,
            "case": 0.025,
            "cooler": 0.025,
        },
        "improvement_order": ("gpu", "cpu", "ram", "storage"),
        "min_ram_gb": 16,
        "min_storage_gb": 1000,
        "require_gpu": True,
    },
}

CATEGORY_LABELS = {
    "cpu": "Процессор",
    "gpu": "Видеокарта",
    "motherboard": "Материнская плата",
    "ram": "Оперативная память",
    "storage": "Накопитель",
    "psu": "Блок питания",
    "case": "Корпус",
    "air_cooler": "Воздушное охлаждение",
    "aio_cooler": "СЖО",
    "cooler": "Охлаждение",
}


def _num(value: Any, default: float = 0.0) -> float:
    """Decimal/None/строка -> float без исключений."""
    if value is None or isinstance(value, bool):
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def ui_category(component_type: str) -> str:
    """Оба типа охладителей в оценке считаются одной категорией."""
    return "cooler" if component_type in ("air_cooler", "aio_cooler") else component_type


def cpu_score(cpu, scenario: str) -> float:
    cores = _num(cpu.cores)
    threads = _num(cpu.threads)
    boost = _num(cpu.boost_clock_ghz)
    base = _num(cpu.base_clock_ghz)
    year = _num(cpu.release_year, 2020.0)
    unlocked = 1.0 if cpu.unlocked else 0.0

    if scenario == "workstation":
        return cores * 4.0 + threads * 3.0 + boost * 8.0 + base * 4.0 + \
            max(year - 2018.0, 0.0) * 3.0 + unlocked * 8.0
    if scenario == "gaming":
        return boost * 18.0 + base * 8.0 + cores * 2.5 + threads * 1.5 + \
            max(year - 2018.0, 0.0) * 4.0 + unlocked * 5.0
    return cores * 3.0 + threads * 2.5 + boost * 14.0 + base * 6.0 + \
        max(year - 2018.0, 0.0) * 3.5 + unlocked * 6.0


def gpu_score(gpu, scenario: str) -> float:
    vram = _num(gpu.vram_gb)
    bandwidth = _num(gpu.memory_bandwidth_gbps)
    tdp = _num(gpu.tdp_watts)
    year = _num(gpu.release_year, 2020.0)
    bus = _num(gpu.memory_bus_bits)

    # В каталоге пропускная способность заполнена не у всех карт.
    # Для остальных оцениваем память по ширине шины и объёму — это
    # реальные характеристики, а не «магическая» константа.
    if bandwidth <= 0:
        bandwidth = bus * 2.0 + vram * 8.0

    if scenario == "gaming":
        return vram * 3.0 + bandwidth * 0.15 + tdp * 0.40 + \
            max(year - 2018.0, 0.0) * 5.0
    if scenario == "workstation":
        return vram * 3.0 + bandwidth * 0.10 + tdp * 0.20 + \
            max(year - 2018.0, 0.0) * 3.0
    return vram * 3.0 + bandwidth * 0.12 + tdp * 0.30 + \
        max(year - 2018.0, 0.0) * 4.0


def ram_score(ram) -> float:
    capacity = _num(ram.capacity_gb)
    speed = _num(ram.speed_mhz)
    modules = _num(ram.modules, 1.0)
    ddr5 = 12.0 if str(ram.type or "").upper() == "DDR5" else 0.0
    return capacity * 2.0 + speed * 0.012 + modules * 5.0 + ddr5


def storage_score(storage) -> float:
    capacity = _num(storage.capacity_gb)
    read = _num(storage.read_speed_mbps)
    write = _num(storage.write_speed_mbps)
    category_bonus = 20.0 if storage.category == "M2_SSD" else 0.0
    protocol_bonus = 10.0 if str(storage.protocol or "").upper() == "NVME" else 0.0
    return capacity * 0.02 + read * 0.002 + write * 0.001 + \
        category_bonus + protocol_bonus


def psu_score(psu) -> float:
    wattage = _num(psu.wattage)
    rating = str(psu.efficiency_rating or "").upper()
    efficiency_bonus = 0.0
    if "TITANIUM" in rating:
        efficiency_bonus = 40.0
    elif "PLATINUM" in rating:
        efficiency_bonus = 30.0
    elif "GOLD" in rating:
        efficiency_bonus = 20.0
    elif "SILVER" in rating:
        efficiency_bonus = 12.0
    elif "BRONZE" in rating:
        efficiency_bonus = 8.0
    modular_bonus = 5.0 if psu.modular == "fully_modular" else 0.0
    return wattage * 0.05 + efficiency_bonus + modular_bonus


def case_score(case) -> float:
    fans = _num(case.included_fans_count)
    max_gpu = _num(case.max_gpu_length_mm)
    max_cooler = _num(case.max_cooler_height_mm)
    radiators = case.radiator_support if isinstance(case.radiator_support, list) else []
    return fans * 5.0 + max_gpu * 0.02 + max_cooler * 0.02 + len(radiators) * 2.0


def cooler_score(cooler, component_type: str) -> float:
    max_tdp = _num(cooler.max_tdp_watts, 150.0)
    if component_type == "aio_cooler":
        radiator = _num(cooler.radiator_size_mm)
        fans = _num(cooler.fan_count)
        return max_tdp * 0.18 + radiator * 0.12 + fans * 3.0
    height = _num(cooler.height_mm)
    fan_size = _num(cooler.fan_size_mm)
    return max_tdp * 0.18 + height * 0.10 + fan_size * 0.08


def motherboard_score(mb) -> float:
    slots = _num(mb.ram_slots)
    max_speed = _num(mb.max_memory_speed_mhz)
    sata = _num(mb.sata_ports)
    pcie_slots = mb.pcie_slots if isinstance(mb.pcie_slots, list) else []
    m2_slots = mb.m2_slots_details if isinstance(mb.m2_slots_details, list) else []
    wifi = 5.0 if mb.wifi else 0.0
    bluetooth = 3.0 if mb.bluetooth else 0.0
    overclock = 5.0 if mb.supports_cpu_overclocking else 0.0
    return slots * 2.0 + max_speed * 0.005 + sata * 0.5 + \
        len(pcie_slots) * 2.0 + len(m2_slots) * 2.0 + wifi + bluetooth + overclock


def component_score(component_type: str, item, scenario: str) -> float:
    if component_type == "cpu":
        return cpu_score(item, scenario)
    if component_type == "gpu":
        return gpu_score(item, scenario)
    if component_type == "motherboard":
        return motherboard_score(item)
    if component_type == "ram":
        return ram_score(item)
    if component_type == "storage":
        return storage_score(item)
    if component_type == "psu":
        return psu_score(item)
    if component_type == "case":
        return case_score(item)
    if component_type in ("air_cooler", "aio_cooler"):
        return cooler_score(item, component_type)
    return 0.0


def build_raw_scores(components: dict[str, Any], scenario: str) -> dict[str, float]:
    """Сырые оценки по категориям для конкретной сборки."""
    scores = {key: 0.0 for key in ("cpu", "gpu", "motherboard", "ram", "storage", "psu", "case", "cooler")}
    for component_type, item in components.items():
        category = ui_category(component_type)
        if category in scores:
            scores[category] = component_score(component_type, item, scenario)
    return scores


def max_scores(catalog: dict[str, list], scenario: str) -> dict[str, float]:
    """Максимум по каждой категории в каталоге — база для шкалы 0..100."""
    result = {key: 1.0 for key in ("cpu", "gpu", "motherboard", "ram", "storage", "psu", "case", "cooler")}
    for component_type, items in catalog.items():
        if not items:
            continue
        category = ui_category(component_type)
        if category not in result:
            continue
        best = max(component_score(component_type, item, scenario) for item in items)
        result[category] = max(result[category], best, 1.0)
    return result


def normalized_scores(
    raw: dict[str, float], maximums: dict[str, float]
) -> dict[str, float]:
    return {
        key: round(min(100.0, raw.get(key, 0.0) / maximums.get(key, 1.0) * 100.0), 1)
        for key in ("cpu", "gpu", "ram", "storage")
    }


def overall_score(
    normalized: dict[str, float],
    scenario: str,
    warning_count: int = 0,
) -> float:
    """Итоговая оценка 0..100 с небольшим штрафом за предупреждения."""
    weights = SCENARIOS[scenario]["weights"]
    total = sum(normalized.get(key, 0.0) * weights.get(key, 0.0)
                for key in ("cpu", "gpu", "ram", "storage"))
    # Предупреждения совместимости не блокируют сборку, но снижают её оценку.
    total -= warning_count * 4.0
    return round(max(0.0, min(100.0, total)), 1)


def scenario_weights(scenario: str) -> dict[str, float]:
    return SCENARIOS[scenario]["weights"]
