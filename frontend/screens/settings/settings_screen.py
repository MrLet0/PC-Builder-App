from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivy.properties import StringProperty, BooleanProperty
from kivy.clock import Clock

from settings_store import save_setting


class SettingsScreen(MDScreen):
    current_theme = StringProperty("dark")
    is_logged_in = BooleanProperty(False)
    user_name = StringProperty("")
    user_email = StringProperty("")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.api_client = None
        Clock.schedule_once(self._delayed_init, 0.5)

    def _delayed_init(self, dt):
        from main import get_api_client
        self.api_client = get_api_client()
        self.check_auth_status()
        # Подхватываем текущую тему из приложения
        app = MDApp.get_running_app()
        if app is not None:
            style = app.theme_cls.theme_style.lower()
            self.current_theme = style if style in ("light", "dark") else "dark"

    def check_auth_status(self):
        client = self.api_client
        if client and client.token:
            # Профиль показываем из кэша, но состояние сессии обязательно
            # сверяем с сервером: пользователь мог быть удалён, а токен —
            # просрочен.
            self.is_logged_in = True
            if client.user:
                self._apply_user(client.user)
            Clock.schedule_once(self._refresh_user, 0)
        else:
            self._reset_auth_view()

    def _reset_auth_view(self):
        self.is_logged_in = False
        self.user_name = ""
        self.user_email = ""

    def _apply_user(self, user: dict):
        self.user_name = user.get("username") or "Пользователь"
        self.user_email = user.get("email") or ""

    def _refresh_user(self, dt=None):
        client = self.api_client
        if not client:
            return
        if not client.token:
            self._reset_auth_view()
            return

        if client.validate_session():
            self._apply_user(client.user or {})
            self.is_logged_in = True
        elif not client.token:
            # Сервер ответил 401: пользователя нет или срок токена истёк.
            self._reset_auth_view()
        # Иначе — сетевая ошибка: оставляем оптимистичное состояние.

    def set_theme(self, theme: str):
        self.current_theme = theme
        app = MDApp.get_running_app()
        if app is not None:
            app.theme_cls.theme_style = "Light" if theme == "light" else "Dark"
        save_setting("theme_style", "Light" if theme == "light" else "Dark")

    def set_palette(self, palette: str):
        app = MDApp.get_running_app()
        if app is not None:
            app.theme_cls.primary_palette = palette
        save_setting("primary_palette", palette)

    def open_login(self):
        self.manager.current = "login"

    def open_my_builds(self):
        if not self.is_logged_in:
            self.open_login()
            return
        self.manager.current = "my_builds"

    def logout(self):
        if self.api_client:
            self.api_client.logout()
        self._reset_auth_view()
