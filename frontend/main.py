from pathlib import Path

from kivy.lang import Builder
from kivymd.app import MDApp

from md_patches import disable_gpu_ripple
disable_gpu_ripple()

from screens.overview.overview_screen import OverviewScreen
from screens.build.build_screen import BuildScreen
from screens.settings.settings_screen import SettingsScreen
from screens.catalog.catalog_screen import CatalogScreen
from screens.filters.filters_screen import FiltersScreen
from screens.login.login_screen import LoginScreen
from screens.my_builds.my_builds_screen import MyBuildsScreen

from api_client import APIClient
from settings_store import load_settings

BASE_DIR = Path(__file__).resolve().parent


# Глобальный API клиент
_api_client = APIClient()
# Восстанавливаем сохранённую сессию, чтобы не входить заново после перезапуска.
_api_client.restore()


def get_api_client():
    return _api_client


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

        FiltersScreen:
            name: "filters"

        LoginScreen:
            name: "login"

        MyBuildsScreen:
            name: "my_builds"

    MDNavigationBar:
        on_switch_tabs: app.switch_screen(*args)

        MDNavigationItem:
            active: True
        
            MDNavigationItemIcon:
                id: overview_icon
                icon: "view-dashboard"

            MDNavigationItemLabel:
                text: "Overview"

        MDNavigationItem:

            MDNavigationItemIcon:
                id: build_icon
                icon: "monitor"

            MDNavigationItemLabel:
                text: "Build"

        MDNavigationItem:

            MDNavigationItemIcon:
                id: settings_icon
                icon: "cog-outline"

            MDNavigationItemLabel:
                text: "Settings"
"""


class PCBuilderApp(MDApp):

    # Иконки навигации
    NAV_ICONS = {
        "overview": {
            "outline": "view-dashboard-outline",
            "active": "view-dashboard"
        },

        "build": {
            "outline": "monitor",
            "active": "monitor"
        },

        "settings": {
            "outline": "cog-outline",
            "active": "cog"
        }
    }

    def build(self):

        saved = load_settings()
        self.theme_cls.theme_style = saved["theme_style"]
        self.theme_cls.primary_palette = saved["primary_palette"]

        # Загружаем KV-файлы экранов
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

        Builder.load_file(
            str(BASE_DIR / "screens/filters/filters_screen.kv")
        )

        Builder.load_file(
            str(BASE_DIR / "screens/login/login_screen.kv")
        )

        Builder.load_file(
            str(BASE_DIR / "screens/my_builds/my_builds_screen.kv")
        )

        # Создаём основной интерфейс
        root = Builder.load_string(KV)

        return root

    # Переключение экранов и иконок навигации
    def switch_screen(self, bar, item, item_icon, item_text):

        screen_name = item_text.lower()

        # Переключаем экран
        self.root.ids.screen_manager.current = screen_name

        # Получаем ссылки на иконки
        nav_icons = {
            "overview": self.root.ids.overview_icon,
            "build": self.root.ids.build_icon,
            "settings": self.root.ids.settings_icon
        }

        # Обновляем состояние всех иконок
        for name, icon_widget in nav_icons.items():

            if name == screen_name:
                icon_widget.icon = self.NAV_ICONS[name]["active"]

            else:
                icon_widget.icon = self.NAV_ICONS[name]["outline"]

    # Открытие каталога
    def open_catalog(self, category: str, subtype: str = ""):

        catalog = self.root.ids.screen_manager.get_screen("catalog")

        catalog.open_category(category, subtype)

        self.root.ids.screen_manager.current = "catalog"

    # Выбор комплектующего
    def select_component(self, category: str, item: dict):

        build = self.root.ids.screen_manager.get_screen("build")

        build.set_selected_component(category, item)

        # Обновляем выбранные комплектующие в Overview
        overview = self.root.ids.screen_manager.get_screen("overview")

        if hasattr(overview, "selected_components"):
            # Кулеры: заменяем предыдущий (air_cooler/aio_cooler → ключ "cooler" в UI)
            if category in ("air_cooler", "aio_cooler"):
                overview.selected_components.pop("air_cooler", None)
                overview.selected_components.pop("aio_cooler", None)
            overview.selected_components[category] = item

        self.root.ids.screen_manager.current = "build"

    # Загрузка сохранённой сборки из аккаунта
    def load_build(self, build: dict):
        """Открывает сохранённую сборку на экране Build."""
        build_screen = self.root.ids.screen_manager.get_screen("build")
        build_screen.load_build(build)
        self.show_screen("build")

    # Показать экран с обновлением иконок навигации
    def show_screen(self, screen_name: str):
        """Переключает экран и синхронизирует иконки навбара."""
        self.root.ids.screen_manager.current = screen_name
        nav_icons = {
            "overview": self.root.ids.overview_icon,
            "build": self.root.ids.build_icon,
            "settings": self.root.ids.settings_icon,
        }
        # Экран «Мои сборки» открывается из настроек, поэтому подсвечиваем
        # в навигации именно Settings.
        active_name = "settings" if screen_name == "my_builds" else screen_name
        for name, icon_widget in nav_icons.items():
            icon_widget.icon = (
                self.NAV_ICONS[name]["active"]
                if name == active_name
                else self.NAV_ICONS[name]["outline"]
            )

    # Возврат к сборке
    def back_to_build(self):

        self.root.ids.screen_manager.current = "build"


if __name__ == "__main__":
    PCBuilderApp().run()