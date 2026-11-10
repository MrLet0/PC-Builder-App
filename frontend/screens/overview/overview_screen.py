from kivymd.uix.screen import MDScreen
from kivy.clock import Clock
from kivy.properties import DictProperty, StringProperty, NumericProperty


class OverviewScreen(MDScreen):
    selected_components = DictProperty({})
    compatibility_status = DictProperty({})
    compatibility_summary = StringProperty("Нажмите 'Проверить совместимость' для анализа")
    details_height = NumericProperty(0)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.api_client = None
        Clock.schedule_once(self._delayed_init, 0.5)

    def _delayed_init(self, dt):
        from main import get_api_client
        self.api_client = get_api_client()

    def check_compatibility(self):
        if not self.api_client or not self.api_client.token:
            self.compatibility_summary = "Внимание: требуется авторизация"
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
                self.compatibility_status.clear()
                for item in result.get("results", []):
                    comp_type = item.get("component_type")
                    status = item.get("status")
                    self.compatibility_status[comp_type] = status

                self.compatibility_summary = result.get("summary", "Проверка завершена")
                self.ids.details_label.text = "\n".join([
                    f"{item.get('message', '')}"
                    for item in result.get("results", [])
                ])
        except Exception as e:
            self.compatibility_summary = f"Ошибка проверки: {str(e)}"

    def toggle_details(self):
        if self.details_height == 0:
            self.details_height = 200
        else:
            self.details_height = 0
