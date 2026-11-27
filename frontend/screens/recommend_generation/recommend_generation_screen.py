"""Экран генерации: прогресс подбора и проверка совместимости."""

from threading import Thread

from kivy.clock import Clock
from kivy.properties import BooleanProperty, StringProperty
from kivymd.app import MDApp
from kivymd.uix.progressindicator import (  # noqa: F401 — регистрирует класс для KV
    MDCircularProgressIndicator,
)
from kivymd.uix.screen import MDScreen

from recommend_store import recommend_store

STAGES = (
    "Подбираем процессор и видеокарту…",
    "Собираем платформу и память…",
    "Проверяем совместимость комплектующих…",
    "Сравниваем три сценария…",
)


class RecommendGenerationScreen(MDScreen):
    status = StringProperty(STAGES[0])
    error = StringProperty("")
    running = BooleanProperty(False)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._stage_index = 0
        self._stage_event = None

    def on_pre_enter(self, *args):
        if self.running:
            return
        if not recommend_store.loading and recommend_store.builds:
            self._open_results()
            return
        if not recommend_store.loading:
            self.error = "Параметры подбора не заданы"
            return
        self.start()

    def on_leave(self, *args):
        self._stop_stage_timer()

    def start(self):
        self.error = ""
        self.running = True
        self._stage_index = 0
        self.status = STAGES[0]
        self._stop_stage_timer()
        self._stage_event = Clock.schedule_interval(self._tick, 1.2)
        Thread(target=self._worker, daemon=True).start()

    def _tick(self, dt):
        self._stage_index = (self._stage_index + 1) % len(STAGES)
        self.status = STAGES[self._stage_index]

    def _stop_stage_timer(self):
        if self._stage_event is not None:
            self._stage_event.cancel()
            self._stage_event = None

    def _worker(self):
        try:
            from main import get_api_client

            data = get_api_client().generate_recommendations(
                recommend_store.budget, recommend_store.preferences
            )
        except Exception as exc:
            Clock.schedule_once(lambda dt: self._on_error(str(exc)), 0)
            return
        Clock.schedule_once(lambda dt: self._on_success(data), 0)

    def _on_success(self, data: dict):
        self._stop_stage_timer()
        self.running = False
        recommend_store.loading = False
        recommend_store.set_result(data or {})
        self._open_results()

    def _open_results(self):
        app = MDApp.get_running_app()
        if app is None:
            return
        # nav_stack уже содержит [overview, recommend_setup, recommend_generation]
        # после нажатия "Назад" с результатов попадём на recommend_generation,
        # а оттуда — на recommend_setup
        app.root.ids.screen_manager.current = "recommend_results"

    def _on_error(self, message: str):
        self._stop_stage_timer()
        self.running = False
        recommend_store.loading = False
        self.error = f"Не удалось подобрать сборки: {message}"
        self.status = ""

    def retry(self):
        if recommend_store.budget > 0:
            recommend_store.loading = True
            self.start()
        else:
            self.change_parameters()

    def change_parameters(self):
        MDApp.get_running_app().root.ids.screen_manager.current = (
            "recommend_setup"
        )
