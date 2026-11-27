"""Экран результатов: три подобранные сборки."""

from kivy.properties import (
    ListProperty,
    NumericProperty,
    ObjectProperty,
    StringProperty,
)
from kivymd.app import MDApp
from kivymd.uix.card import MDCard
from kivymd.uix.screen import MDScreen

from recommend_store import recommend_store
from recommend_utils import (
    build_for_constructor,
    format_price,
    scenario_icon,
    status_color,
    status_icon,
    status_text,
)


class ResultCard(MDCard):
    screen = ObjectProperty(None)
    index = NumericProperty(0)
    icon = StringProperty("")
    title = StringProperty("")
    label = StringProperty("")
    description = StringProperty("")
    price_text = StringProperty("")
    remaining_text = StringProperty("")
    score_text = StringProperty("")
    status_text = StringProperty("")
    status_color = ListProperty([0.6, 0.6, 0.6, 1])
    status_icon = StringProperty("help-circle-outline")
    warnings_text = StringProperty("")

    def open_detail(self):
        if self.screen is not None:
            self.screen.open_detail(self.index)

    def open_constructor(self):
        if self.screen is not None:
            self.screen.open_constructor(self.index)


class RecommendResultsScreen(MDScreen):
    budget_text = StringProperty("")
    summary_text = StringProperty("")
    unavailable_text = StringProperty("")

    def on_pre_enter(self, *args):
        self.refresh()

    def refresh(self):
        builds = recommend_store.builds
        self.budget_text = f"Бюджет: {format_price(recommend_store.budget)}"
        self.summary_text = (
            f"Подобрано вариантов: {len(builds)}"
            if builds
            else "Сборки не найдены — измените бюджет или предпочтения"
        )
        self.unavailable_text = self._unavailable_text()

        container = self.ids.results_container
        container.clear_widgets()
        for index, build in enumerate(builds):
            container.add_widget(self._create_card(index, build))

    def _unavailable_text(self) -> str:
        items = recommend_store.unavailable or []
        if not items:
            return ""
        lines = []
        for item in items:
            if isinstance(item, dict):
                lines.append(item.get("message") or str(item))
            else:
                lines.append(str(item))
        return "\n".join(lines)

    def _create_card(self, index: int, build: dict) -> ResultCard:
        compatibility = build.get("compatibility") or {}
        status = compatibility.get("overall_status")
        performance = build.get("performance") or {}
        remaining = build.get("remaining_budget")
        if remaining is None:
            remaining_text = "Бюджет не ограничен"
        elif remaining >= 0:
            remaining_text = f"Остаток бюджета: {format_price(remaining)}"
        else:
            remaining_text = f"Превышение бюджета: {format_price(abs(remaining))}"

        warnings = int(build.get("warning_count") or 0)
        return ResultCard(
            index=index,
            icon=scenario_icon(build.get("scenario")),
            title=build.get("title") or "Сборка",
            label=build.get("label") or "",
            description=build.get("description") or "",
            price_text=format_price(build.get("total_price")),
            remaining_text=remaining_text,
            score_text=f"Оценка: {float(performance.get('overall') or 0):g}/100",
            status_text=status_text(status),
            status_color=status_color(status),
            status_icon=status_icon(status),
            warnings_text=(
                f"Замечаний: {warnings}" if warnings else "Без замечаний"
            ),
            screen=self,
        )

    # ---------- Действия ----------

    def open_detail(self, index: int):
        app = MDApp.get_running_app()
        app.open_recommend_detail(index)

    def open_compare(self):
        app = MDApp.get_running_app()
        app.open_recommend_compare()

    def open_constructor(self, index: int):
        build = recommend_store.get_build(index)
        if not build:
            return
        MDApp.get_running_app().load_build(build_for_constructor(build))

    def change_parameters(self):
        # Возврат сразу на настройку параметров (пропускаем generation)
        app = MDApp.get_running_app()
        # Убираем generation из стека, если он там есть
        if app.nav_stack and app.nav_stack[-1] == "recommend_generation":
            app.nav_stack.pop()
        app.open_recommend_setup()
