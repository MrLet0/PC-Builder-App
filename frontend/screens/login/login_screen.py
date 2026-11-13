from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.textfield import (
    MDTextField,
    MDTextFieldHintText,
    MDTextFieldHelperText,
)
from kivy.properties import NumericProperty, StringProperty
from kivy.clock import Clock


class PasswordField(MDTextField):
    """Поле пароля: последний символ виден с задержкой, копирование запрещено."""

    reveal_seconds = NumericProperty(1.2)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.password = True
        # Отключаем ручки выделения на мобильных устройствах.
        self.use_handles = False
        self._reveal_last = False
        self._mask_event = None
        self.bind(text=self._schedule_mask, focus=self._on_focus_change)

    def _schedule_mask(self, *args):
        if self._mask_event:
            self._mask_event.cancel()
            self._mask_event = None

        if not self.text:
            self._reveal_last = False
            self._trigger_refresh_text()
            return

        # Последний введённый символ показываем на reveal_seconds, затем прячем.
        self._reveal_last = True
        self._trigger_refresh_text()
        self._mask_event = Clock.schedule_once(self._mask_now, self.reveal_seconds)

    def _mask_now(self, dt=None):
        if self._mask_event:
            self._mask_event.cancel()
            self._mask_event = None
        if self._reveal_last:
            self._reveal_last = False
            self._trigger_refresh_text()

    def _on_focus_change(self, instance, focused):
        if not focused:
            self._mask_now()

    def _create_line_label(self, text, hint=False):
        # Рисуем маску, но последний символ оставляем видимым.
        # hint=True отключает повторную маскировку внутри TextInput.
        if not hint and self.password and self._reveal_last and text:
            text = self.password_mask * (len(text) - 1) + text[-1]
            hint = True
        return super()._create_line_label(text, hint=hint)

    # Запрещаем копирование и вырезание пароля.
    def copy(self, data=""):
        return None

    def cut(self):
        return None

    def select_all(self):
        return None


class LoginScreen(MDScreen):
    mode = StringProperty("login")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.api_client = None
        # Прямые ссылки на поля регистрации — они добавляются/удаляются
        # динамически, поэтому на них нельзя полагаться через self.ids.
        self._username_field = None
        self._password_confirm_field = None
        Clock.schedule_once(self._delayed_init, 0.5)

    def _delayed_init(self, dt):
        from main import get_api_client
        self.api_client = get_api_client()

    # --- Поля регистрации -------------------------------------------------
    # Создаются как обычные активные виджеты и вставляются в form_container,
    # поэтому не получают disabled-раскраску (серый текст) и наследуют
    # единый отступ между всеми полями формы.

    def _make_field(self, field, hint, helper):
        field.mode = "outlined"
        field.size_hint_y = None
        field.height = "56dp"
        field.add_widget(MDTextFieldHintText(text=hint))
        field.add_widget(MDTextFieldHelperText(text=helper, mode="persistent"))
        return field

    def _insert_after(self, widget, ref_widget):
        """Вставляет widget сразу после ref_widget в вертикальном списке."""
        container = self.ids.form_container
        try:
            index = container.children.index(ref_widget)
        except ValueError:
            container.add_widget(widget)
            return
        container.add_widget(widget, index=index)

    def _show_register_fields(self):
        if self._username_field is not None:
            return
        self._username_field = self._make_field(
            MDTextField(), "Имя пользователя", "Минимум 3 символа"
        )
        self._password_confirm_field = self._make_field(
            PasswordField(), "Подтвердите пароль", "Пароли должны совпадать"
        )
        self._insert_after(self._username_field, self.ids.password_field)
        self._insert_after(self._password_confirm_field, self._username_field)

    def _hide_register_fields(self):
        for field in (self._username_field, self._password_confirm_field):
            if field is not None and field.parent is not None:
                field.parent.remove_widget(field)
        self._username_field = None
        self._password_confirm_field = None

    def clear_fields(self):
        fields = [self.ids.get("email_field"), self.ids.get("password_field")]
        if self._username_field is not None:
            fields.append(self._username_field)
        if self._password_confirm_field is not None:
            fields.append(self._password_confirm_field)

        for field in fields:
            if field is not None:
                field.text = ""

        self.ids.error_label.text = ""

        for field in (self.ids.get("password_field"), self._password_confirm_field):
            if field is not None:
                field.password = True
                field._mask_now()

    def on_pre_leave(self, *args):
        # Поля не должны оставаться заполненными после ухода с экрана —
        # в том числе после регистрации.
        self.clear_fields()

    def toggle_mode(self):
        self.mode = "register" if self.mode == "login" else "login"
        if self.mode == "register":
            self._show_register_fields()
        else:
            self._hide_register_fields()
        self.clear_fields()

    def submit(self):
        email = self.ids.email_field.text.strip()
        password = self.ids.password_field.text

        if not email or not password:
            self.ids.error_label.text = "Заполните все поля"
            return

        if self.mode == "register":
            username = self._username_field.text.strip() if self._username_field else ""
            password_confirm = (
                self._password_confirm_field.text if self._password_confirm_field else ""
            )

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
                    self.clear_fields()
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
                    self.clear_fields()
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
