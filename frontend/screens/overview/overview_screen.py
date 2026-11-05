from kivymd.uix.screen import MDScreen
from kivy.graphics import Color, Line, Ellipse, Rectangle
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

    def on_enter(self):
        Clock.schedule_once(lambda dt: self.update_canvas(), 0.1)

    def update_canvas(self):
        if 'canvas_widget' not in self.ids:
            Clock.schedule_once(lambda dt: self.update_canvas(), 0.1)
            return

        canvas = self.ids.canvas_widget.canvas
        canvas.clear()

        width = self.ids.canvas_widget.width
        height = self.ids.canvas_widget.height

        if width < 10 or height < 10:
            Clock.schedule_once(lambda dt: self.update_canvas(), 0.2)
            return

        center_x = width / 2
        center_y = height / 2

        with canvas:
            Color(0.2, 0.2, 0.25, 1)
            Rectangle(pos=(center_x - 60, center_y - 100), size=(120, 200))
            Color(0.15, 0.15, 0.2, 1)
            Rectangle(pos=(center_x - 50, center_y - 90), size=(100, 20))

        component_positions = {
            "cpu": (center_x, center_y + 60),
            "motherboard": (center_x, center_y),
            "ram": (center_x - 120, center_y + 30),
            "gpu": (center_x + 120, center_y - 20),
            "storage": (center_x - 120, center_y - 40),
            "psu": (center_x, center_y - 100),
            "case": (center_x + 120, center_y + 40),
        }

        for comp_type, (x, y) in component_positions.items():
            status = self.compatibility_status.get(comp_type, "unknown")
            if status == "compatible":
                color = (0.2, 0.8, 0.2, 1)
            elif status == "warning":
                color = (1.0, 0.8, 0.0, 1)
            elif status == "incompatible":
                color = (1.0, 0.2, 0.2, 1)
            else:
                color = (0.5, 0.5, 0.5, 1)

            with canvas:
                Color(*color)
                Line(points=[center_x, center_y, x, y], width=2)
                Ellipse(pos=(x - 8, y - 8), size=(16, 16))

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
                self.update_canvas()
        except Exception as e:
            self.compatibility_summary = f"Ошибка проверки: {str(e)}"

    def toggle_details(self):
        if self.details_height == 0:
            self.details_height = 200
        else:
            self.details_height = 0
