"""Экран детальной карточки товара со всеми характеристиками."""

from pathlib import Path

from kivy.metrics import dp
from kivy.properties import DictProperty, StringProperty
from kivy.uix.image import AsyncImage
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDIcon, MDLabel
from kivymd.uix.screen import MDScreen

from screens.catalog.catalog_specs import SPEC_ORDER, specs_for_item

PROJECT_ROOT = Path(__file__).resolve().parents[3]
FRONTEND_ROOT = Path(__file__).resolve().parents[2]


class ProductDetailScreen(MDScreen):
    """Показывает полный набор характеристик товара из БД."""

    item_data = DictProperty({})
    category = StringProperty("")

    def open_item(self, item: dict, category: str, subtype: str = ""):
        """Заполняет экран данными товара и перестраивает UI."""
        self.item_data = item
        self.category = category
        self._subtype = subtype
        self._build_ui()

    def _build_ui(self):
        container = self.ids.detail_container
        container.clear_widgets()

        if not self.item_data:
            container.add_widget(MDLabel(
                text="Загрузка данных…",
                theme_text_color="Secondary",
                font_size="16sp",
                adaptive_height=True,
            ))
            return

        # --- Фото + название + производитель + цена ---
        top = MDBoxLayout(
            orientation="horizontal",
            spacing=dp(12),
            adaptive_height=True,
        )
        top.add_widget(self._create_image_widget(self.item_data.get("image_path")))

        header = MDBoxLayout(
            orientation="vertical",
            spacing=dp(4),
            adaptive_height=True,
            pos_hint={"center_y": 0.5},
        )
        header.add_widget(self._wrapping_label(
            self.item_data.get("name") or "Без названия",
            bold=True,
            font_size="18sp",
        ))
        manufacturer = self.item_data.get("manufacturer")
        if manufacturer:
            header.add_widget(self._wrapping_label(
                str(manufacturer),
                theme_text_color="Secondary",
                font_size="14sp",
            ))
        header.add_widget(MDLabel(
            text=self._format_price(self.item_data.get("price")),
            font_size="16sp",
            bold=True,
            adaptive_height=True,
        ))
        top.add_widget(header)
        container.add_widget(top)

        # --- Заголовок секции характеристик ---
        container.add_widget(MDLabel(
            text="Характеристики",
            font_size="16sp",
            bold=True,
            adaptive_height=True,
        ))

        # --- Список всех характеристик ---
        spec_category = self._spec_category()
        specs = specs_for_item(self.item_data, spec_category)

        if not specs:
            container.add_widget(MDLabel(
                text="Характеристики не указаны",
                theme_text_color="Secondary",
                font_size="14sp",
                adaptive_height=True,
            ))
            return

        for label, value in specs:
            row = MDBoxLayout(
                orientation="horizontal",
                spacing=dp(8),
                adaptive_height=True,
                padding=(dp(4), dp(3)),
            )
            row.add_widget(self._wrapping_label(
                f"{label}:",
                font_size="13sp",
                theme_text_color="Secondary",
                size_hint_x=0.45,
            ))
            row.add_widget(self._wrapping_label(
                value,
                font_size="13sp",
                size_hint_x=0.55,
            ))
            container.add_widget(row)

    def _wrapping_label(self, text, **kwargs):
        """MDLabel, который переносит длинные строки по ширине родителя.

        Без text_size Kivy-лейбл рисует текст одной строкой и обрезает его
        справа. Это критично для JSON/ARRAY-полей (pcie_slots, usb_ports,
        supported_sockets и т.п.), значения которых легко выходят за ширину
        карточки. Связываем text_size с шириной виджета и оставляем высоту
        свободной, чтобы adaptive_height корректно посчитал минимум.
        """
        kwargs.setdefault("adaptive_height", True)
        kwargs.setdefault("halign", "left")
        kwargs.setdefault("valign", "top")
        label = MDLabel(text=text, **kwargs)
        label.bind(size=self._sync_text_size)
        return label

    @staticmethod
    def _sync_text_size(instance, size):
        instance.text_size = (size[0], None)

    # ---------- Вспомогательные методы ----------
    def _spec_category(self) -> str:
        # Каталог передаёт кулеры как "air-cooler"/"aio-cooler", а ключи
        # характеристик и сборки — air_cooler/aio_cooler.
        if self.category in ("cooler", "air-cooler", "aio-cooler"):
            if self.category == "aio-cooler":
                return "aio_cooler"
            if self.category == "air-cooler":
                return "air_cooler"
            return (
                "aio_cooler"
                if "radiator_size_mm" in self.item_data
                else "air_cooler"
            )
        return self.category if self.category in SPEC_ORDER else ""

    def _format_price(self, price) -> str:
        if price is None:
            return "Цена не указана"
        try:
            number = float(price)
        except (TypeError, ValueError):
            return f"{price} \u20bd"
        return f"{number:,.0f}".replace(",", " ") + " \u20bd"

    def _create_image_widget(self, image_path):
        box = MDBoxLayout(
            orientation="vertical",
            spacing=dp(2),
            size_hint=(None, None),
            size=(dp(140), dp(140)),
            pos_hint={"center_y": 0.5},
        )
        source = self._resolve_image_source(image_path)
        if not source:
            box.add_widget(MDIcon(
                icon="image-off-outline",
                font_size="32sp",
                pos_hint={"center_x": 0.5},
            ))
            box.add_widget(MDLabel(
                text="Нет фото",
                font_size="11sp",
                halign="center",
                theme_text_color="Secondary",
            ))
            return box

        image = AsyncImage(source=source, size_hint=(1, 1), fit_mode="contain")
        image.bind(
            on_error=lambda instance, *args: self._fill_placeholder(box)
        )
        box.add_widget(image)
        return box

    def _fill_placeholder(self, box):
        box.clear_widgets()
        box.add_widget(MDIcon(
            icon="image-off-outline",
            font_size="32sp",
            pos_hint={"center_x": 0.5},
        ))
        box.add_widget(MDLabel(
            text="Нет фото",
            font_size="11sp",
            halign="center",
            theme_text_color="Secondary",
        ))

    def _resolve_image_source(self, image_path):
        if not image_path:
            return None
        raw = str(image_path).strip()
        if not raw:
            return None
        if raw.startswith(("http://", "https://")):
            return raw
        path = Path(raw).expanduser()
        if path.is_absolute():
            return str(path) if path.exists() else None
        candidates = (
            PROJECT_ROOT / raw,
            PROJECT_ROOT / "data" / raw,
            PROJECT_ROOT / "data" / "assets" / raw,
            FRONTEND_ROOT / raw,
        )
        for candidate in candidates:
            if candidate.exists():
                return str(candidate)
        # Fallback: URL через backend /media
        relative = raw.lstrip("/")
        for prefix in ("data/assets/", "assets/"):
            if relative.startswith(prefix):
                relative = relative[len(prefix):]
                break
        from main import get_api_client
        client = get_api_client()
        base_url = client.base_url if client else "http://127.0.0.1:8000/api/v1"
        media_base = base_url.rsplit("/api/", 1)[0] + "/media"
        return f"{media_base}/{relative}"

    def confirm_select(self):
        """Кнопка «Выбрать для сборки» на экране."""
        app = MDApp.get_running_app()
        subtype = getattr(self, "_subtype", "")
        # В каталоге кулеры приходят как "air-cooler"/"aio-cooler", а в сборке
        # и в API они называются air_cooler/aio_cooler. Без этого перевода
        # охлаждение не попадало в сборку.
        backend_key = {
            "air-cooler": "air_cooler",
            "aio-cooler": "aio_cooler",
            "cooler": (
                "aio_cooler" if subtype == "aio-cooler" else "air_cooler"
            ),
        }.get(self.category, self.category)
        app.select_component(backend_key, self.item_data)
