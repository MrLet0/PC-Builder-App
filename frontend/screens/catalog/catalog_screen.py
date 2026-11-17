
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from kivy.clock import Clock
from kivy.metrics import dp
from kivy.properties import BooleanProperty, NumericProperty, StringProperty
from kivy.uix.image import AsyncImage
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDIcon, MDLabel
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.screen import MDScreen

from screens.catalog.catalog_specs import SPEC_ORDER, specs_for_item

EXECUTOR = ThreadPoolExecutor(max_workers=2)

# Размер страницы каталога: данные грузятся частями, а не все сразу.
PAGE_SIZE = 20

# Сколько карточек строить за один кадр. Построение виджетов дорогое, поэтому
# список наполняется порциями и интерфейс остаётся отзывчивым.
CARDS_PER_FRAME = 4

# Поля, по которым сервер умеет сортировать каталог.
SORT_FIELDS = [
    ("", "По умолчанию"),
    ("name", "Название"),
    ("price", "Цена"),
    ("manufacturer", "Производитель"),
]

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

STORAGE_CATEGORIES = {
    "m2-ssd": "M2_SSD",
    "sata-ssd": "SATA_SSD",
    "hdd": "HDD",
}

PROJECT_ROOT = Path(__file__).resolve().parents[3]
FRONTEND_ROOT = Path(__file__).resolve().parents[2]


