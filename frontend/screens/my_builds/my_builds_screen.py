from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from kivy.clock import Clock
from kivy.properties import BooleanProperty, DictProperty, ObjectProperty, StringProperty
from kivymd.app import MDApp
from kivymd.uix.card import MDCard
from kivymd.uix.screen import MDScreen

EXECUTOR = ThreadPoolExecutor(max_workers=2)

COMPONENT_TITLES = {
    "cpu": "CPU",
    "gpu": "GPU",
    "motherboard": "Материнская плата",
    "ram": "RAM",
    "storage": "Накопитель",
    "psu": "Блок питания",
    "case": "Корпус",
    "air_cooler": "Охлаждение",
    "aio_cooler": "Охлаждение",
}


class BuildCard(MDCard):
    """Карточка одной сохранённой сборки в списке «Мои сборки»."""

    screen = ObjectProperty(None)
    build_data = DictProperty({})
    build_name = StringProperty("")
    description = StringProperty("")
    components_text = StringProperty("")
    date_text = StringProperty("")

    def edit_build(self):
        if self.screen is not None:
            self.screen.load_build(self.build_data)

    def delete_build(self):
        if self.screen is not None:
            self.screen.delete_build(self.build_data)


class MyBuildsScreen(MDScreen):
    status_text = StringProperty("")
    is_logged_in = BooleanProperty(False)
    loading = BooleanProperty(False)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.api_client = None
        self._pending_delete_id = None
        Clock.schedule_once(self._delayed_init, 0.5)

    def _delayed_init(self, dt):
        from main import get_api_client
        self.api_client = get_api_client()

    def on_pre_enter(self, *args):
        self.load_builds()

    def _ensure_client(self):
        if self.api_client is None:
            from main import get_api_client
            self.api_client = get_api_client()
        return self.api_client

    # ---------- Загрузка списка ----------
    def load_builds(self):
        client = self._ensure_client()
        self.is_logged_in = bool(client and client.token)
        self.ids.builds_container.clear_widgets()
        self._pending_delete_id = None

        if not self.is_logged_in:
            self.loading = False
            self.status_text = "Войдите в аккаунт, чтобы увидеть свои сборки."
            return

        self.loading = True
        self.status_text = "Загрузка сборок..."
        future = EXECUTOR.submit(client.get_builds)
        future.add_done_callback(
            lambda result: Clock.schedule_once(
                lambda dt: self._show_builds(result), 0
            )
        )

    def _show_builds(self, future):
        self.loading = False
        try:
            builds = future.result() or []
        except Exception as exc:
            self.status_text = f"Не удалось загрузить сборки: {exc}"
            return

        self.ids.builds_container.clear_widgets()

        if not builds:
            self.status_text = "У вас пока нет сохранённых сборок."
            return

        self.status_text = f"Сборок: {len(builds)}"
        for build in builds:
            self.ids.builds_container.add_widget(self._create_card(build))

    def _create_card(self, build: dict) -> BuildCard:
        return BuildCard(
            screen=self,
            build_data=build,
            build_name=build.get("name") or "Без названия",
            description=build.get("description") or "",
            components_text=self._components_text(build.get("components") or []),
            date_text=self._date_text(build),
        )

    @staticmethod
    def _components_text(components: list[dict]) -> str:
        if not components:
            return "Комплектующие не выбраны"

        lines = []
        for component in components:
            title = COMPONENT_TITLES.get(
                component.get("component_type"),
                component.get("component_type") or "Комплектующее",
            )
            name = component.get("name") or "Без названия"
            lines.append(f"{title}: {name}")
        return "\n".join(lines)

    @staticmethod
    def _date_text(build: dict) -> str:
        raw = build.get("updated_at") or build.get("created_at")
        if not raw:
            return ""
        try:
            value = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
            return "Изменено: " + value.strftime("%d.%m.%Y %H:%M")
        except ValueError:
            return str(raw)

    # ---------- Действия ----------
    def load_build(self, build: dict):
        app = MDApp.get_running_app()
        if app is None:
            return
        app.load_build(build)

    def delete_build(self, build: dict):
        build_id = build.get("id")
        if build_id is None:
            return

        if self._pending_delete_id != build_id:
            self._pending_delete_id = build_id
            self.status_text = (
                f"Нажмите «Удалить» ещё раз, чтобы удалить "
                f"«{build.get('name') or 'Без названия'}»"
            )
            return

        self._pending_delete_id = None
        client = self._ensure_client()
        if client is None or not client.token:
            self.status_text = "Войдите в аккаунт, чтобы удалить сборку."
            return

        try:
            client.delete_build(build_id)
        except Exception as exc:
            self.status_text = f"Не удалось удалить сборку: {exc}"
            return

        self.status_text = "Сборка удалена"
        self.load_builds()

    def open_settings(self):
        self.manager.current = "settings"

    def open_login(self):
        self.manager.current = "login"
