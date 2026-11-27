from datetime import datetime
import requests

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

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.selected_parts = {}
        # UI-ключ -> тип комплектующего в API. Нужен для кулеров: в интерфейсе
        # это один ключ "cooler", а в API — air_cooler или aio_cooler.
        self.selected_types = {}
        self.current_build_id = None
        self.current_build_name = ""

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

    def _update_selected_label(self, key: str, item: dict):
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

    def set_selected_component(self, category: str, item: dict):
        key = ui_category(category)
        self.selected_parts[key] = item
        self.selected_types[key] = category
        self._update_selected_label(key, item)
        self.back_to_main()

    # ---------- Загрузка сохранённой сборки ----------
    def load_build(self, build: dict):
        """Заполняет экран сборки данными из аккаунта."""
        self.selected_parts.clear()
        self.selected_types.clear()

        for component in build.get("components") or []:
            component_type = component.get("component_type")
            component_id = component.get("component_id")
            if not component_type or component_id is None:
                continue

            key = ui_category(component_type)
            item = {
                "id": component_id,
                "name": component.get("name") or "Без названия",
                "manufacturer": component.get("manufacturer"),
                "price": component.get("price"),
                "image_path": component.get("image_path"),
            }
            self.selected_parts[key] = item
            self.selected_types[key] = component_type
            self._update_selected_label(key, item)

        self.current_build_id = build.get("id")
        self.current_build_name = build.get("name") or ""
        if "build_name_field" in self.ids:
            self.ids.build_name_field.text = self.current_build_name

        self.back_to_main()
        self._sync_overview()
        self.notify(f"Сборка «{self.current_build_name or 'Без названия'}» загружена")

    def _sync_overview(self):
        """Переносит выбранные комплектующие в Overview для проверки."""
        if self.manager is None:
            return
        overview = self.manager.get_screen("overview")
        if overview is None:
            return

        # Сбрасываем статусы прошлой сборки, чтобы не показывать устаревшую
        # совместимость для только что загруженной сборки.
        if hasattr(overview, "reset_build"):
            overview.reset_build()
        else:
            overview.selected_components.clear()

        for key, item in self.selected_parts.items():
            component_type = self.selected_types.get(key, key)
            overview.selected_components[component_type] = item

        if hasattr(overview, "refresh_rows"):
            overview.refresh_rows()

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
        self.selected_types.clear()
        self.current_build_id = None
        self.current_build_name = ""

        if "build_name_field" in self.ids:
            self.ids.build_name_field.text = ""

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

    # ---------- Сохранение в аккаунт ----------
    def _components_payload(self) -> list[dict]:
        components = []
        for key, item in self.selected_parts.items():
            component_id = item.get("id")
            if component_id is None:
                continue
            component_type = self.selected_types.get(key, key)
            # Валидация: component_type должен соответствовать ожидаемому паттерну
            valid_types = {"cpu", "gpu", "motherboard", "ram", "storage", "psu", "case",
                          "air_cooler", "aio_cooler"}
            if component_type not in valid_types:
                # Фолбэк: пробуем определить тип из ключа
                if key == "cooler":
                    component_type = "air_cooler"  # дефолт
            components.append({
                "component_type": component_type,
                "component_id": int(component_id),
            })
        # Проверка на дубликаты типов
        types = [c["component_type"] for c in components]
        if len(types) != len(set(types)):
            # Логируем для отладки
            from collections import Counter
            dupes = [t for t, count in Counter(types).items() if count > 1]
            print(f"WARNING: Duplicate component types in payload: {dupes}")
        # Проверка на оба типа кулеров
        if "air_cooler" in types and "aio_cooler" in types:
            print("WARNING: Both air_cooler and aio_cooler in payload")
        return components

    def save_to_account(self):
        """Создаёт новую сборку или обновляет уже загруженную из аккаунта."""
        if not self.selected_parts:
            self.notify("Сборка пуста: сначала выберите комплектующие")
            return

        from main import get_api_client

        client = get_api_client()
        if client is None or not client.token:
            self.notify("Войдите в аккаунт, чтобы сохранить сборку")
            self.manager.current = "login"
            return

        name = ""
        if "build_name_field" in self.ids:
            name = self.ids.build_name_field.text.strip()
        if not name:
            name = self.current_build_name or (
                f"Сборка от {datetime.now().strftime('%d.%m.%Y %H:%M')}"
            )

        components = self._components_payload()
        if not components:
            self.notify("В сборке нет корректных комплектующих")
            return

        try:
            if self.current_build_id:
                result = client.update_build(
                    self.current_build_id,
                    name=name,
                    components=components,
                )
            else:
                result = client.create_build(
                    name=name,
                    description=None,
                    components=components,
                )
        except requests.exceptions.HTTPError as e:
            status_code = getattr(e.response, "status_code", None)
            detail = ""
            if e.response is not None:
                try:
                    detail = e.response.json().get("detail", "")
                except ValueError:
                    detail = e.response.text[:200]
            error_msg = f"Ошибка {status_code}: {detail or str(e)}"
            print(f"Save build failed: {error_msg}")
            self.notify(f"Не удалось сохранить сборку: {error_msg}")
            return
        except Exception as e:
            print(f"Save build failed: {e}")
            self.notify(f"Не удалось сохранить сборку: {e}")
            return

        if not result:
            self.notify("Сервер не вернул сохранённую сборку")
            return

        self.current_build_id = result.get("id")
        self.current_build_name = result.get("name") or name
        if "build_name_field" in self.ids:
            self.ids.build_name_field.text = self.current_build_name

        self.notify("Сборка сохранена в аккаунт")

    def check_compatibility(self):
        """Проверяет совместимость и при успехе переключает на Overview."""
        if not self.selected_parts:
            self.notify("Сборка пуста: сначала выберите комплектующие")
            return

        overview = MDApp.get_running_app().root.ids.screen_manager.get_screen("overview")
        if overview is None:
            self.notify("Экран «Обзор» не найден")
            return

        ok, message = overview.check_compatibility()
        self.notify(message)

        if ok:
            MDApp.get_running_app().show_screen("overview")

