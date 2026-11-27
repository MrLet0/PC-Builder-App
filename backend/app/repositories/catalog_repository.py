from decimal import Decimal, InvalidOperation

from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.models.catalog import CPU, GPU, Motherboard, RAM, Storage, PSU, PCCase, AirCooler, AIOCooler

CATALOG_MODELS = {
    "cpu": CPU, "gpu": GPU, "motherboard": Motherboard, "ram": RAM,
    "storage": Storage, "psu": PSU, "case": PCCase,
    "air_cooler": AirCooler, "aio_cooler": AIOCooler
}

# Поля, которые возвращаются в листинге каталога.
# Остальные колонки не выбираются, чтобы не перегружать сеть и БД.
LIST_FIELDS = ["id", "name", "manufacturer", "price", "image_path"]
# Для storage дополнительно нужны type и category — они участвуют в
# определении подкатегории и отображаются в характеристиках.
LIST_FIELDS_STORAGE = LIST_FIELDS + ["type", "category"]

# Поля, доступные для фильтрации в каталоге. Список ограничен намеренно:
# произвольные query-параметры в SQL не попадают.
# array=True означает, что колонка хранит массив PostgreSQL и фильтр
# проверяет пересечение значений.
FILTER_FIELDS = {
    "cpu": [
        {"field": "manufacturer", "label": "Производитель"},
        {"field": "socket", "label": "Сокет"},
        {"field": "cores", "label": "Ядра"},
        {"field": "threads", "label": "Потоки"},
        {"field": "tdp_watts", "label": "TDP, Вт"},
        {"field": "memory_type", "label": "Тип памяти", "array": True},
        {"field": "release_year", "label": "Год выпуска"},
        {"field": "architecture", "label": "Архитектура"},
        {"field": "unlocked", "label": "Разблокированный множитель"},
    ],
    "gpu": [
        {"field": "manufacturer", "label": "Производитель"},
        {"field": "vram_gb", "label": "Видеопамять, ГБ"},
        {"field": "pcie_version", "label": "PCIe"},
        {"field": "memory_type", "label": "Тип памяти"},
        {"field": "release_year", "label": "Год выпуска"},
        {"field": "series", "label": "Серия"},
        {"field": "chip_name", "label": "Чип"},
    ],
    "motherboard": [
        {"field": "manufacturer", "label": "Производитель"},
        {"field": "socket", "label": "Сокет"},
        {"field": "chipset", "label": "Чипсет"},
        {"field": "form_factor", "label": "Форм-фактор"},
        {"field": "ram_type", "label": "Тип памяти"},
        {"field": "ram_slots", "label": "Слотов RAM"},
        {"field": "wifi", "label": "Wi-Fi"},
        {"field": "bluetooth", "label": "Bluetooth"},
        {"field": "supports_cpu_overclocking", "label": "Разгон CPU"},
        {"field": "supported_cpu_architectures", "label": "Архитектуры CPU", "array": True},
        {"field": "supported_storage_form_factors", "label": "Форм-факторы накопителей", "array": True},
    ],
    "ram": [
        {"field": "manufacturer", "label": "Производитель"},
        {"field": "type", "label": "Тип памяти"},
        {"field": "modules", "label": "Модулей"},
        {"field": "capacity_gb", "label": "Объём, ГБ"},
        {"field": "speed_mhz", "label": "Частота, МГц"},
    ],
    "storage": [
        {"field": "manufacturer", "label": "Производитель"},
        {"field": "category", "label": "Категория"},
        {"field": "interface", "label": "Интерфейс"},
        {"field": "form_factor", "label": "Форм-фактор"},
        {"field": "capacity_gb", "label": "Объём, ГБ"},
        {"field": "protocol", "label": "Протокол"},
        {"field": "pcie_generation", "label": "Поколение PCIe"},
    ],
    "psu": [
        {"field": "manufacturer", "label": "Производитель"},
        {"field": "wattage", "label": "Мощность, Вт"},
        {"field": "efficiency_rating", "label": "Сертификат эффективности"},
        {"field": "modular", "label": "Модульность"},
        {"field": "form_factor", "label": "Форм-фактор"},
        {"field": "atx_version", "label": "Версия ATX"},
    ],
    "case": [
        {"field": "manufacturer", "label": "Производитель"},
        {"field": "psu_form_factor", "label": "Форм-фактор БП"},
        {"field": "side_panel_type", "label": "Боковая панель"},
        {"field": "included_fans_count", "label": "Вентиляторов в комплекте"},
        {"field": "supported_form_factors", "label": "Форм-факторы плат", "array": True},
    ],
    "air_cooler": [
        {"field": "manufacturer", "label": "Производитель"},
        {"field": "supported_sockets", "label": "Поддерживаемые сокеты", "array": True},
        {"field": "height_mm", "label": "Высота, мм"},
        {"field": "max_tdp_watts", "label": "Макс. TDP, Вт"},
        {"field": "fan_size_mm", "label": "Размер вентилятора, мм"},
        {"field": "lighting_type", "label": "Подсветка"},
    ],
    "aio_cooler": [
        {"field": "manufacturer", "label": "Производитель"},
        {"field": "supported_sockets", "label": "Поддерживаемые сокеты", "array": True},
        {"field": "radiator_size_mm", "label": "Размер радиатора, мм"},
        {"field": "fan_count", "label": "Количество вентиляторов"},
        {"field": "fan_size_mm", "label": "Размер вентилятора, мм"},
        {"field": "lighting_type", "label": "Подсветка"},
        {"field": "max_tdp_watts", "label": "Макс. TDP, Вт"},
    ],
}

