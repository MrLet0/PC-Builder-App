from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivy.properties import StringProperty

class BuildScreen(MDScreen):
    selected_parts = {}

    mode = StringProperty("main")
    subtype_parent = StringProperty("")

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
        self.selected_parts[category] = item

        label = self.ids.get(f"{category}_selected")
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