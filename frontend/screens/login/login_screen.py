from kivymd.uix.screen import MDScreen
from kivy.properties import StringProperty
from kivy.clock import Clock


class LoginScreen(MDScreen):
    mode = StringProperty("login")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.api_client = None
        Clock.schedule_once(self._delayed_init, 0.5)

    def _delayed_init(self, dt):
        from main import get_api_client
        self.api_client = get_api_client()

    def toggle_mode(self):
        self.mode = "register" if self.mode == "login" else "login"
        self.ids.error_label.text = ""

    def submit(self):
        email = self.ids.email_field.text.strip()
        password = self.ids.password_field.text

        if not email or not password:
            self.ids.error_label.text = "Заполните все поля"
            return

        if self.mode == "register":
            username = self.ids.username_field.text.strip()
            password_confirm = self.ids.password_confirm_field.text

            if not username:
                self.ids.error_label.text = "Введите имя пользователя"
                return

            if len(username) < 3:
                self.ids.error_label.text = "Имя пользователя должно быть минимум 3 символа"
                return

            if len(password) < 8:
                self.ids.error_label.text = "Пароль должен быть минимум 8 символов"
                return

            if password != password_confirm:
                self.ids.error_label.text = "Пароли не совпадают"
                return

            try:
                result = self.api_client.register(
                    email=email,
                    username=username,
                    password=password,
                    password_confirm=password_confirm
                )
                if result and "access_token" in result:
                    self.ids.error_label.text = ""
                    self.go_back()
            except Exception as e:
                error_msg = str(e)
                if "409" in error_msg:
                    self.ids.error_label.text = "Email или username уже используется"
                else:
                    self.ids.error_label.text = "Ошибка регистрации"

        else:
            try:
                result = self.api_client.login(email=email, password=password)
                if result and "access_token" in result:
                    self.ids.error_label.text = ""
                    self.go_back()
            except Exception as e:
                error_msg = str(e)
                if "401" in error_msg:
                    self.ids.error_label.text = "Неверный email или пароль"
                else:
                    self.ids.error_label.text = "Ошибка входа"

    def go_back(self):
        settings_screen = self.manager.get_screen('settings')
        if hasattr(settings_screen, 'check_auth_status'):
            settings_screen.check_auth_status()
        self.manager.current = "settings"
