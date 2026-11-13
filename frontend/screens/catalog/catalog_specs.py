"""Человекочитаемые названия и порядок характеристик каталога.

Модуль не зависит от Kivy: его можно использовать и в карточках товаров,
и при построении фильтров.
"""

from decimal import Decimal

SPEC_LABELS = {
    # Общие поля
    "name": "Название",
    "manufacturer": "Производитель",
    "price": "Цена",
    "image_path": "Фото",
    "release_year": "Год выпуска",
    "architecture": "Архитектура",
    "type": "Тип",
    "category": "Категория",
    "form_factor": "Форм-фактор",
    "interface": "Интерфейс",
    "protocol": "Протокол",
    "lighting_type": "Подсветка",
    "fan_connector": "Разъём вентилятора",
    "pump_connector": "Разъём помпы",
    "side_panel_type": "Боковая панель",

    # CPU
    "socket": "Сокет",
    "cores": "Ядра",
    "threads": "Потоки",
    "base_clock_ghz": "Базовая частота, ГГц",
    "boost_clock_ghz": "Турбо-частота, ГГц",
    "tdp_watts": "TDP, Вт",
    "memory_type": "Тип памяти",
    "max_memory_gb": "Макс. память, ГБ",
    "memory_channels": "Каналов памяти",
    "memory_max_speed_mhz": "Макс. частота памяти, МГц",
    "integrated_graphics_model": "Встроенная графика",
    "unlocked": "Разблокированный множитель",

    # GPU
    "vram_gb": "Видеопамять, ГБ",
    "pcie_version": "PCIe",
    "length_mm": "Длина, мм",
    "height_mm": "Высота, мм",
    "width_mm": "Ширина, мм",
    "slot_width": "Толщина, слотов",
    "power_connector": "Разъём питания",
    "recommended_psu_watts": "Рекомендуемый БП, Вт",
    "series": "Серия",
    "chip_name": "Чип",
    "memory_bus_bits": "Шина памяти, бит",
    "memory_bandwidth_gbps": "Пропускная способность, ГБ/с",
    "display_outputs": "Видеовыходы",

    # Motherboard
    "chipset": "Чипсет",
    "ram_type": "Тип памяти",
    "ram_slots": "Слотов RAM",
    "max_ram_gb": "Макс. RAM, ГБ",
    "max_memory_speed_mhz": "Макс. частота памяти, МГц",
    "sata_ports": "Портов SATA",
    "wifi": "Wi-Fi",
    "bluetooth": "Bluetooth",
    "supported_cpu_architectures": "Архитектуры CPU",
    "bios_flashback": "BIOS Flashback",
    "supported_storage_form_factors": "Форм-факторы накопителей",
    "pcie_slots": "Слоты PCIe",
    "m2_slots_details": "Слоты M.2",
    "usb_ports": "USB-порты",
    "front_panel_headers": "Разъёмы передней панели",
    "rgb_headers": "RGB-разъёмы",
    "supports_cpu_overclocking": "Разгон CPU",
    "fan_headers": "Разъёмы вентиляторов",
    "pump_headers": "Разъёмы помпы",

    # RAM
    "modules": "Модулей",
    "capacity_gb": "Объём, ГБ",
    "speed_mhz": "Частота, МГц",
    "timings": "Тайминги",
    "memory_profiles": "Профили памяти",

    # Storage
    "size": "Типоразмер",
    "read_speed_mbps": "Чтение, МБ/с",
    "write_speed_mbps": "Запись, МБ/с",
    "pcie_generation": "Поколение PCIe",
    "m2_key": "Ключ M.2",
    "pcie_lanes": "Линий PCIe",
    "rpm": "Скорость вращения, об/мин",
    "dram": "DRAM-кэш",
    "endurance_tbw": "Ресурс, TBW",

    # PSU
    "wattage": "Мощность, Вт",
    "efficiency_rating": "Сертификат эффективности",
    "modular": "Модульность",
    "cpu_power_connectors": "Разъёмы питания CPU",
    "gpu_power_connectors": "Разъёмы питания GPU",
    "atx_version": "Версия ATX",
    "sata_power_connectors": "Разъёмы питания SATA",

    # Case
    "supported_form_factors": "Форм-факторы плат",
    "max_gpu_length_mm": "Макс. длина GPU, мм",
    "max_cooler_height_mm": "Макс. высота кулера, мм",
    "max_psu_length_mm": "Макс. длина БП, мм",
    "psu_form_factor": "Форм-фактор БП",
    "supported_fans": "Поддерживаемые вентиляторы",
    "radiator_support": "Поддержка радиаторов",
    "drive_bays": "Отсеки для накопителей",
    "included_fans_count": "Вентиляторов в комплекте",
    "front_ports": "Порты на передней панели",

    # Coolers
    "supported_sockets": "Поддерживаемые сокеты",
    "max_tdp_watts": "Макс. TDP, Вт",
    "fan_size_mm": "Размер вентилятора, мм",
    "radiator_size_mm": "Размер радиатора, мм",
    "fan_count": "Количество вентиляторов",

    # Вложенные ключи JSON
    "slot": "Слот",
    "version": "Версия",
    "lanes": "Линии",
    "quantity": "Количество",
    "profile": "Профиль",
    "voltage_v": "Напряжение, В",
    "rear": "Сзади",
    "internal_headers": "Внутренние разъёмы",
    "front_headers": "Передние разъёмы",
    "usb_type_a": "USB Type-A",
    "usb_type_c": "USB Type-C",
    "usb_2_0": "USB 2.0",
    "usb_3_2_gen_1": "USB 3.2 Gen 1",
    "usb_3_2_gen_2": "USB 3.2 Gen 2",
    "usb_3_2_gen_2x2_type_c": "USB 3.2 Gen 2x2 Type-C",
    "usb_5gbps": "USB 5 Гбит/с",
    "usb_5gbps_type_a": "USB 5 Гбит/с Type-A",
    "usb_10gbps_type_a": "USB 10 Гбит/с Type-A",
    "usb_10gbps_type_c": "USB 10 Гбит/с Type-C",
    "usb_20gbps_type_c": "USB 20 Гбит/с Type-C",
    "usb_40gbps_type_c": "USB 40 Гбит/с Type-C",
    "audio": "Аудио",
    "system_panel": "Системная панель",
    "argb_5v": "ARGB 5V",
    "rgb_12v": "RGB 12V",
    "cpu_fan": "CPU Fan",
    "cpu_opt": "CPU Opt",
    "chassis_fan": "Chassis Fan",
    "system_fan": "System Fan",
    "pump_fan": "Pump Fan",
    "aio_pump": "AIO Pump",
    "cpu_water_cooling": "CPU Water Cooling",
    "system_fan_pump_combo": "System Fan / Pump Combo",
    "cpu_pump_combo": "CPU Pump Combo",
    "pump_combo_header": "Pump Combo Header",
    "key": "Ключ",
}

