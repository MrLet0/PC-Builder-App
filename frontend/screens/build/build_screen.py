from pathlib import Path

from kivy.lang import Builder

from kivymd.uix.screen import MDScreen


class BuildScreen(MDScreen):

    def on_category_press(self, category: str):
        print(f"Выбрана категория: {category}")