class CatalogScreen(MDScreen):
    category = StringProperty("")
    subtype = StringProperty("")
    loading = BooleanProperty(False)
    total = NumericProperty(0)
    loaded = NumericProperty(0)
    search_text = StringProperty("")
    sort_by = StringProperty("")
    sort_order = StringProperty("asc")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.api_client = None
        self.active_filters: dict[str, set] = {}
        self.available_filters: list[dict] = []
        self._request_id = 0
        self._filters_request_id = 0
        self._sort_menu = None
        # Очередь карточек, которые ещё не добавлены на экран.
        self._pending_items: list[dict] = []
        self._pending_request_id = 0
        Clock.schedule_once(self._delayed_init, 0.5)

    def _delayed_init(self, dt):
        from main import get_api_client
        self.api_client = get_api_client()

    def _ensure_api_client(self):
        if self.api_client is None:
            from main import get_api_client
            self.api_client = get_api_client()

    def _endpoints(self):
        endpoints = CATEGORY_ENDPOINTS.get(self.category)

        if self.subtype == "air-cooler":
            endpoints = [("air-coolers", "Воздушные кулеры")]
        elif self.subtype == "aio-cooler":
            endpoints = [("aio-coolers", "СЖО")]

        return endpoints or []

    def _filter_endpoint(self):
        if self.category == "cooler":
            if self.subtype == "air-cooler":
                return "air-coolers"
            if self.subtype == "aio-cooler":
                return "aio-coolers"
            return None

        endpoints = CATEGORY_ENDPOINTS.get(self.category)
        return endpoints[0][0] if endpoints else None

    def prepare_category(self, category: str, subtype: str = ""):
        """Готовит экран к показу: сбрасывает состояние и включает надпись о загрузке.

        Вызывается до переключения экрана, чтобы пользователь сразу увидел
        «Загрузка каталога…», а не пустой список. Сеть здесь не трогается.
        """
        self.category = category
        self.subtype = subtype
        self.total = 0
        self.loaded = 0
        self.loading = True
        self.active_filters = {}
        self.search_text = ""
        self.sort_by = ""
        self.sort_order = "asc"

        # Сбрасываем элементы управления поиска и сортировки.
        if "search_field" in self.ids:
            self.ids.search_field.text = ""
        if "sort_button" in self.ids:
            self.ids.sort_button.icon = "sort-alphabetical-ascending"

        # Для подкатегорий накопителей сразу включаем соответствующий фильтр.
        if category == "storage" and subtype in STORAGE_CATEGORIES:
            self.active_filters["category"] = {STORAGE_CATEGORIES[subtype]}

        self.ids.items_container.clear_widgets()
        self.ids.status_label.text = "Загрузка каталога…"
        self._update_more_button()

    def load_category(self):
        """Запускает загрузку данных для уже открытого экрана категории."""
        self.load_filters()
        self.load_catalog()

    # ---------- Поиск и сортировка ----------
    def apply_search(self, text: str):
        """Применяет поисковый запрос (серверный поиск)."""
        self.search_text = (text or "").strip()
        self.reload_catalog()

    def open_sort_menu(self):
        """Открывает меню выбора поля и направления сортировки."""
        items = []
        for field, title in SORT_FIELDS:
            for order, icon in (("asc", "arrow-up"), ("desc", "arrow-down")):
                items.append({
                    "text": title,
                    "leading_icon": icon,
                    "on_release": lambda f=field, o=order: self.set_sort(f, o),
                })

        self._sort_menu = MDDropdownMenu(
            caller=self.ids.sort_button,
            items=items,
            width=dp(220),
        )
        self._sort_menu.open()

    def set_sort(self, field: str, order: str):
        if self._sort_menu is not None:
            self._sort_menu.dismiss()
            self._sort_menu = None
        self.sort_by = field
        self.sort_order = order
        self.ids.sort_button.icon = (
            "sort-alphabetical-descending"
            if order == "desc"
            else "sort-alphabetical-ascending"
        )
        self.reload_catalog()

    # ---------- Фильтры ----------
    def load_filters(self):
        self._ensure_api_client()
        endpoint = self._filter_endpoint()
        self.available_filters = []
        self._filters_request_id += 1
        request_id = self._filters_request_id

        if not endpoint or self.api_client is None:
            return

        future = EXECUTOR.submit(self.api_client.get_catalog_filters, endpoint)
        future.add_done_callback(
            lambda result: Clock.schedule_once(
                lambda dt: self._show_filters(result, request_id), 0
            )
        )

    def _show_filters(self, future, request_id: int):
        # Ответ устаревшего запроса (пользователь уже открыл другую категорию).
        if request_id != self._filters_request_id:
            return

        try:
            data = future.result()
        except Exception:
            return

        self.available_filters = data.get("filters", []) if data else []

        # Если экран фильтров уже открыт, обновляем его данные.
        filters_screen = self._filters_screen()
        if filters_screen is not None and self.manager.current == "filters":
            filters_screen.refresh()

    def _filters_screen(self):
        if self.manager is None or not self.manager.has_screen("filters"):
            return None
        return self.manager.get_screen("filters")

    def open_filters(self):
        filters_screen = self._filters_screen()
        if filters_screen is None:
            return

        filters_screen.open_for(self)
        self.manager.current = "filters"

    def apply_filters(self, filters: dict[str, set]):
        self.active_filters = {
            field: set(values)
            for field, values in filters.items()
            if values
        }
        self.reload_catalog()

    def _filters_for_request(self):
        return {
            field: sorted(values, key=lambda value: str(value))
            for field, values in self.active_filters.items()
            if values
        }

    # ---------- Загрузка каталога ----------
    def load_catalog(self, append: bool = False):
        self._ensure_api_client()
        endpoints = self._endpoints()

        if not endpoints:
            self.loading = False
            self.ids.status_label.text = "Неизвестная категория."
            return

        if self.api_client is None:
            self.loading = False
            self.ids.status_label.text = "Клиент API ещё не готов."
            return

        self.loading = True
        if not append:
            self.ids.status_label.text = "Загрузка каталога…"
            self.loaded = 0
            self.total = 0
        self._request_id += 1
        request_id = self._request_id
        filters = self._filters_for_request()
        offset = self.loaded if append else 0

        future = EXECUTOR.submit(
            self._fetch_items,
            endpoints,
            filters,
            self.search_text,
            self.sort_by,
            self.sort_order,
            PAGE_SIZE,
            offset,
        )
        future.add_done_callback(
            lambda result: Clock.schedule_once(
                lambda dt: self._show_result(result, request_id, append), 0
            )
        )

    def _fetch_items(self, endpoints, filters, search, sort_by, order,
                     limit, offset):
        combined_items = []
        total = 0

        for endpoint, _title in endpoints:
            data = self.api_client.get_catalog(
                category=endpoint,
                search=search or None,
                sort_by=sort_by or None,
                order=order,
                filters=filters,
                limit=limit,
                offset=offset,
            )
            combined_items.extend(data.get("items", []))
            total += data.get("total", 0)

        return combined_items, total

    def load_more(self):
        """Догружает следующую страницу каталога."""
        if self.loading or self.loaded >= self.total:
            return
        self.load_catalog(append=True)

    def _show_result(self, future, request_id: int, append: bool = False):
        # Ответ устаревшего запроса (сменилась категория или фильтр).
        if request_id != self._request_id:
            return

        try:
            items, total = future.result()
        except Exception as exc:
            self.loading = False
            self.ids.status_label.text = f"Ошибка загрузки: {exc}"
            return

        self.total = total
        if not append:
            self.ids.items_container.clear_widgets()

        if not items and not append:
            self.loading = False
            self.loaded = 0
            self.ids.status_label.text = "По выбранным фильтрам товаров не найдено."
            self._update_more_button()
            return

        # Карточки строятся порциями по кадрам: десятки виджетов за один кадр
        # подвешивают интерфейс на телефоне, и экран выглядит зависшим.
        self._pending_items = list(items)
        self._pending_request_id = request_id
        self._render_chunk()

    def _render_chunk(self):
        """Добавляет следующую порцию карточек и обновляет надпись статуса."""
        if self._pending_request_id != self._request_id:
            # Пока карточки строились, пользователь сменил категорию.
            self._pending_items = []
            return

        chunk = self._pending_items[: CARDS_PER_FRAME]
        del self._pending_items[: CARDS_PER_FRAME]

        for item in chunk:
            self.ids.items_container.add_widget(self.create_item_card(item))

        self.loaded = len(self.ids.items_container.children)

        if self._pending_items:
            self.ids.status_label.text = (
                f"Загрузка каталога… показано {self.loaded} из {self.total}"
            )
            Clock.schedule_once(lambda dt: self._render_chunk(), 0)
            return

        self.loading = False
        self._update_more_button()
        self._update_status_text()

    def _update_status_text(self):
        """Итоговая надпись: сколько найдено, показано, с учётом фильтров."""
        active_count = sum(len(values) for values in self.active_filters.values())
        suffix = f" · Фильтров: {active_count}" if active_count else ""
        if self.search_text:
            suffix += f" · Поиск: «{self.search_text}»"
        self.ids.status_label.text = (
            f"Найдено: {self.total} · Показано: {self.loaded}{suffix}"
        )

    def _update_more_button(self):
        """Показывает кнопку «Показать ещё», пока есть непрогруженные данные."""
        has_more = self.loaded < self.total
        button = self.ids.more_button
        button.height = dp(48) if has_more else 0
        button.opacity = 1 if has_more else 0
        button.disabled = not has_more

    def reload_catalog(self):
        self.total = 0
        self.loaded = 0
        self.ids.items_container.clear_widgets()
        self.load_catalog()

    # ---------- Карточки товаров ----------
    def create_item_card(self, item):
        card = MDCard(
            style="outlined",
            size_hint_y=None,
            adaptive_height=True,
            padding=dp(12),
            radius=dp(12),
        )

        content = MDBoxLayout(
            orientation="vertical",
            spacing=dp(8),
            adaptive_height=True,
        )

        top = MDBoxLayout(
            orientation="horizontal",
            spacing=dp(12),
            adaptive_height=True,
        )
        top.add_widget(self._create_image_widget(item.get("image_path")))

        # Название, производитель и цена центрируются по высоте фото: без этого
        # они прижимаются к верхнему краю и в карточке остаётся пустота снизу.
        header = MDBoxLayout(
            orientation="vertical",
            spacing=dp(2),
            adaptive_height=True,
            size_hint_y=None,
            pos_hint={"center_y": 0.5},
        )
        header.add_widget(
            MDLabel(
                text=item.get("name") or "Без названия",
                bold=True,
                adaptive_height=True,
            )
        )

        manufacturer = item.get("manufacturer")
        if manufacturer:
            header.add_widget(
                MDLabel(
                    text=str(manufacturer),
                    theme_text_color="Secondary",
                    font_size="13sp",
                    adaptive_height=True,
                )
            )

        header.add_widget(
            MDLabel(
                text=self._format_price(item.get("price")),
                font_size="14sp",
                adaptive_height=True,
            )
        )

        top.add_widget(header)
        content.add_widget(top)

        spec_category = self._spec_category(item)
        for label, value in specs_for_item(item, spec_category):
            row = MDBoxLayout(
                orientation="horizontal",
                spacing=dp(8),
                adaptive_height=True,
            )
            row.add_widget(
                MDLabel(
                    text=f"{label}:",
                    font_size="12sp",
                    theme_text_color="Secondary",
                    size_hint_x=0.42,
                    adaptive_height=True,
                )
            )
            row.add_widget(
                MDLabel(
                    text=value,
                    font_size="12sp",
                    size_hint_x=0.58,
                    adaptive_height=True,
                )
            )
            content.add_widget(row)

        card.add_widget(content)
        card.bind(
            on_release=lambda instance, selected=item:
                self.select_item(selected)
        )

        return card

    def _spec_category(self, item: dict) -> str:
        if self.category == "cooler":
            return "aio_cooler" if "radiator_size_mm" in item else "air_cooler"
        return self.category if self.category in SPEC_ORDER else ""

    def _format_price(self, price) -> str:
        if price is None:
            return "Цена не указана"
        try:
            number = float(price)
        except (TypeError, ValueError):
            return f"{price} ₽"
        return f"{number:,.0f}".replace(",", " ") + " ₽"

    def _create_image_widget(self, image_path):
        container = MDBoxLayout(
            orientation="vertical",
            spacing=dp(2),
            size_hint=(None, None),
            size=(dp(112), dp(112)),
            pos_hint={"center_y": 0.5},
        )

        source = self._resolve_image_source(image_path)
        if not source:
            self._fill_image_placeholder(container)
            return container

        image = AsyncImage(
            source=source,
            size_hint=(1, 1),
            fit_mode="contain",
        )
        # Если файла по пути ещё нет, показываем заглушку вместо пустого места.
        image.bind(
            on_error=lambda instance, *args:
                self._fill_image_placeholder(container)
        )
        container.add_widget(image)
        return container

    def _fill_image_placeholder(self, container):
        container.clear_widgets()
        container.add_widget(
            MDIcon(
                icon="image-off-outline",
                font_size="32sp",
                pos_hint={"center_x": 0.5},
            )
        )
        container.add_widget(
            MDLabel(
                text="Нет фото",
                font_size="11sp",
                halign="center",
                theme_text_color="Secondary",
            )
        )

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

        # Если файла нет локально, пробуем получить его с backend по /media.
        relative = raw.lstrip("/")
        for prefix in ("data/assets/", "assets/"):
            if relative.startswith(prefix):
                relative = relative[len(prefix):]
                break

        return f"{self._media_base_url()}/{relative}"

    def _media_base_url(self) -> str:
        base_url = (
            self.api_client.base_url
            if self.api_client
            else "http://127.0.0.1:8000/api/v1"
        )
        return base_url.rsplit("/api/", 1)[0] + "/media"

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

