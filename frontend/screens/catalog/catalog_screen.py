
from concurrent.futures import ThreadPoolExecutor

from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.image import AsyncImage
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel

EXECUTOR = ThreadPoolExecutor(max_workers=2)

CATEGORY_ENDPOINTS = {
    "cpu": [("cpus", "Процессоры")],
    "gpu": [("gpus", "Видеокарты")],
    "motherboard": [("motherboards", "Материнские платы")],
    "ram": [("ram", "Оперативная память")],
    "storage": [("storage", "Накопители")],
    "psu": [("psus", "Блоки питания")],
    "case": [("cases", "Корпуса")],
    "cooler": [
        ("air-coolers", "Воздушные кулеры"),
        ("aio-coolers", "СЖО"),
    ],
}


class CatalogScreen(MDScreen):
    category = ""
    subtype = ""
    loading = False
    offset = 0
    limit = 50
    total = 0

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.api_client = None
        Clock.schedule_once(self._delayed_init, 0.5)

    def _delayed_init(self, dt):
        from main import get_api_client
        self.api_client = get_api_client()

    def open_category(self, category: str, subtype: str = ""):
        self.category = category
        self.subtype = subtype
        self.offset = 0
        self.total = 0
        self.ids.items_container.clear_widgets()
        self.ids.status_label.text = "Загрузка каталога..."
        self.load_catalog()


    def load_catalog(self):
        if self.loading:
            return

        endpoints = CATEGORY_ENDPOINTS.get(self.category)

        if self.subtype == "air-cooler":
            endpoints = [("air-coolers", "Воздушные кулеры")]
        elif self.subtype == "aio-cooler":
            endpoints = [("aio-coolers", "СЖО")]

        if not endpoints:
            self.ids.status_label.text = "Неизвестная категория."
            return

        self.loading = True
        self.ids.status_label.text = "Загрузка каталога..."

        future = EXECUTOR.submit(
            self._fetch_items,
            endpoints,
            self.offset,
            self.subtype,
        )
        future.add_done_callback(
            lambda result: Clock.schedule_once(
                lambda dt: self._show_result(result), 0
            )
        )



    def _fetch_items(self, endpoints, offset, subtype=""):
        combined_items = []
        total = 0

        for endpoint, _title in endpoints:
            data = self.api_client.get_catalog(
                category=endpoint,
                limit=self.limit,
                offset=offset,
            )
            combined_items.extend(data.get("items", []))
            total += data.get("pagination", {}).get("total", 0)
    
        # Фильтрация накопителей по полю category из JSON
        storage_categories = {
            "m2-ssd": "M2_SSD",
            "sata-ssd": "SATA_SSD",
            "hdd": "HDD",
        }
    
        if self.category == "storage" and subtype in storage_categories:
            target_category = storage_categories[subtype]
    
            combined_items = [
                item
                for item in combined_items
                if item.get("category") == target_category
            ]
    
            total = len(combined_items)
    
        return combined_items, total
    
    def _show_result(self, future):
        self.loading = False

        try:
            items, total = future.result()
        except Exception as exc:
            self.ids.status_label.text = f"Ошибка загрузки: {exc}"
            return

        self.total = total

        if not items and self.offset == 0:
            self.ids.status_label.text = "В этой категории пока нет товаров."
            return

        for item in items:
            self.ids.items_container.add_widget(
                self.create_item_card(item)
            )

        shown = len(self.ids.items_container.children)
        self.ids.status_label.text = (
            f"Найдено: {self.total}. Загружено: {shown}"
        )

    def create_item_card(self, item):
        card = MDCard(
            style="outlined",
            size_hint_y=None,
            height=dp(112),
            padding=dp(10),
            radius=dp(12),
        )

        content = MDBoxLayout(
            orientation="horizontal",
            spacing=dp(12),
        )

        card.bind(
            on_release=lambda instance, selected=item:
                self.select_item(selected)
        )

        image_path = item.get("image_path")
        if image_path and str(image_path).startswith(
            ("http://", "https://")
        ):
            content.add_widget(
                AsyncImage(
                    source=image_path,
                    size_hint=(None, 1),
                    width=dp(88),
                )
            )

        details = MDBoxLayout(
            orientation="vertical",
            spacing=dp(4),
        )

        details.add_widget(
            MDLabel(
                text=item.get("name") or "Без названия",
                bold=True,
                adaptive_height=True,
                shorten=True,
                shorten_from="right",
            )
        )

        manufacturer = item.get("manufacturer")
        if manufacturer:
            details.add_widget(
                MDLabel(
                    text=str(manufacturer),
                    theme_text_color="Secondary",
                    adaptive_height=True,
                )
            )

        price = item.get("price")
        price_text = (
            f"{price} ₽"
            if price is not None
            else "Цена не указана"
        )

        details.add_widget(
            MDLabel(
                text=price_text,
                adaptive_height=True,
            )
        )

        content.add_widget(details)
        card.add_widget(content)

        return card

    def select_item(self, item):
        # Обычные категории называются так же, как в API. Исключение - кулеры:
        # в каталоге это одна категория "cooler", а в API два отдельных типа.
        backend_key = self.category
        if self.category == "cooler":
            backend_key = (
                "aio_cooler" if self.subtype == "aio-cooler" else "air_cooler"
            )

        app = MDApp.get_running_app()
        app.select_component(backend_key, item)

    def load_more(self):
        if self.loading or self.offset + self.limit >= self.total:
            return

        self.offset += self.limit
        self.load_catalog()
