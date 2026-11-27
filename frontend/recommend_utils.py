"""Общие помощники экранов подбора: форматирование и подписи."""

from kivy.metrics import dp

STATUS_COLORS = {
    "compatible": [0.20, 0.70, 0.30, 1],
    "warning": [0.95, 0.75, 0.05, 1],
    "incompatible": [0.85, 0.20, 0.20, 1],
    "unknown": [0.60, 0.60, 0.60, 1],
}

STATUS_ICONS = {
    "compatible": "check-circle-outline",
    "warning": "alert-outline",
    "incompatible": "alert-circle-outline",
    "unknown": "help-circle-outline",
}

STATUS_TEXT = {
    "compatible": "Совместимо",
    "warning": "Есть замечания",
    "incompatible": "Несовместимо",
    "unknown": "Не проверено",
}

SCENARIO_ICONS = {
    "gaming": "gamepad-variant-outline",
    "workstation": "briefcase-outline",
    "balanced": "scale-balance",
}

COMPONENT_TITLES = {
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

COMPONENT_ICONS = {
    "cpu": "cpu-64-bit",
    "gpu": "expansion-card",
    "motherboard": "developer-board",
    "ram": "memory",
    "storage": "harddisk",
    "psu": "lightning-bolt",
    "case": "desktop-tower-monitor",
    "air_cooler": "fan",
    "aio_cooler": "fan",
    "cooler": "fan",
}


def safe_float(value, default: float = 0.0) -> float:
    if value is None or isinstance(value, bool):
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def format_price(value) -> str:
    if value is None:
        return "—"
    return f"{safe_float(value):,.0f}".replace(",", " ") + " ₽"


def format_number(value, suffix: str = "") -> str:
    if value is None:
        return "—"
    number = safe_float(value)
    text = f"{number:g}"
    return f"{text} {suffix}".strip()


def component_title(component_type: str) -> str:
    return COMPONENT_TITLES.get(component_type, component_type or "Комплектующее")


def component_icon(component_type: str) -> str:
    return COMPONENT_ICONS.get(component_type, "chip")


def scenario_icon(scenario: str) -> str:
    return SCENARIO_ICONS.get(scenario, "tune-variant")


def status_value(status) -> str:
    if hasattr(status, "value"):
        status = status.value
    return status or "unknown"


def status_text(status) -> str:
    return STATUS_TEXT.get(status_value(status), "Не проверено")


def status_color(status):
    return STATUS_COLORS.get(status_value(status), STATUS_COLORS["unknown"])


def status_icon(status) -> str:
    return STATUS_ICONS.get(status_value(status), STATUS_ICONS["unknown"])


def compatibility_messages(build: dict) -> list[str]:
    compatibility = build.get("compatibility") or {}
    seen = set()
    messages = []
    for item in compatibility.get("results") or []:
        message = item.get("message")
        if message and message not in seen:
            seen.add(message)
            messages.append(message)
    return messages


def build_components_map(build: dict) -> dict[str, int]:
    result = {}
    for component in build.get("components") or []:
        component_type = component.get("component_type")
        component_id = component.get("component_id")
        if component_type and component_id is not None:
            result[component_type] = int(component_id)
    return result


def build_for_constructor(build: dict) -> dict:
    """Сборка в формате, который ожидает существующий экран Build."""
    components = []
    for component in build.get("components") or []:
        component_type = component.get("component_type")
        component_id = component.get("component_id")
        if not component_type or component_id is None:
            continue
        components.append({
            "component_type": component_type,
            "component_id": component_id,
            "name": component.get("name"),
            "manufacturer": component.get("manufacturer"),
            "price": component.get("price"),
            "image_path": component.get("image_path"),
        })
    return {
        "id": None,
        "name": build.get("title") or "Подобранная сборка",
        "description": build.get("description"),
        "components": components,
    }


def show_snackbar(text: str, duration: int = 2):
    try:
        from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText

        MDSnackbar(
            MDSnackbarText(text=text),
            y=dp(24),
            pos_hint={"center_x": 0.5},
            size_hint_x=0.9,
            duration=duration,
        ).open()
    except Exception:
        print(text)


def bullet_text(items: list[str], empty: str = "Нет") -> str:
    if not items:
        return empty
    return "\n".join(f"• {item}" for item in items)


def performance_rows(performance: dict) -> list[tuple[str, float]]:
    labels = (
        ("cpu", "Процессор"),
        ("gpu", "Видеокарта"),
        ("ram", "Память"),
        ("storage", "Накопитель"),
        ("overall", "Общая оценка"),
    )
    return [
        (label, safe_float((performance or {}).get(key)))
        for key, label in labels
    ]


def spec_value(component: dict, key: str, default="—"):
    specs = component.get("specs") or {}
    value = specs.get(key)
    if value is None:
        return default
    if isinstance(value, list):
        return ", ".join(str(item) for item in value)
    if isinstance(value, dict):
        return "; ".join(f"{k}: {v}" for k, v in value.items())
    return value