VALUE_LABELS = {
    "M2_SSD": "M.2 SSD",
    "SATA_SSD": "SATA SSD",
    "HDD": "HDD",
    "fully_modular": "Полностью модульный",
    "semi_modular": "Частично модульный",
    "non_modular": "Немодульный",
    "EXPO_or_XMP": "EXPO / XMP",
    "Intel_XMP_3_0": "Intel XMP 3.0",
    "AMD_EXPO": "AMD EXPO",
    "EXPO": "AMD EXPO",
    "XMP": "Intel XMP",
}

# Порядок характеристик в карточке. Поля, которых нет в списке,
# добавляются в конец автоматически, поэтому новые колонки не потеряются.
SPEC_ORDER = {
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
        "recommended_psu_watts", "display_outputs", "release_year",
    ],
    "motherboard": [
        "socket", "chipset", "form_factor", "ram_type", "ram_slots",
        "max_ram_gb", "max_memory_speed_mhz", "sata_ports", "wifi",
        "bluetooth", "supported_cpu_architectures", "bios_flashback",
        "supported_storage_form_factors", "pcie_slots", "m2_slots_details",
        "usb_ports", "front_panel_headers", "rgb_headers",
        "supports_cpu_overclocking", "fan_headers", "pump_headers",
    ],
    "ram": [
        "type", "modules", "capacity_gb", "speed_mhz", "timings",
        "memory_profiles",
    ],
    "storage": [
        "category", "type", "form_factor", "size", "interface", "protocol",
        "capacity_gb", "read_speed_mbps", "write_speed_mbps", "pcie_generation",
        "m2_key", "pcie_lanes", "rpm", "dram", "endurance_tbw",
    ],
    "psu": [
        "wattage", "efficiency_rating", "modular", "form_factor", "atx_version",
        "length_mm", "cpu_power_connectors", "gpu_power_connectors",
        "sata_power_connectors",
    ],
    "case": [
        "supported_form_factors", "max_gpu_length_mm", "max_cooler_height_mm",
        "max_psu_length_mm", "psu_form_factor", "supported_fans",
        "radiator_support", "drive_bays", "included_fans_count", "front_ports",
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

# Поля, которые уже показаны в шапке карточки или не являются характеристикой.
EXCLUDED_FIELDS = {"id", "name", "manufacturer", "price", "image_path"}


def humanize_key(key: str) -> str:
    return SPEC_LABELS.get(key, key.replace("_", " ").strip().capitalize())


def format_value(value) -> str:
    if value is None:
        return "—"
    if isinstance(value, bool):
        return "Да" if value else "Нет"
    if isinstance(value, (float, Decimal)):
        return f"{float(value):g}"
    if isinstance(value, list):
        if not value:
            return "—"
        return ", ".join(format_value(item) for item in value)
    if isinstance(value, dict):
        if not value:
            return "—"
        return "; ".join(
            f"{humanize_key(key)}: {format_value(item)}"
            for key, item in value.items()
        )
    text = str(value)
    return VALUE_LABELS.get(text, text)


def specs_for_item(item: dict, category: str) -> list[tuple[str, str]]:
    """Возвращает список (подпись, значение) для всех заполненных характеристик."""
    order = SPEC_ORDER.get(category, [])
    seen = set()
    specs = []

    for field in order:
        seen.add(field)
        value = item.get(field)
        if value is None or value == "" or value == [] or value == {}:
            continue
        specs.append((humanize_key(field), format_value(value)))

    for field, value in item.items():
        if field in seen or field in EXCLUDED_FIELDS:
            continue
        if value is None or value == "" or value == [] or value == {}:
            continue
        specs.append((humanize_key(field), format_value(value)))

    return specs
