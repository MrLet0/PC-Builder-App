"""Хранилище состояния подбора сборок между экранами.

Экраны не должны дублировать загрузку результата: настройка кладёт запрос,
экран генерации — ответ сервера, остальные читают сборки и сравнение отсюда.
"""


class RecommendationStore:
    def __init__(self):
        self.budget = 0.0
        self.preferences = {}
        self.builds = []
        self.unavailable = []
        self.comparison = None
        self.selected_index = 0
        self.replace_index = 0
        self.replace_target = ""
        self.loading = False

    def reset(self):
        self.budget = 0.0
        self.preferences = {}
        self.builds = []
        self.unavailable = []
        self.comparison = None
        self.selected_index = 0
        self.replace_index = 0
        self.replace_target = ""
        self.loading = False

    def set_request(self, budget: float, preferences: dict | None = None):
        self.reset()
        self.budget = float(budget)
        self.preferences = dict(preferences or {})

    def set_result(self, data: dict):
        self.budget = float(data.get("budget") or self.budget)
        self.preferences = data.get("preferences") or self.preferences
        self.builds = list(data.get("builds") or [])
        self.unavailable = list(data.get("unavailable") or [])
        self.comparison = data.get("comparison")
        self.selected_index = 0

    def get_build(self, index: int | None = None) -> dict | None:
        if index is None:
            index = self.selected_index
        if 0 <= index < len(self.builds):
            return self.builds[index]
        return None

    def update_build(self, index: int, build: dict):
        if 0 <= index < len(self.builds):
            self.builds[index] = build

    def set_comparison(self, comparison: dict | None):
        self.comparison = comparison

    def components_map(self, index: int | None = None) -> dict[str, int]:
        build = self.get_build(index)
        if not build:
            return {}
        result = {}
        for component in build.get("components") or []:
            component_type = component.get("component_type")
            component_id = component.get("component_id")
            if component_type and component_id is not None:
                result[component_type] = int(component_id)
        return result

    def compare_payload(self) -> list[dict]:
        payload = []
        for build in self.builds:
            scenario = build.get("scenario")
            components = {}
            for component in build.get("components") or []:
                component_type = component.get("component_type")
                component_id = component.get("component_id")
                if component_type and component_id is not None:
                    components[component_type] = int(component_id)
            if scenario and components:
                payload.append({
                    "scenario": scenario,
                    "components": components,
                })
        return payload


recommend_store = RecommendationStore()
