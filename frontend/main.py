import time
from pathlib import Path
from threading import Thread

from kivy.clock import Clock
from kivy.lang import Builder
from kivy.metrics import dp
from kivymd.app import MDApp
from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText

from md_patches import disable_gpu_ripple
disable_gpu_ripple()

from screens.overview.overview_screen import OverviewScreen
from screens.build.build_screen import BuildScreen
from screens.settings.settings_screen import SettingsScreen
from screens.catalog.catalog_screen import CatalogScreen
from screens.product_detail.product_detail import ProductDetailScreen
from screens.filters.filters_screen import FiltersScreen
from screens.login.login_screen import LoginScreen
from screens.my_builds.my_builds_screen import MyBuildsScreen
from screens.recommend_setup.recommend_setup_screen import RecommendSetupScreen
from screens.recommend_generation.recommend_generation_screen import (
    RecommendGenerationScreen,
)
from screens.recommend_results.recommend_results_screen import (
    RecommendResultsScreen,
)
from screens.recommend_detail.recommend_detail_screen import (
    RecommendDetailScreen,
)
from screens.recommend_compare.recommend_compare_screen import (
    RecommendCompareScreen,
)
from screens.recommend_replace.recommend_replace_screen import (
    RecommendReplaceScreen,
)

from api_client import APIClient
from recommend_store import recommend_store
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

        ProductDetailScreen:
            name: "product_detail"

        FiltersScreen:
            name: "filters"

        LoginScreen:
            name: "login"

        MyBuildsScreen:
            name: "my_builds"

        RecommendSetupScreen:
            name: "recommend_setup"

        RecommendGenerationScreen:
            name: "recommend_generation"

        RecommendResultsScreen:
            name: "recommend_results"

        RecommendDetailScreen:
            name: "recommend_detail"

        RecommendCompareScreen:
            name: "recommend_compare"

        RecommendReplaceScreen:
            name: "recommend_replace"

    MDNavigationBar:
        on_switch_tabs: app.switch_screen(*args)

        MDNavigationItem:
            id: overview_nav_item
            active: True
        
            MDNavigationItemIcon:
                id: overview_icon
                icon: "view-dashboard"

            MDNavigationItemLabel:
                text: "Обзор"

        MDNavigationItem:
            id: build_nav_item

            MDNavigationItemIcon:
                id: build_icon
                icon: "monitor"

            MDNavigationItemLabel:
                text: "Сборка"

        MDNavigationItem:
            id: settings_nav_item

            MDNavigationItemIcon:
                id: settings_icon
                icon: "cog-outline"

            MDNavigationItemLabel:
                text: "Настройки"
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

    # Подпись вкладки в нижней навигации → имя экрана в MDScreenManager.
    # Имена экранов остаются латиницей: на них завязаны переходы из кода.
    NAV_SCREENS = {
        "Обзор": "overview",
        "Сборка": "build",
        "Настройки": "settings",
    }

    # Стек навигации (для кнопки «Назад»)
    nav_stack = []

    # Время первого нажатия кнопки «Назад» на главном экране
    exit_attempt_time = 0.0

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
            str(BASE_DIR / "screens/product_detail/product_detail.kv")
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

        Builder.load_file(
            str(BASE_DIR / "screens/recommend_setup/recommend_setup_screen.kv")
        )

        Builder.load_file(
            str(
                BASE_DIR
                / "screens/recommend_generation/recommend_generation_screen.kv"
            )
        )

        Builder.load_file(
            str(BASE_DIR / "screens/recommend_results/recommend_results_screen.kv")
        )

        Builder.load_file(
            str(BASE_DIR / "screens/recommend_detail/recommend_detail_screen.kv")
        )

        Builder.load_file(
            str(BASE_DIR / "screens/recommend_compare/recommend_compare_screen.kv")
        )

        Builder.load_file(
            str(BASE_DIR / "screens/recommend_replace/recommend_replace_screen.kv")
        )

        # Создаём основной интерфейс
        root = Builder.load_string(KV)

        return root

    # Переключение экранов и иконок навигации
    def switch_screen(self, bar, item, item_icon, item_text):

        screen_name = self.NAV_SCREENS.get(item_text)
        if screen_name is None:
            return

        # Сбрасываем стек навигации (переключение основных табов)
        self._reset_stack()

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

        self._push_current()

        catalog = self.root.ids.screen_manager.get_screen("catalog")

        # Сначала показываем экран каталога и только следующим кадром запускаем
        # загрузку. Иначе пользователь ждёт ответа сервера на предыдущем экране
        # и не видит, что каталог уже открывается.
        catalog.prepare_category(category, subtype)

        self.root.ids.screen_manager.current = "catalog"

        Clock.schedule_once(lambda dt: catalog.load_category(), 0)

    # Открытие детальной карточки товара
    def open_product_detail(self, category: str, subtype: str, item_id: int):
        """Открывает детальную карточку, подгружая полные данные по item_id."""
        self._push_current()
        screen = self.root.ids.screen_manager.get_screen("product_detail")
        self.root.ids.screen_manager.current = "product_detail"

        def _load():
            try:
                item_data = get_api_client().get_catalog_item(category, item_id)
                Clock.schedule_once(
                    lambda dt: screen.open_item(item_data, category, subtype)
                )
            except Exception as e:
                print(f"Error loading item {item_id}: {e}")

        Thread(target=_load, daemon=True).start()

    # Выбор комплектующего
    def select_component(self, category: str, item: dict):

        self._push_current()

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

    # ─── Подбор сборок ───

    def open_recommend_setup(self):
        """Открывает экран настройки подбора сборок."""
        self.show_screen("recommend_setup")

    def open_recommend_detail(self, index: int):
        """Открывает подробности сборки из результатов."""
        recommend_store.selected_index = index
        self._push_current()
        self.root.ids.screen_manager.current = "recommend_detail"

    def open_recommend_compare(self):
        """Открывает сравнение подобранных сборок."""
        self._push_current()
        self.root.ids.screen_manager.current = "recommend_compare"

    def open_recommend_replace(self, index: int, component_type: str):
        """Открывает подбор альтернативы для комплектующего."""
        recommend_store.replace_index = index
        recommend_store.replace_target = component_type
        self._push_current()
        self.root.ids.screen_manager.current = "recommend_replace"

    # Загрузка сохранённой сборки из аккаунта
    def load_build(self, build: dict):
        """Открывает сохранённую сборку на экране Build."""
        build_screen = self.root.ids.screen_manager.get_screen("build")
        build_screen.load_build(build)
        self.show_screen("build")

    # Показать экран с обновлением иконок навигации
    def show_screen(self, screen_name: str):
        """Переключает экран и синхронизирует иконки навбара."""
        self._push_current()
        self.root.ids.screen_manager.current = screen_name
        nav_icons = {
            "overview": self.root.ids.overview_icon,
            "build": self.root.ids.build_icon,
            "settings": self.root.ids.settings_icon,
        }
        nav_items = {
            "overview": self.root.ids.overview_nav_item,
            "build": self.root.ids.build_nav_item,
            "settings": self.root.ids.settings_nav_item,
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
            nav_items[name].active = (name == active_name)

    # Возврат к сборке
    def back_to_build(self):
        self._push_current()
        self.root.ids.screen_manager.current = "build"

    # ─── Проверка сохранённой сессии при старте ───

    def on_start(self):
        """Сверяет сохранённый токен с сервером после запуска приложения.

        Токен мог остаться от прошлого запуска, но пользователя в базе уже
        нет (например, БД пересоздана) или истёк срок действия. Без этой
        проверки приложение показывало бы «фантомный» аккаунт.
        """
        if not _api_client.token:
            return
        Thread(target=self._validate_saved_session, daemon=True).start()

    def _validate_saved_session(self):
        client = _api_client
        if not client.token:
            return
        valid = client.validate_session()
        Clock.schedule_once(lambda dt: self._apply_session_state(valid), 0)

    def _apply_session_state(self, valid: bool):
        """Обновляет экраны, зависящие от авторизации."""
        if valid:
            return
        # Токен отклонён сервером — клиент уже его очистил.
        for name in ("settings", "my_builds"):
            screen = self.root.ids.screen_manager.get_screen(name)
            if hasattr(screen, "check_auth_status"):
                screen.check_auth_status()

    # ─── Метод навигации «назад» для UI-кнопок ───

    def back(self):
        """Возвращается на предыдущий экран из стека или на overview."""
        if self.nav_stack:
            prev = self.nav_stack.pop()
            self.root.ids.screen_manager.current = prev
        else:
            self.root.ids.screen_manager.current = "overview"

    # ─── Обработка кнопки «Назад» ───

    def on_request_close(self):
        """
        Обработка кнопки «Назад» на Android:
        - Если мы не на основном экране и есть история — возвращаемся назад
        - Если мы на основном экране:
          - Первый раз — подсказка «Нажмите ещё раз для выхода»
          - Второй раз (в течение 2 сек) — выход из приложения
        """
        current = self.root.ids.screen_manager.current
        now = time.time()

        # Не основной экран + есть история — возвращаемся назад
        if current != "overview" and self.nav_stack:
            prev = self.nav_stack.pop()
            self.root.ids.screen_manager.current = prev
            return True  # не закрываем приложение

        # Если не основной экран и стек пуст — идём на overview
        if current != "overview":
            self.root.ids.screen_manager.current = "overview"
            return True

        # Основной экран
        if current == "overview":
            # Первый раз нажали — показываем подсказку
            if now - self.exit_attempt_time > 2:
                self.exit_attempt_time = now
                MDSnackbar(
                    MDSnackbarText(
                        text="Нажмите «Назад» ещё раз для выхода",
                    ),
                    y=dp(24),
                    pos_hint={"center_x": 0.5},
                    size_hint_x=0.9,
                    duration=2,
                ).open()
                return True  # не закрываем

            # Второй раз — выходим
            self.exit_attempt_time = 0.0
            return False  # закрываем приложение

        # fallback — закрываем
        return False

    # ─── Внутренние методы навигации ───

    def _push_current(self):
        """Поместить текущий экран в стек."""
        current = self.root.ids.screen_manager.current
        if current != "overview":
            self.nav_stack.append(current)

    def _reset_stack(self):
        """Сбросить стек навигации (переключение табов)."""
        self.nav_stack.clear()


if __name__ == "__main__":
    PCBuilderApp().run()