"""Экран замены комплектующего с пересчётом сборки."""

from threading import Thread

from kivy.clock import Clock
from kivy.properties import (
    BooleanProperty,
    ListProperty,
    NumericProperty,
    ObjectProperty,
    StringProperty,
)
from kivymd.app import MDApp
from kivymd.uix.card import MDCard
from kivymd.uix.progressindicator import (  # noqa: F401 — регистрирует класс для KV
    MDCircularProgressIndicator,
)
from kivymd.uix.screen import MDScreen

from recommend_store import recommend_store
from recommend_utils import (
    bullet_text,
    component_title,
    format_price,
    show_snackbar,
    status_color,
    status_text,
)


class AlternativeCard(MDCard):
    screen = ObjectProperty(None)
    index = NumericProperty(0)
    title = StringProperty("")
    price_text = StringProperty("")
    delta_text = StringProperty("")
    status_text = StringProperty("")
    status_color = ListProperty([0.6, 0.6, 0.6, 1])
    notes_text = StringProperty("")
    compatible = BooleanProperty(True)
    over_budget = BooleanProperty(False)

    def apply(self):
        if self.screen is not None:
            self.screen.apply_alternative(self.index)


class RecommendReplaceScreen(MDScreen):
    title = StringProperty("Замена комплектующего")
    current_text = StringProperty("")
    status = StringProperty("")
    error = StringProperty("")
    loading = BooleanProperty(False)
    applying = BooleanProperty(False)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._alternatives = []

    def on_pre_enter(self, *args):
        self.start()

    def start(self):
        build = recommend_store.get_build(recommend_store.replace_index)
        target = recommend_store.replace_target
        if not build or not target:
            MDApp.get_running_app().back()
            return

        current = next(
            (
                component for component in build.get("components") or []
                if component.get("component_type") == target
                or (
                    target == "cooler"
                    and component.get("component_type") in ("air_cooler", "aio_cooler")
                )
            ),
            None,
        )
        self.title = f"Замена: {component_title(target)}"
        self.current_text = (
            f"Сейчас: {current.get('name') or '—'} · "
            f"{format_price(current.get('price'))}"
            if current
            else "Текущее комплектующее не найдено"
        )

        self.error = ""
        self.status = "Подбираем альтернативы…"
        self.loading = True
        self._alternatives = []
        self.ids.alternatives_container.clear_widgets()

        Thread(target=self._load_worker, args=(build, target), daemon=True).start()

    def _load_worker(self, build, target):
        try:
            from main import get_api_client

            data = get_api_client().get_replacement_alternatives(
                recommend_store.components_map(recommend_store.replace_index),
                target,
                scenario=build.get("scenario"),
                budget=recommend_store.budget,
                limit=20,
            )
        except Exception as exc:
            Clock.schedule_once(lambda dt: self._on_error(str(exc)), 0)
            return
        Clock.schedule_once(lambda dt: self._on_loaded(data or {}), 0)

    def _on_loaded(self, data: dict):
        self.loading = False
        self._alternatives = list(data.get("alternatives") or [])
        self.status = (
            f"Найдено вариантов: {len(self._alternatives)}"
            if self._alternatives
            else "Подходящих альтернатив не найдено"
        )

        container = self.ids.alternatives_container
        container.clear_widgets()
        for index, item in enumerate(self._alternatives):
            container.add_widget(self._create_card(index, item))

    def _create_card(self, index: int, item: dict) -> AlternativeCard:
        component = item.get("component") or {}
        delta = float(item.get("price_delta") or 0)
        if delta > 0:
            delta_text = f"Дороже на {format_price(delta)}"
        elif delta < 0:
            delta_text = f"Дешевле на {format_price(abs(delta))}"
        else:
            delta_text = "Цена не изменится"

        status = item.get("compatibility_status")
        notes = list(item.get("notes") or [])
        if item.get("over_budget"):
            notes.append("Не помещается в бюджет")

        return AlternativeCard(
            screen=self,
            index=index,
            title=component.get("name") or "Без названия",
            price_text=format_price(component.get("price")),
            delta_text=f"{delta_text} · итого {format_price(item.get('total_price'))}",
            status_text=status_text(status),
            status_color=status_color(status),
            notes_text=bullet_text(notes, "Без замечаний"),
            compatible=bool(item.get("compatible")),
            over_budget=bool(item.get("over_budget")),
        )

    def _on_error(self, message: str):
        self.loading = False
        self.status = ""
        self.error = f"Не удалось получить альтернативы: {message}"

    # ---------- Применение замены ----------

    def apply_alternative(self, index: int):
        if self.applying:
            return
        if not (0 <= index < len(self._alternatives)):
            return
        alternative = self._alternatives[index]
        if not alternative.get("compatible"):
            show_snackbar("Этот вариант несовместим со сборкой")
            return

        build = recommend_store.get_build(recommend_store.replace_index)
        if not build:
            return

        components = dict(
            recommend_store.components_map(recommend_store.replace_index)
        )
        target = recommend_store.replace_target
        component = alternative.get("component") or {}
        component_type = component.get("component_type")
        component_id = component.get("component_id")
        if not component_type or component_id is None:
            return

        if target == "cooler":
            components.pop("air_cooler", None)
            components.pop("aio_cooler", None)
            components[component_type] = int(component_id)
        else:
            components[target] = int(component_id)

        self.applying = True
        self.status = "Пересчитываем сборку…"
        Thread(
            target=self._apply_worker,
            args=(components, build.get("scenario") or "balanced"),
            daemon=True,
        ).start()

    @staticmethod
    def _compare_payload(new_build: dict) -> list[dict]:
        """Сравнение с учётом ещё не сохранённой замены."""
        payload = []
        for index, build in enumerate(recommend_store.builds):
            if index == recommend_store.replace_index:
                build = new_build
            scenario = build.get("scenario")
            components = {}
            for component in build.get("components") or []:
                component_type = component.get("component_type")
                component_id = component.get("component_id")
                if component_type and component_id is not None:
                    components[component_type] = int(component_id)
            if scenario and components:
                payload.append({"scenario": scenario, "components": components})
        return payload

    def _apply_worker(self, components, scenario):
        try:
            from main import get_api_client

            client = get_api_client()
            data = client.evaluate_recommended_build(
                components, scenario, recommend_store.budget
            )
            new_build = (data or {}).get("build")
            if not new_build:
                raise ValueError("Сервер не вернул сборку")
            comparison = None
            try:
                comparison = client.compare_recommended_builds(
                    self._compare_payload(new_build),
                    recommend_store.budget,
                )
            except Exception:
                comparison = None
        except Exception as exc:
            Clock.schedule_once(lambda dt: self._on_apply_error(str(exc)), 0)
            return

        Clock.schedule_once(
            lambda dt: self._on_applied(new_build, comparison), 0
        )

    def _on_applied(self, new_build: dict, comparison: dict | None):
        self.applying = False
        recommend_store.update_build(recommend_store.replace_index, new_build)
        if comparison and comparison.get("comparison"):
            recommend_store.set_comparison(comparison["comparison"])
        show_snackbar("Комплектующее заменено, сборка пересчитана")
        MDApp.get_running_app().back()

    def _on_apply_error(self, message: str):
        self.applying = False
        self.status = ""
        self.error = f"Не удалось заменить комплектующее: {message}"

    def retry(self):
        self.start()