_INVALID = object()


class CatalogRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_category(self, category: str,
                        search: str | None = None, sort_by: str | None = None,
                        order: str = "asc",
                        filters: dict[str, list[str]] | None = None,
                        limit: int | None = None,
                        offset: int = 0) -> tuple[list, int]:
        model = CATALOG_MODELS.get(category)
        if not model:
            return [], 0

        # ── 1. Подсчёт общего количества (нужны все строки) ──
        count_query = self.db.query(model)
        if search:
            count_query = count_query.filter(or_(
                model.name.ilike(f"%{search}%"),
                model.manufacturer.ilike(f"%{search}%")
            ))
        count_query = self._apply_filters(count_query, model, category, filters)
        total = count_query.count()

        # ── 2. Выборка только нужных полей ──
        if category == "storage":
            columns = [getattr(model, f) for f in LIST_FIELDS_STORAGE]
        else:
            columns = [getattr(model, f) for f in LIST_FIELDS]

        list_query = self.db.query(*columns)
        if search:
            list_query = list_query.filter(or_(
                model.name.ilike(f"%{search}%"),
                model.manufacturer.ilike(f"%{search}%")
            ))
        list_query = self._apply_filters(list_query, model, category, filters)

        if sort_by and hasattr(model, sort_by):
            sort_column = getattr(model, sort_by)
            list_query = list_query.order_by(
                sort_column.desc() if order == "desc" else sort_column.asc()
            )
        else:
            list_query = list_query.order_by(model.id.asc())
        if offset:
            list_query = list_query.offset(offset)
        if limit is not None:
            list_query = list_query.limit(limit)

        rows = list_query.all()
        items_dict = [
            {col.key: value for col, value in zip(columns, row)}
            for row in rows
        ]

        return items_dict, total

    def _apply_filters(self, query, model, category: str, filters: dict[str, list[str]] | None):
        if not filters:
            return query

        allowed = {
            definition["field"]: definition
            for definition in FILTER_FIELDS.get(category, [])
        }

        for field, raw_values in filters.items():
            definition = allowed.get(field)
            if not definition:
                continue

            column = getattr(model, field, None)
            if column is None:
                continue

            values = [value for value in raw_values if value not in (None, "")]
            if not values:
                continue

            if definition.get("array"):
                # Для массивов достаточно совпадения хотя бы одного значения.
                query = query.filter(or_(*(column.any(value) for value in values)))
            else:
                coerced = [self._coerce_filter_value(value, column) for value in values]
                coerced = [value for value in coerced if value is not _INVALID]
                if coerced:
                    query = query.filter(column.in_(coerced))

        return query

    def _coerce_filter_value(self, value, column):
        try:
            python_type = column.type.python_type
        except (AttributeError, NotImplementedError):
            return str(value)

        try:
            if python_type is bool:
                return str(value).strip().lower() in ("1", "true", "yes", "да")
            if python_type is int:
                return int(value)
            if python_type is float:
                return float(value)
            if python_type is Decimal:
                return Decimal(str(value))
            if python_type is str:
                return str(value)
            return python_type(value)
        except (TypeError, ValueError, InvalidOperation):
            return _INVALID

    def get_filter_options(self, category: str) -> list[dict]:
        model = CATALOG_MODELS.get(category)
        if not model:
            return []

        options = []
        for definition in FILTER_FIELDS.get(category, []):
            column = getattr(model, definition["field"], None)
            if column is None:
                continue

            values = self._distinct_values(column, bool(definition.get("array")))
            if not values:
                continue

            options.append({
                "field": definition["field"],
                "label": definition["label"],
                "type": "array" if definition.get("array") else self._type_name(column),
                "values": values,
            })

        return options

    def _distinct_values(self, column, is_array: bool) -> list:
        if is_array:
            rows = self.db.query(column).filter(column.isnot(None)).all()
            values = {
                str(item)
                for (row_value,) in rows
                if row_value
                for item in row_value
            }
            return sorted(values, key=str.casefold)[:100]

        rows = self.db.query(column).filter(column.isnot(None)).distinct().all()
        values = [row_value for (row_value,) in rows]
        return self._sort_filter_values(values)[:100]

    @staticmethod
    def _sort_filter_values(values: list) -> list:
        try:
            return sorted(values)
        except TypeError:
            return sorted(values, key=lambda value: str(value).casefold())

    @staticmethod
    def _type_name(column) -> str:
        try:
            python_type = column.type.python_type
        except (AttributeError, NotImplementedError):
            return "string"
        if python_type is bool:
            return "bool"
        if python_type is int:
            return "int"
        if python_type in (float, Decimal):
            return "number"
        return "string"

    def get_all(self, category: str) -> list:
        """Все позиции категории.

        Нужно подбору сборок: генератору требуется полный набор вариантов,
        а не страница каталога с limit/offset.
        """
        model = CATALOG_MODELS.get(category)
        if model is None:
            return []
        return self.db.query(model).order_by(model.id.asc()).all()

    def get_component_by_id(self, category: str, component_id: int):
        model = CATALOG_MODELS.get(category)
        return self.db.query(model).filter(model.id == component_id).first() if model else None

    def get_by_id(self, category: str, component_id: int):
        """Полная информация о компоненте — все поля модели."""
        model = CATALOG_MODELS.get(category)
        if model is None:
            return None
        return self.db.query(model).filter(model.id == component_id).first()

    def get_components_by_ids(self, components: dict[str, int]) -> dict:
        result = {}
        for category, component_id in components.items():
            component = self.get_component_by_id(category, component_id)
            if component:
                result[category] = component
        return result

    def get_components_bulk(self, ids_by_category: dict[str, set[int]]) -> dict[str, dict[int, object]]:
        """Загружает комплектующие пачкой: {тип: {id: объект}}.

        Нужно для списка сборок, чтобы не делать отдельный запрос на каждую
        комплектующую каждой сборки.
        """
        result: dict[str, dict[int, object]] = {}
        for category, ids in ids_by_category.items():
            model = CATALOG_MODELS.get(category)
            if model is None or not ids:
                continue
            rows = self.db.query(model).filter(model.id.in_(ids)).all()
            result[category] = {row.id: row for row in rows}
        return result
