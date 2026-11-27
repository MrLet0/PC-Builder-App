"""Экран настройки подбора: бюджет и необязательные предпочтения."""

from kivy.properties import StringProperty
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.selectioncontrol import MDSwitch  # noqa: F401 — регистрирует класс для KV

from recommend_store import recommend_store
from recommend_utils import show_snackbar


class RecommendSetupScreen(MDScreen):
    budget_text = StringProperty("")
    cpu_brand = StringProperty("")
    gpu_brand = StringProperty("")
    min_ram = StringProperty("")
    min_storage = StringProperty("")
    cooler_type = StringProperty("any")
    form_factor = StringProperty("")

    def on_pre_enter(self, *args):
        self._restore_values()

    def _restore_values(self):
        if recommend_store.budget and not self.budget_text:
            self.budget_text = f"{recommend_store.budget:g}"

        preferences = recommend_store.preferences or {}
        if not self.cpu_brand:
            self.cpu_brand = preferences.get("cpu_brand") or ""
        if not self.gpu_brand:
            self.gpu_brand = preferences.get("gpu_brand") or ""
        if not self.min_ram:
            value = preferences.get("min_ram_gb")
            self.min_ram = str(value) if value else ""
        if not self.min_storage:
            value = preferences.get("min_storage_gb")
            self.min_storage = str(value) if value else ""
        if self.cooler_type == "any":
            self.cooler_type = preferences.get("cooler_type") or "any"
        if not self.form_factor:
            self.form_factor = preferences.get("form_factor") or ""
        if "wifi_switch" in self.ids:
            self.ids.wifi_switch.active = bool(preferences.get("require_wifi"))

    # ---------- Выбор вариантов ----------

    def choose_cpu_brand(self, value: str):
        self.cpu_brand = value

    def choose_gpu_brand(self, value: str):
        self.gpu_brand = value

    def choose_cooler(self, value: str):
        self.cooler_type = value

    def choose_form_factor(self, value: str):
        self.form_factor = value

    # ---------- Запуск подбора ----------

    @staticmethod
    def _optional_int(text: str) -> int | None:
        text = (text or "").strip()
        if not text:
            return None
        try:
            value = int(float(text.replace(",", ".")))
        except ValueError:
            return None
        return value if value > 0 else None

    def start(self):
        raw_budget = (self.budget_text or "").strip().replace(" ", "").replace(",", ".")
        try:
            budget = float(raw_budget)
        except ValueError:
            budget = 0.0
        if budget <= 0:
            show_snackbar("Укажите бюджет больше нуля")
            return

        preferences = {
            "cpu_brand": self.cpu_brand or None,
            "gpu_brand": self.gpu_brand or None,
            "min_ram_gb": self._optional_int(self.min_ram),
            "min_storage_gb": self._optional_int(self.min_storage),
            "require_wifi": bool(self.ids.wifi_switch.active),
            "cooler_type": self.cooler_type or "any",
            "form_factor": self.form_factor or None,
        }
        preferences = {key: value for key, value in preferences.items() if value}

        recommend_store.set_request(budget, preferences)
        recommend_store.loading = True

        app = MDApp.get_running_app()
        app._push_current()  # запомнить setup в стеке для кнопки "Назад"
        app.root.ids.screen_manager.current = "recommend_generation"
