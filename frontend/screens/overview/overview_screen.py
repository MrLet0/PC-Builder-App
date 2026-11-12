from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.screen import MDScreen
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.properties import (
    BooleanProperty,
    DictProperty,
    ListProperty,
    NumericProperty,
    StringProperty,
)

# (ключ из API, подпись в списке, род для слов "Совместим/Совместима")
COMPONENTS = [
    ("cpu", "CPU", "m"),
    ("motherboard", "Материнская плата", "f"),
    ("ram", "RAM", "f"),
    ("gpu", "GPU", "f"),
    ("storage", "Накопитель", "m"),
    ("psu", "Блок питания", "m"),
    ("case", "Корпус", "m"),
    # Охлаждение — объединённая строка: в сборке стоит либо башенный кулер, либо СЖО
    ("cooling", "Охлаждение", "n"),
]

# Строка "cooling" собрана из двух типов охладителей, которые возвращает API.
# Пользователь выбирает что-то одно, поэтому здесь просто выбираем наихудший статус.
GROUPED_STATUS_SOURCES = {
    "cooling": ("air_cooler", "aio_cooler"),
}

COMPATIBLE = {"m": "Совместим", "f": "Совместима"}
INCOMPATIBLE = {"m": "Несовместим", "f": "Несовместима"}

# зелёный - всё в порядке, жёлтый - есть замечания, но ПК запустится,
# красный - несовместимо, серый - ещё не проверяли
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


def status_text(status, gender="m"):
    if status == "compatible":
        return COMPATIBLE.get(gender, "Совместимо")
    if status == "incompatible":
        return INCOMPATIBLE.get(gender, "Несовместимо")
    if status == "warning":
        return "Есть замечания"
    return "Не проверено"


class StatusRow(MDBoxLayout):
    """Одна строка списка: CPU ........ Совместим (иконка в конце)."""

    title = StringProperty("")
    status_text = StringProperty("Не проверено")
    status_color = ListProperty([0.60, 0.60, 0.60, 1])
    status_icon = StringProperty("help-circle-outline")


class OverviewScreen(MDScreen):
    selected_components = DictProperty({})
    compatibility_status = DictProperty({})
    compatibility_summary = StringProperty("Нажмите 'Проверить совместимость' для анализа")
    details_height = NumericProperty(0)
    # Прозрачность карточки с подробностями: анимируется вместе с высотой
    details_opacity = NumericProperty(0)
    # Открыты ли подробности (управляет иконкой и подписью кнопки)
    details_open = BooleanProperty(False)
    # Накопленный угол поворота иконки-шеврона.
    # Растёт на 180° за каждое переключение: иконка меняется мгновенно,
    # но угол в этот момент сдвинут на пол-оборота, поэтому визуально
    # шеврон просто переворачивается, без подмены картинки.
    chevron_angle = NumericProperty(0)

    DETAILS_HEIGHT = 200
    ANIM_DURATION = 0.25

    _rows = None

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.api_client = None
        Clock.schedule_once(self._delayed_init, 0.5)

    def _delayed_init(self, dt):
        from main import get_api_client
        self.api_client = get_api_client()

    def on_kv_post(self, base_widget):
        super().on_kv_post(base_widget)
        self._rows = {}
        for key, title, _gender in COMPONENTS:
            row = StatusRow(title=title)
            self._rows[key] = row
            self.ids.rows_box.add_widget(row)
        self.refresh_rows()

    def on_compatibility_status(self, instance, value):
        self.refresh_rows()

    def _status_for(self, key):
        """Статус строки: для объединённых категорий — наихудший из источников."""
        sources = GROUPED_STATUS_SOURCES.get(key)
        if not sources:
            return self.compatibility_status.get(key, "unknown")
        priority = {"compatible": 0, "warning": 1, "incompatible": 2}
        found = [self.compatibility_status[s] for s in sources
                 if s in self.compatibility_status]
        if not found:
            return "unknown"
        return max(found, key=lambda s: priority.get(s, 0))

    def refresh_rows(self):
        if not self._rows:
            return
        for key, _title, gender in COMPONENTS:
            row = self._rows.get(key)
            if row is None:
                continue
            status = self._status_for(key)
            row.status_text = status_text(status, gender)
            row.status_color = STATUS_COLORS.get(status, STATUS_COLORS["unknown"])
            row.status_icon = STATUS_ICONS.get(status, STATUS_ICONS["unknown"])

    def check_compatibility(self):
        if not self.api_client:
            self.compatibility_summary = "Внимание: нет подключения к API"
            return

        components = {}
        for key, value in self.selected_components.items():
            if value and isinstance(value, dict) and "id" in value:
                components[key] = value["id"]

        if not components:
            self.compatibility_summary = "Внимание: добавьте комплектующие для проверки"
            return

        try:
            result = self.api_client.check_compatibility(components)
            if result:
                # Один компонент участвует в нескольких проверках (CPU-плата, RAM-плата,
                # GPU-БП и т.д.), поэтому строка показывает наихудший из полученных статусов.
                priority = {"compatible": 0, "warning": 1, "incompatible": 2}
                self.compatibility_status.clear()
                for item in result.get("results", []):
                    comp_type = item.get("component_type")
                    status = item.get("status")
                    if not comp_type or not status:
                        continue
                    current = self.compatibility_status.get(comp_type)
                    if current is None or priority.get(status, 0) > priority.get(current, 0):
                        self.compatibility_status[comp_type] = status

                self.compatibility_summary = result.get("summary", "Проверка завершена")

                # Одна и та же проблема записана на оба комплектующих — в деталях
                # показываем сообщение один раз.
                seen = set()
                lines = []
                for item in result.get("results", []):
                    message = item.get("message", "")
                    if message and message not in seen:
                        seen.add(message)
                        lines.append(message)
                self.ids.details_label.text = "\n".join(lines)
        except Exception as e:
            self.compatibility_summary = f"Ошибка проверки: {str(e)}"

    def reset_build(self):
        """Очистка сборки: выбранные комплектующие, статусы совместимости и отчёт."""
        self.selected_components.clear()
        self.compatibility_status.clear()
        self.compatibility_summary = "Нажмите 'Проверить совместимость' для анализа"
        if "details_label" in self.ids:
            self.ids.details_label.text = ""
        self.refresh_rows()

    def toggle_details(self):
        """Раскрывает/скрывает подробности с анимацией.

        Шеврон переворачивается на пол-оборота, а карточка плавно меняет
        высоту и прозрачность, чтобы переход не выглядел резким.
        """
        self.details_open = not self.details_open

        # Иконка сменилась, поэтому сдвигаем угол на 180°: в этот момент
        # новый шеврон выглядит так же, как старый, и рывка не видно.
        self.chevron_angle += 180
        Animation(
            chevron_angle=self.chevron_angle + 180,
            d=0.35,
            t="out_back",
        ).start(self)

        Animation(
            details_height=self.DETAILS_HEIGHT if self.details_open else 0,
            details_opacity=1 if self.details_open else 0,
            d=self.ANIM_DURATION,
            t="out_cubic" if self.details_open else "in_cubic",
        ).start(self)
