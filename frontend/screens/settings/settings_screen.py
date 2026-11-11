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
        if self.api_client and self.api_client.token:
            self.is_logged_in = True
            self.user_name = "User"
            self.user_email = "user@example.com"
        else:
            self.is_logged_in = False
            self.user_name = ""
            self.user_email = ""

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

    def logout(self):
        if self.api_client:
            self.api_client.logout()
        self.is_logged_in = False
        self.user_name = ""
        self.user_email = ""
