"""Приведение ORM-объектов каталога к JSON-виду для API подбора."""

from __future__ import annotations

from decimal import Decimal
from typing import Any


SPEC_FIELDS: dict[str, list[str]] = {
    "cpu": [
        "socket", "cores", "threads", "base_clock_ghz", "boost_clock_ghz",
        "tdp_watts", "memory_type", "max_memory_gb", "memory_channels",
        "memory_max_speed_mhz", "architecture", "release_year",
        "integrated_graphics_model", "unlocked",
    ],
    "gpu": [
        "chip_name", "series", "vram_gb", "memory_type", "memory_bus_bits",
        "memory_bandwidth_gbps", "pcie_version", "length_mm", "height_mm",
        "width_mm", "slot_width", "tdp_watts", "power_connector",
        "recommended_psu_watts", "release_year",
    ],
    "motherboard": [
        "socket", "chipset", "form_factor", "ram_type", "ram_slots",
        "max_ram_gb", "max_memory_speed_mhz", "sata_ports", "wifi",
        "bluetooth", "supported_cpu_architectures",
        "supports_cpu_overclocking",
    ],
    "ram": [
        "type", "modules", "capacity_gb", "speed_mhz", "timings",
    ],
    "storage": [
        "category", "type", "form_factor", "size", "interface", "protocol",
        "capacity_gb", "read_speed_mbps", "write_speed_mbps", "pcie_generation",
        "dram", "endurance_tbw",
    ],
    "psu": [
        "wattage", "efficiency_rating", "modular", "form_factor", "atx_version",
        "length_mm",
    ],
    "case": [
        "supported_form_factors", "max_gpu_length_mm", "max_cooler_height_mm",
        "max_psu_length_mm", "psu_form_factor", "included_fans_count",
        "side_panel_type",
    ],
    "air_cooler": [
        "supported_sockets", "height_mm", "max_tdp_watts", "fan_size_mm",
        "fan_connector", "lighting_type",
    ],
    "aio_cooler": [
        "supported_sockets", "radiator_size_mm", "fan_count", "fan_size_mm",
        "fan_connector", "pump_connector", "lighting_type", "max_tdp_watts",
    ],
}


def _normalize(value: Any) -> Any:
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, dict):
        return {key: _normalize(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_normalize(item) for item in value]
    return value


def component_price(item) -> float | None:
    price = getattr(item, "price", None)
    if price is None:
        return None
    return float(price)


def total_price(components: dict[str, Any]) -> float:
    total = 0.0
    for item in components.values():
        price = component_price(item)
        if price is not None:
            total += price
    return round(total, 2)


def serialize_component(component_type: str, item) -> dict[str, Any]:
    specs = {}
    for field in SPEC_FIELDS.get(component_type, []):
        value = getattr(item, field, None)
        if value is None or value == "" or value == [] or value == {}:
            continue
        specs[field] = _normalize(value)

    return {
        "component_type": component_type,
        "component_id": getattr(item, "id", None),
        "name": getattr(item, "name", None) or "Без названия",
        "manufacturer": getattr(item, "manufacturer", None),
        "price": component_price(item),
        "image_path": getattr(item, "image_path", None),
        "specs": specs,
    }


def serialize_components(components: dict[str, Any]) -> list[dict[str, Any]]:
    order = (
        "cpu", "gpu", "motherboard", "ram", "storage",
        "psu", "case", "air_cooler", "aio_cooler",
    )
    result = []
    for component_type in order:
        item = components.get(component_type)
        if item is not None:
            result.append(serialize_component(component_type, item))
    return result


def components_map(components: list[dict[str, Any]]) -> dict[str, int]:
    """Список компонентов ответа -> {тип: id} для повторных запросов."""
    result: dict[str, int] = {}
    for component in components:
        component_type = component.get("component_type")
        component_id = component.get("component_id")
        if component_type and component_id is not None:
            result[component_type] = int(component_id)
    return result
