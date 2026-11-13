from kivy.metrics import dp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.chip import MDChipText
from kivymd.uix.label import MDLabel
from kivymd.uix.screen import MDScreen
from kivymd.uix.scrollview import MDScrollView

from screens.catalog.catalog_specs import format_value
from screens.filters.filter_chip import FilterChip


class FiltersScreen(MDScreen):
    """Экран фильтров каталога: черновик выбора + «Сбросить» и «Применить»."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.catalog_screen = None
        self._draft: dict[str, set] = {}
        self._definitions: list[dict] = []
        self._building = False

    def open_for(self, catalog_screen):
        self.catalog_screen = catalog_screen
        self._draft = {
            field: set(values)
            for field, values in catalog_screen.active_filters.items()
        }
        self._definitions = list(catalog_screen.available_filters)
        self._build()

    def refresh(self):
        """Обновляет список фильтров, если он догрузился после открытия экрана."""
        if self.catalog_screen is None:
            return
        self._definitions = list(self.catalog_screen.available_filters)
        self._build()

    def go_back(self):
        self.manager.current = "catalog"

    def reset(self):
        self._draft = {}
        self._build()

    def apply(self):
        if self.catalog_screen is not None:
            self.catalog_screen.apply_filters(self._draft)
        self.manager.current = "catalog"

    def _build(self):
        self._building = True
        container = self.ids.filters_container
        container.clear_widgets()

        if not self._definitions:
            container.add_widget(
                MDLabel(
                    text="Для этой категории фильтры недоступны.",
                    theme_text_color="Secondary",
                    adaptive_height=True,
                )
            )
            self._building = False
            return

        for definition in self._definitions:
            values = definition.get("values") or []
            if not values:
                continue

            field = definition["field"]
            active_values = self._draft.get(field, set())

            row = MDBoxLayout(
                orientation="vertical",
                spacing=dp(4),
                adaptive_height=True,
            )
            row.add_widget(
                MDLabel(
                    text=definition.get("label") or field,
                    font_size="14sp",
                    adaptive_height=True,
                )
            )

            scroll = MDScrollView(
                do_scroll_x=True,
                do_scroll_y=False,
                size_hint_y=None,
                height=dp(44),
            )
            chips = MDBoxLayout(
                orientation="horizontal",
                spacing=dp(6),
                adaptive_width=True,
                size_hint=(None, 1),
            )

            for value in values:
                chip = FilterChip(
                    type="filter",
                    active=value in active_values,
                )
                chip.add_widget(MDChipText(text=format_value(value)))
                chip.bind(
                    active=lambda instance, active, f=field, v=value:
                        self._on_chip_active(f, v, active)
                )
                chips.add_widget(chip)

            scroll.add_widget(chips)
            row.add_widget(scroll)
            container.add_widget(row)

        self._building = False

    def _on_chip_active(self, field: str, value, active: bool):
        if self._building:
            return

        values = self._draft.setdefault(field, set())
        if active:
            values.add(value)
        else:
            values.discard(value)

        if not values:
            self._draft.pop(field, None)
