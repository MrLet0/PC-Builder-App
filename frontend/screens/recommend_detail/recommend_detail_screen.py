"""Подробности подобранной сборки: состав, оценки, сохранение."""

from threading import Thread
import requests

from kivy.clock import Clock
from kivy.properties import (
    BooleanProperty,
    ListProperty,
    NumericProperty,
    ObjectProperty,
    StringProperty,
)
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.screen import MDScreen

from recommend_store import recommend_store
from recommend_utils import (
    build_for_constructor,
    bullet_text,
    compatibility_messages,
    component_title,
    format_price,
    show_snackbar,
    status_color,
    status_icon,
    status_text,
)


class DetailComponentRow(MDBoxLayout):
    screen = ObjectProperty(None)
    index = NumericProperty(0)
    component_type = StringProperty("")
    title = StringProperty("")
    name = StringProperty("")
    price_text = StringProperty("")

    def replace(self):
        if self.screen is None:
            return
        target = (
            "cooler"
            if self.component_type in ("air_cooler", "aio_cooler")
            else self.component_type
        )
        self.screen.open_replace(target)


class RecommendDetailScreen(MDScreen):
    title = StringProperty("")
    label = StringProperty("")
    summary = StringProperty("")
    price_text = StringProperty("")
    remaining_text = StringProperty("")
    status_text = StringProperty("")
    status_color = ListProperty([0.6, 0.6, 0.6, 1])
    status_icon = StringProperty("help-circle-outline")
    compatibility_text = StringProperty("")
    pros_text = StringProperty("")
    cons_text = StringProperty("")
    reasoning_text = StringProperty("")
    saving = BooleanProperty(False)

    def on_pre_enter(self, *args):
        self.refresh()

    def refresh(self):
        build = recommend_store.get_build()
        if not build:
            MDApp.get_running_app().back()
            return

        compatibility = build.get("compatibility") or {}
        status = compatibility.get("overall_status")
        analysis = build.get("analysis") or {}
        performance = build.get("performance") or {}

        self.title = build.get("title") or "Сборка"
        self.label = build.get("label") or ""
        self.summary = analysis.get("summary") or build.get("description") or ""
        self.price_text = format_price(build.get("total_price"))
        remaining = build.get("remaining_budget")
        if remaining is None:
            self.remaining_text = "Бюджет не ограничен"
        elif remaining >= 0:
            self.remaining_text = f"Остаток бюджета: {format_price(remaining)}"
        else:
            self.remaining_text = f"Превышение бюджета: {format_price(abs(remaining))}"
        self.status_text = status_text(status)
        self.status_color = status_color(status)
        self.status_icon = status_icon(status)
        messages = compatibility_messages(build)
        self.compatibility_text = bullet_text(
            messages, "Проверки пройдены без замечаний"
        )
        self.pros_text = bullet_text(analysis.get("pros") or [])
        self.cons_text = bullet_text(
            analysis.get("cons") or [], "Недостатков не выявлено"
        )
        self.reasoning_text = bullet_text(analysis.get("reasoning") or [])

        # Ключевые характеристики
        specs_container = self.ids.specs_container
        specs_container.clear_widgets()
        for item in analysis.get("key_specs") or []:
            specs_container.add_widget(self._spec_row(
                item.get("label") or "",
                item.get("value") or "—",
            ))

        # Компоненты с возможностью замены
        components_container = self.ids.components_container
        components_container.clear_widgets()
        for component in build.get("components") or []:
            components_container.add_widget(DetailComponentRow(
                screen=self,
                index=recommend_store.selected_index,
                component_type=component.get("component_type") or "",
                title=component_title(component.get("component_type") or ""),
                name=component.get("name") or "Без названия",
                price_text=format_price(component.get("price")),
            ))

        self.ids.performance_label.text = (
            f"Производительность: CPU {float(performance.get('cpu') or 0):g} · "
            f"GPU {float(performance.get('gpu') or 0):g} · "
            f"RAM {float(performance.get('ram') or 0):g} · "
            f"общая {float(performance.get('overall') or 0):g}/100"
        )

    @staticmethod
    def _spec_row(label: str, value: str) -> MDBoxLayout:
        from kivymd.uix.label import MDLabel

        row = MDBoxLayout(adaptive_height=True, spacing="8dp")
        title = MDLabel(
            text=label,
            adaptive_height=True,
            font_size="13sp",
            theme_text_color="Secondary",
            size_hint_x=0.4,
        )
        text = MDLabel(
            text=str(value),
            adaptive_height=True,
            font_size="13sp",
            size_hint_x=0.6,
        )
        row.add_widget(title)
        row.add_widget(text)
        return row

    # ---------- Действия ----------

    def open_replace(self, component_type: str):
        MDApp.get_running_app().open_recommend_replace(
            recommend_store.selected_index, component_type
        )

    def open_compare(self):
        MDApp.get_running_app().open_recommend_compare()

    def open_constructor(self):
        build = recommend_store.get_build()
        if not build:
            return
        MDApp.get_running_app().load_build(build_for_constructor(build))

    def save_build(self):
        if self.saving:
            return
        build = recommend_store.get_build()
        if not build:
            return

        from main import get_api_client

        client = get_api_client()
        if not client.token:
            show_snackbar("Войдите в аккаунт, чтобы сохранить сборку")
            MDApp.get_running_app().show_screen("login")
            return

        self.saving = True
        components = [
            {
                "component_type": component.get("component_type"),
                "component_id": component.get("component_id"),
            }
            for component in build.get("components") or []
            if component.get("component_type") and component.get("component_id")
        ]
        name = build.get("title") or "Подобранная сборка"
        description = (build.get("analysis") or {}).get("summary") or ""
        Thread(
            target=self._save_worker,
            args=(client, name, description, components),
            daemon=True,
        ).start()

    def _save_worker(self, client, name, description, components):
        try:
            saved = client.create_build(name, description, components)
        except requests.exceptions.HTTPError as exc:
            status_code = getattr(exc.response, "status_code", None)
            detail = ""
            if exc.response is not None:
                try:
                    detail = exc.response.json().get("detail", "")
                except ValueError:
                    detail = exc.response.text[:200]
            error_msg = f"Ошибка {status_code}: {detail or str(exc)}"
            print(f"Save build failed: {error_msg}")
            Clock.schedule_once(
                lambda dt: self._on_saved(None, error_msg), 0
            )
            return
        except Exception as exc:
            print(f"Save build failed: {exc}")
            Clock.schedule_once(
                lambda dt: self._on_saved(None, str(exc)), 0
            )
            return
        Clock.schedule_once(lambda dt: self._on_saved(saved, None), 0)

    def _on_saved(self, saved, error):
        self.saving = False
        if error:
            show_snackbar(f"Не удалось сохранить сборку: {error}")
            return
        if isinstance(saved, dict) and saved.get("id") is not None:
            build = recommend_store.get_build()
            if build is not None:
                recommend_store.update_build(
                    recommend_store.selected_index,
                    {**build, "id": saved.get("id")},
                )
        show_snackbar("Сборка сохранена в аккаунте")
