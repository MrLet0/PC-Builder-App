from kivymd.app import MDApp
from kivy.lang import Builder

KV = """
MDBoxLayout:
    orientation: "vertical"
    md_bg_color: self.theme_cls.backgroundColor

    # Основная область приложения
    MDScreenManager:
        id: screen_manager

        MDScreen:
            name: "home"

            MDLabel:
                text: "Home"
                halign: "center"

        MDScreen:
            name: "build"

            MDLabel:
                text: "Build"
                halign: "center"

        MDScreen:
            name: "catalog"

            MDLabel:
                text: "Catalog"
                halign: "center"

        MDScreen:
            name: "settings"

            MDLabel:
                text: "Settings"
                halign: "center"

    # Нижняя навигация
    MDNavigationBar:
        on_switch_tabs: app.switch_screen(*args)

        MDNavigationItem:
            active: True

            MDNavigationItemIcon:
                icon: "home"

            MDNavigationItemLabel:
                text: "Home"

        MDNavigationItem:

            MDNavigationItemIcon:
                icon: "hammer-wrench"

            MDNavigationItemLabel:
                text: "Build"

        MDNavigationItem:

            MDNavigationItemIcon:
                icon: "package-variant"

            MDNavigationItemLabel:
                text: "Catalog"

        MDNavigationItem:

            MDNavigationItemIcon:
                icon: "cog"

            MDNavigationItemLabel:
                text: "Settings"
"""


class PCBuilderApp(MDApp):

    def build(self):
        self.theme_cls.theme_style = "Dark"
        return Builder.load_string(KV)

    def switch_screen(self, bar, item, item_icon, item_text):
        self.root.ids.screen_manager.current = item_text.lower()


PCBuilderApp().run()