from datetime import datetime

from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivy.clock import Clock
from kivy.logger import Logger
from kivy.properties import StringProperty
from kivy.utils import platform

# Категории в том же виде, в каком они лежат в selected_parts и называются id в KV
CATEGORIES = ("cpu", "gpu", "motherboard", "ram", "storage", "psu", "case", "cooler")

# Каталог возвращает кулеры двумя отдельными типами, но в интерфейсе и в БД сборок
# они живут под одной категорией "cooler".
COOLER_KEYS = {"air_cooler": "cooler", "aio_cooler": "cooler"}


def ui_category(category: str) -> str:
    """Ключ категории для интерфейса сборки: оба типа кулеров сворачиваются в "cooler"."""
    return COOLER_KEYS.get(category, category)

# (ключ в selected_parts, подпись в тексте) - порядок как на экране Build
SHARE_ORDER = (
    ("cpu", "Процессор (CPU)"),
    ("gpu", "Видеокарта (GPU)"),
    ("motherboard", "Материнская плата"),
    ("ram", "Оперативная память (RAM)"),
    ("storage", "Накопитель"),
    ("psu", "Блок питания"),
    ("case", "Корпус"),
    ("cooler", "Охлаждение"),
)

SHARE_TITLE = "Моя сборка ПК"
NBSP = "\u00a0"


# ---------- Текст сборки ----------
def _to_number(value):
    """Цена может прийти числом или строкой вида '12990.00' - приводим к float."""
    if value is None or isinstance(value, bool):
        return None
    try:
        return float(str(value).replace(NBSP, "").replace(" ", "").replace(",", "."))
    except ValueError:
        return None


def _format_price(value) -> str:
    number = _to_number(value)
    if number is None:
        return ""
    return f"{number:,.0f}".replace(",", NBSP) + NBSP + "₽"


def _display_name(item: dict) -> str:
    name = (item.get("name") or "Без названия").strip()
    maker = (item.get("manufacturer") or "").strip()
    if maker and not name.lower().startswith(maker.lower()):
        return f"{maker} {name}"
    return name


def _build_share_text(parts: dict):
    """Готовый текст сборки или None, если ничего не выбрано."""
    lines = []
    total = 0.0
    priced = 0
    chosen = 0
    for key, title in SHARE_ORDER:
        item = parts.get(key)
        if not item:
            continue
        chosen += 1
        line = f"{title}: {_display_name(item)}"
        price = _to_number(item.get("price"))
        if price is not None:
            total += price
            priced += 1
            line += f" — {_format_price(price)}"
        lines.append(line)

    if not chosen:
        return None

    result = ["Сборка ПК — PC Builder", datetime.now().strftime("%d.%m.%Y"), ""] + lines
    if priced:
        total_line = f"Итого: {_format_price(total)}"
        if priced < chosen:
            total_line += " (цена указана не для всех позиций)"
        result += ["", total_line]
    return "\n".join(result)


# ---------- Android: «Поделиться» и Toast ----------
def _share_via_android(text: str, title: str = SHARE_TITLE) -> bool:
    """Системное меню «Поделиться»: заметки, мессенджеры, почта и т.д."""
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
        Logger.exception("PCBuilder: не удалось открыть меню «Поделиться»")
        return False


def _android_toast(text: str) -> bool:
    """Стандартное всплывающее уведомление Android (Toast)."""
    try:
        from android.runnable import run_on_ui_thread
        from jnius import autoclass, cast

        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        Toast = autoclass("android.widget.Toast")
        String = autoclass("java.lang.String")

        @run_on_ui_thread
        def show():
            try:
                Toast.makeText(
                    PythonActivity.mActivity,
                    cast("java.lang.CharSequence", String(text)),
                    Toast.LENGTH_SHORT,
                ).show()
            except Exception:
                Logger.exception("PCBuilder: Toast не показался в UI-потоке")

        show()
        return True
    except Exception:
        Logger.exception("PCBuilder: не удалось показать Toast")
        return False


