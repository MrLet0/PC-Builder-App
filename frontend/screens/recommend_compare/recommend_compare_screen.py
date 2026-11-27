"""Экран сравнения трёх подобранных сборок."""

from kivy.metrics import dp
from kivy.properties import StringProperty
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDButton, MDButtonText
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.screen import MDScreen

from recommend_store import recommend_store
from recommend_utils import bullet_text, format_price


class RecommendCompareScreen(MDScreen):
    budget_text = StringProperty("")
    highlights_text = StringProperty("")
    empty_text = StringProperty("")

    def on_pre_enter(self, *args):
        self.refresh()

    def refresh(self):
        comparison = recommend_store.comparison or {}
        scenarios = comparison.get("scenarios") or []
        titles = comparison.get("titles") or {}

        self.budget_text = f"Бюджет: {format_price(recommend_store.budget)}"
        self.highlights_text = bullet_text(comparison.get("highlights") or [])
        self.empty_text = "" if scenarios else "Нет данных для сравнения"

        rows_container = self.ids.rows_container
        rows_container.clear_widgets()
        conclusions_container = self.ids.conclusions_container
        conclusions_container.clear_widgets()
        buttons_container = self.ids.compare_buttons
        buttons_container.clear_widgets()

        if not scenarios:
            return

        # Заголовки столбцов
        header_values = {
            scenario: titles.get(scenario, scenario) for scenario in scenarios
        }
        rows_container.add_widget(
            self._row_card("", header_values, scenarios, None, header=True)
        )

        for row in comparison.get("rows") or []:
            rows_container.add_widget(self._row_card(
                row.get("label") or "",
                row.get("values") or {},
                scenarios,
                row.get("leader"),
            ))

        for conclusion in comparison.get("conclusions") or []:
            conclusions_container.add_widget(self._conclusion_card(
                conclusion.get("title") or "",
                conclusion.get("text") or "",
            ))

        for index, scenario in enumerate(scenarios):
            buttons_container.add_widget(self._detail_button(index, titles.get(scenario, scenario)))

    # ---------- Построение виджетов ----------

    @staticmethod
    def _row_card(label, values, scenarios, leader, header=False) -> MDCard:
        card = MDCard(
            style="outlined",
            radius=[dp(12)],
            padding=dp(12),
            adaptive_height=True,
            size_hint_y=None,
        )
        layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(6),
            adaptive_height=True,
        )

        if label:
            layout.add_widget(MDLabel(
                text=label,
                bold=True,
                font_size="13sp",
                adaptive_height=True,
            ))

        row = MDBoxLayout(
            orientation="horizontal",
            spacing=dp(8),
            adaptive_height=True,
        )
        for scenario in scenarios:
            value = values.get(scenario, "—")
            is_leader = leader == scenario
            row.add_widget(MDLabel(
                text=str(value),
                font_size="12sp",
                adaptive_height=True,
                size_hint_x=1,
                bold=header or is_leader,
            ))
        layout.add_widget(row)
        card.add_widget(layout)
        return card

    @staticmethod
    def _conclusion_card(title: str, text: str) -> MDCard:
        card = MDCard(
            style="outlined",
            radius=[dp(12)],
            padding=dp(12),
            adaptive_height=True,
            size_hint_y=None,
        )
        layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(4),
            adaptive_height=True,
        )
        layout.add_widget(MDLabel(
            text=title,
            bold=True,
            font_size="14sp",
            adaptive_height=True,
        ))
        layout.add_widget(MDLabel(
            text=text,
            font_size="13sp",
            adaptive_height=True,
            theme_text_color="Secondary",
        ))
        card.add_widget(layout)
        return card

    @staticmethod
    def _detail_button(index: int, title: str) -> MDButton:
        button = MDButton(
            style="tonal",
            size_hint=(1, None),
            height=dp(40),
        )
        button.add_widget(MDButtonText(text=title))
        button.bind(on_release=lambda inst: MDApp.get_running_app().open_recommend_detail(index))
        return button

    def open_detail(self, index: int):
        MDApp.get_running_app().open_recommend_detail(index)
