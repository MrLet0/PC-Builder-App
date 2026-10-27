
from pathlib import Path

from kivy.lang import Builder
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout

from screens.overview.overview_screen import OverviewScreen
from screens.build.build_screen import BuildScreen
from screens.settings.settings_screen import SettingsScreen
from screens.catalog.catalog_screen import CatalogScreen


BASE_DIR = Path(__file__).resolve().parent

KV = """
MDBoxLayout:
    orientation: "vertical"

    MDScreenManager:
        id: screen_manager

        OverviewScreen:
            name: "overview"

        BuildScreen:
            name: "build"

        SettingsScreen:
            name: "settings"

        CatalogScreen:
            name: "catalog"

    MDNavigationBar:
        on_switch_tabs: app.switch_screen(*args)

        MDNavigationItem:
            active: True
            icon: "home"

            MDNavigationItemIcon:
                icon: "home"

            MDNavigationItemLabel:
                text: "Overview"

        MDNavigationItem:
            icon: "desktop-tower-monitor"

            MDNavigationItemIcon:
                icon: "desktop-tower-monitor"

            MDNavigationItemLabel:
                text: "Build"

        MDNavigationItem:
            icon: "cog"

            MDNavigationItemIcon:
                icon: "cog"

            MDNavigationItemLabel:
                text: "Settings"
"""


class PCBuilderApp(MDApp):

    def build(self):
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Blue"

        Builder.load_file(
            str(BASE_DIR / "screens/overview/overview_screen.kv")
        )
        Builder.load_file(
            str(BASE_DIR / "screens/build/build_screen.kv")
        )
        Builder.load_file(
            str(BASE_DIR / "screens/settings/settings_screen.kv")
        )
        Builder.load_file(
            str(BASE_DIR / "screens/catalog/catalog_screen.kv")
        )
        return Builder.load_string(KV)

    def switch_screen(self, bar, item, item_icon, item_text):
        self.root.ids.screen_manager.current = item_text.lower()
        
    def open_catalog(self, category: str, subtype: str = ""):
        catalog = self.root.ids.screen_manager.get_screen("catalog")
        catalog.open_category(category, subtype)
        self.root.ids.screen_manager.current = "catalog"

    def select_component(self, category: str, item: dict):
        build = self.root.ids.screen_manager.get_screen("build")
        build.set_selected_component(category, item)
        self.root.ids.screen_manager.current = "build"

    def back_to_build(self):
        self.root.ids.screen_manager.current = "build"

if __name__ == "__main__":
    PCBuilderApp().run()