def _copy_to_clipboard(text: str) -> bool:
    try:
        from kivy.core.clipboard import Clipboard

        Clipboard.copy(text)
        return True
    except Exception:
        Logger.exception("PCBuilder: не удалось скопировать в буфер обмена")
        return False


class BuildScreen(MDScreen):
    selected_parts = {}

    mode = StringProperty("main")
    subtype_parent = StringProperty("")

    # Защита от случайного нажатия: «Очистить» срабатывает со второго нажатия
    CLEAR_CONFIRM_SECONDS = 3
    _clear_armed = False

    def on_category_press(self, category: str):
        if category == "storage":
            self.show_subtypes("storage")
            return

        if category == "cooler":
            self.show_subtypes("cooler")
            return

        MDApp.get_running_app().open_catalog(category)

    def show_subtypes(self, parent: str):
        self.subtype_parent = parent
        self.mode = parent

    def back_to_main(self):
        self.mode = "main"
        self.subtype_parent = ""

    def on_subtype_press(self, subtype: str):
        app = MDApp.get_running_app()

        if subtype in ("sata-ssd", "m2-ssd", "hdd"):
            app.open_catalog("storage", subtype)
        elif subtype == "air-cooler":
            app.open_catalog("cooler", subtype)
        elif subtype == "aio-cooler":
            app.open_catalog("cooler", subtype)

    def set_selected_component(self, category: str, item: dict):
        key = ui_category(category)
        self.selected_parts[key] = item

        label = self.ids.get(f"{key}_selected")
        if label is None:
            return

        name = item.get("name") or "Без названия"
        price = item.get("price")

        label.text = (
            f"{name} · {price} ₽"
            if price is not None
            else name
        )

        self.back_to_main()

    # ---------- Нижняя панель: «Очистить» и «Сохранить» ----------
    def notify(self, text: str):
        """Сообщение для пользователя: на Android - стандартный Toast.

        Если Toast недоступен (запуск на ПК), показываем MDSnackbar, а при его сбое пишем в лог.
        """
        if platform == "android" and _android_toast(text):
            return
        try:
            from kivy.metrics import dp
            from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText

            MDSnackbar(
                MDSnackbarText(text=text),
                y=dp(24),
                pos_hint={"center_x": 0.5},
                size_hint_x=0.6,
                duration=2,
            ).open()
        except Exception:
            Logger.info(f"PCBuilder: {text}")

    def _disarm_clear(self, dt):
        self._clear_armed = False

    def clear_build(self):
        """Очищает выбранные комплектующие (со второго нажатия, чтобы не стереть сборку случайно)."""
        if not self.selected_parts:
            self.notify("Сборка уже пуста")
            return

        if not self._clear_armed:
            self._clear_armed = True
            Clock.schedule_once(self._disarm_clear, self.CLEAR_CONFIRM_SECONDS)
            self.notify("Нажмите «Очистить» ещё раз, чтобы удалить всю сборку")
            return

        self._clear_armed = False
        self.selected_parts.clear()

        for category in CATEGORIES:
            label = self.ids.get(f"{category}_selected")
            if label is not None:
                label.text = "Не выбрано"

        # Overview хранит свою копию выбора и результаты проверки совместимости
        overview = MDApp.get_running_app().root.ids.screen_manager.get_screen("overview")
        if hasattr(overview, "reset_build"):
            overview.reset_build()

        self.back_to_main()
        self.notify("Сборка очищена")

    def save_build(self):
        """Android: системное меню «Поделиться». ПК: копирование в буфер обмена."""
        text = _build_share_text(self.selected_parts)
        if text is None:
            self.notify("Сборка пуста: сначала выберите комплектующие")
            return

        if platform == "android" and _share_via_android(text):
            return  # меню «Поделиться» открыто, отдельное уведомление не нужно

        if _copy_to_clipboard(text):
            self.notify("Сборка скопирована в буфер обмена")
        else:
            self.notify("Не удалось поделиться сборкой")
