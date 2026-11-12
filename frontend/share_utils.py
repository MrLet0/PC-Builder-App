"""Текст сборки и отправка его через системное меню Android «Поделиться».

Через это меню сборку можно сохранить в заметки (Google Keep, Samsung Notes,
Заметки Xiaomi и т.д.), отправить в любой мессенджер, на почту и так далее.
На компьютере (где меню нет) текст копируется в буфер обмена.
"""
from datetime import datetime

# (ключ в BuildScreen.selected_parts, подпись в тексте) - порядок как на экране Build
SHARE_ORDER = [
    ("cpu", "Процессор (CPU)"),
    ("gpu", "Видеокарта (GPU)"),
    ("motherboard", "Материнская плата"),
    ("ram", "Оперативная память (RAM)"),
    ("storage", "Накопитель"),
    ("psu", "Блок питания"),
    ("case", "Корпус"),
    ("cooler", "Охлаждение"),
]

NBSP = "\u00a0"


def to_number(value):
    """Цена может прийти числом или строкой вида '12990.00' - приводим к float."""
    if value is None or isinstance(value, bool):
        return None
    try:
        return float(str(value).replace(NBSP, "").replace(" ", "").replace(",", "."))
    except ValueError:
        return None


def format_price(value) -> str:
    number = to_number(value)
    if number is None:
        return ""
    return f"{number:,.0f}".replace(",", NBSP) + NBSP + "₽"


def display_name(item: dict) -> str:
    name = (item.get("name") or "Без названия").strip()
    maker = (item.get("manufacturer") or "").strip()
    if maker and not name.lower().startswith(maker.lower()):
        return f"{maker} {name}"
    return name


def build_share_text(parts: dict, now: datetime | None = None) -> str | None:
    """Возвращает готовый текст сборки или None, если ничего не выбрано."""
    lines = []
    total = 0.0
    priced = 0
    chosen = 0
    for key, title in SHARE_ORDER:
        item = parts.get(key)
        if not item:
            continue
        chosen += 1
        line = f"{title}: {display_name(item)}"
        price = to_number(item.get("price"))
        if price is not None:
            total += price
            priced += 1
            line += f" — {format_price(price)}"
        lines.append(line)

    if not chosen:
        return None

    moment = now or datetime.now()
    result = ["Сборка ПК — PC Builder", moment.strftime("%d.%m.%Y"), ""] + lines
    if priced:
        total_line = f"Итого: {format_price(total)}"
        if priced < chosen:
            total_line += " (цена указана не для всех позиций)"
        result += ["", total_line]
    return "\n".join(result)


def share_via_android(text: str, title: str = "Моя сборка ПК") -> bool:
    """Открывает системное меню «Поделиться». False - если это не Android или что-то пошло не так."""
    try:
        from jnius import autoclass, cast

        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        Intent = autoclass("android.content.Intent")
        String = autoclass("java.lang.String")
        char_sequence = "java.lang.CharSequence"

        intent = Intent()
        intent.setAction(Intent.ACTION_SEND)
        intent.setType("text/plain")
        intent.putExtra(Intent.EXTRA_SUBJECT, cast(char_sequence, String(title)))
        intent.putExtra(Intent.EXTRA_TEXT, cast(char_sequence, String(text)))
        chooser = Intent.createChooser(intent, cast(char_sequence, String(title)))
        PythonActivity.mActivity.startActivity(chooser)
        return True
    except Exception:
        return False


def copy_to_clipboard(text: str) -> bool:
    try:
        from kivy.core.clipboard import Clipboard

        Clipboard.copy(text)
        return True
    except Exception:
        return False


def share_text(text: str, title: str = "Моя сборка ПК") -> str:
    """'android' - открыто меню «Поделиться»; 'clipboard' - текст скопирован; 'failed' - не вышло."""
    try:
        from kivy.utils import platform
    except Exception:
        platform = ""

    if platform == "android":
        if share_via_android(text, title):
            return "android"
    return "clipboard" if copy_to_clipboard(text) else "failed"
