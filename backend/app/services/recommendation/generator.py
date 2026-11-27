"""Генератор трёх сборок под бюджет.

Модуль не дублирует проверку совместимости: каждый кандидат прогоняется
через существующий CompatibilityEngine. Генератор лишь перебирает варианты,
отбрасывает несовместимые и оценивает оставшиеся по характеристикам.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.repositories.catalog_repository import CatalogRepository
from app.schemas.recommendation import RecommendationPreferences
from app.schemas import CompatibilityStatus
from app.services.compatibility_service import CompatibilityEngine
from app.services.recommendation.scenarios import (
    SCENARIO_ORDER,
    SCENARIOS,
    build_raw_scores,
    component_score,
    max_scores,
    normalized_scores,
    overall_score,
)
from app.services.recommendation.serialization import component_price, total_price


FILL_ORDER = ("ram", "cooler", "case", "storage", "psu")
CATALOG_CATEGORIES = (
    "cpu", "gpu", "motherboard", "ram", "storage",
    "psu", "case", "air_cooler", "aio_cooler",
)


@dataclass
class Candidate:
    components: dict[str, Any]
    total_price: float
    raw_scores: dict[str, float]
    performance: dict[str, float]
    overall: float
    warning_count: int
    compatibility: Any
    signature: tuple

    def difference_count(self, other: "Candidate") -> int:
        keys = set(self.components) | set(other.components)
        different = 0
        for key in keys:
            left = getattr(self.components.get(key), "id", None)
            right = getattr(other.components.get(key), "id", None)
            if left != right:
                different += 1
        return different


class BuildGenerator:
    def __init__(
        self,
        db,
        preferences: RecommendationPreferences | None = None,
        budget: float = 0.0,
    ):
        self.repo = CatalogRepository(db)
        self.preferences = preferences or RecommendationPreferences()
        self.budget = float(budget)
        self.catalog = self._load_catalog()
        self.filtered = self._apply_preferences(self.catalog)
        self.maximums = {
            scenario: max_scores(self.filtered, scenario)
            for scenario in SCENARIO_ORDER
        }
        self._min_prices = self._build_min_prices()

    # ------------------------------------------------------------------
    # Каталог и предпочтения
    # ------------------------------------------------------------------

    def _load_catalog(self) -> dict[str, list]:
        catalog: dict[str, list] = {}
        for category in CATALOG_CATEGORIES:
            items = self.repo.get_all(category)
            catalog[category] = [
                item for item in items
                if component_price(item) is not None and component_price(item) > 0
            ]
        return catalog

    def _apply_preferences(self, catalog: dict[str, list]) -> dict[str, list]:
        prefs = self.preferences
        result = {category: list(items) for category, items in catalog.items()}

        if prefs.cpu_brand:
            brand = prefs.cpu_brand.strip().lower()
            result["cpu"] = [
                item for item in result["cpu"]
                if brand in str(item.manufacturer or "").lower()
            ]

        if prefs.gpu_brand:
            brand = prefs.gpu_brand.strip().lower()
            result["gpu"] = [
                item for item in result["gpu"]
                if brand in str(item.manufacturer or "").lower()
            ]

        if prefs.require_wifi:
            result["motherboard"] = [
                item for item in result["motherboard"] if item.wifi
            ]

        if prefs.form_factor:
            form = prefs.form_factor.strip().lower()
            result["motherboard"] = [
                item for item in result["motherboard"]
                if str(item.form_factor or "").lower() == form
            ]

        if prefs.min_ram_gb:
            result["ram"] = [
                item for item in result["ram"]
                if (item.capacity_gb or 0) >= prefs.min_ram_gb
            ]

        if prefs.min_storage_gb:
            result["storage"] = [
                item for item in result["storage"]
                if (item.capacity_gb or 0) >= prefs.min_storage_gb
            ]

        cooler_type = (prefs.cooler_type or "any").lower()
        if cooler_type == "air":
            result["aio_cooler"] = []
        elif cooler_type == "aio":
            result["air_cooler"] = []

        return result

    def _build_min_prices(self) -> dict[str, float | None]:
        prices: dict[str, float | None] = {}
        for category in ("cpu", "gpu", "motherboard", "ram", "storage", "psu", "case"):
            values = [component_price(item) for item in self.filtered.get(category, [])]
            values = [value for value in values if value is not None]
            prices[category] = min(values) if values else None
        cooler_values = []
        for category in ("air_cooler", "aio_cooler"):
            for item in self.filtered.get(category, []):
                price = component_price(item)
                if price is not None:
                    cooler_values.append(price)
        prices["cooler"] = min(cooler_values) if cooler_values else None
        return prices

    def _min_remaining(self, category: str) -> float:
        try:
            index = FILL_ORDER.index(category)
        except ValueError:
            return 0.0
        total = 0.0
        for key in FILL_ORDER[index + 1:]:
            price = self._min_prices.get(key)
            if price is not None:
                total += price
        return total

    # ------------------------------------------------------------------
    # Публичная точка входа
    # ------------------------------------------------------------------

    def generate(self) -> tuple[dict[str, Candidate], list[dict]]:
        pools: dict[str, list[Candidate]] = {}
        unavailable: list[dict] = []

        for scenario in SCENARIO_ORDER:
            candidates, reason = self._generate_for_scenario(scenario)
            if candidates:
                pools[scenario] = candidates
            else:
                unavailable.append({
                    "scenario": scenario,
                    "title": SCENARIOS[scenario]["title"],
                    "reason": reason or "Не удалось подобрать сборку.",
                })

        selected: dict[str, Candidate] = {}
        for scenario in SCENARIO_ORDER:
            pool = pools.get(scenario)
            if not pool:
                continue
            chosen = self._select_distinct(pool, list(selected.values()))
            if chosen is None:
                unavailable.append({
                    "scenario": scenario,
                    "title": SCENARIOS[scenario]["title"],
                    "reason": (
                        "Не удалось подобрать вариант, заметно отличающийся "
                        "от уже выбранных сборок."
                    ),
                })
                continue
            selected[scenario] = chosen

        # Сортируем недоступные сценарии в исходном порядке.
        order = {scenario: index for index, scenario in enumerate(SCENARIO_ORDER)}
        unavailable.sort(key=lambda item: order.get(item["scenario"], 99))
        return selected, unavailable

    # ------------------------------------------------------------------
    # Кандидаты по сценарию
    # ------------------------------------------------------------------

    def _generate_for_scenario(
        self, scenario: str
    ) -> tuple[list[Candidate], str | None]:
        config = SCENARIOS[scenario]
        missing = self._missing_catalog_reason(scenario)
        if missing:
            return [], missing

        minimum = self._minimum_total(scenario)
        if minimum is not None and self.budget < minimum:
            return [], (
                f"Бюджета {self.budget:,.0f} ₽ недостаточно: минимальная "
                f"совместимая конфигурация стоит около {minimum:,.0f} ₽."
            ).replace(",", " ")

        cpus = self._shortlist(
            self.filtered["cpu"],
            lambda item: component_score("cpu", item, scenario),
            limit=6,
            cheap=3,
        )
        gpus = self._shortlist(
            self.filtered["gpu"],
            lambda item: component_score("gpu", item, scenario),
            limit=6,
            cheap=3,
        )
        gpu_options: list[Any] = list(gpus)
        if not config["require_gpu"]:
            gpu_options.append(None)
        elif not gpus:
            return [], "В каталоге нет видеокарт, подходящих под предпочтения."

        candidates: list[Candidate] = []
        core_count = 0

        for cpu in cpus:
            compatible_mbs = [
                mb for mb in self.filtered["motherboard"]
                if self._cpu_motherboard_compatible(cpu, mb)
            ]
            if not compatible_mbs:
                continue
            mbs = self._shortlist(
                compatible_mbs,
                lambda item: component_score("motherboard", item, scenario),
                limit=2,
                cheap=1,
            )
            for mb in mbs:
                for gpu in gpu_options:
                    core = {"cpu": cpu, "motherboard": mb}
                    if gpu is not None:
                        core["gpu"] = gpu
                    if total_price(core) > self.budget:
                        continue
                    core_count += 1
                    filled = self._fill(core, scenario)
                    if filled is None:
                        continue
                    improved = self._improve(filled, scenario)
                    improved = self._repair(improved, scenario)
                    candidate = self._make_candidate(improved, scenario)
                    if candidate is not None:
                        candidates.append(candidate)

        if candidates:
            # Убираем полные дубликаты, оставляя лучший по оценке.
            unique: dict[tuple, Candidate] = {}
            for candidate in candidates:
                current = unique.get(candidate.signature)
                if current is None or candidate.overall > current.overall:
                    unique[candidate.signature] = candidate
            return sorted(
                unique.values(), key=lambda item: item.overall, reverse=True
            ), None

        if core_count == 0:
            return [], (
                "Не удалось найти совместимую комбинацию процессора "
                "и материнской платы в рамках бюджета."
            )
        return [], (
            "Не удалось собрать совместимую конфигурацию в рамках бюджета — "
            "попробуйте увеличить бюджет или ослабить предпочтения."
        )

    def _missing_catalog_reason(self, scenario: str) -> str | None:
        required = ["cpu", "motherboard", "ram", "storage", "psu", "case"]
        if SCENARIOS[scenario]["require_gpu"]:
            required.append("gpu")
        for category in required:
            if not self.filtered.get(category):
                labels = {
                    "cpu": "процессоров",
                    "gpu": "видеокарт",
                    "motherboard": "материнских плат",
                    "ram": "модулей памяти",
                    "storage": "накопителей",
                    "psu": "блоков питания",
                    "case": "корпусов",
                }
                return f"В каталоге нет подходящих {labels.get(category, category)}."
        if not self.filtered.get("air_cooler") and not self.filtered.get("aio_cooler"):
            return "В каталоге нет подходящих систем охлаждения."
        return None

    def _minimum_total(self, scenario: str) -> float | None:
        categories = ["cpu", "motherboard", "ram", "storage", "psu", "case", "cooler"]
        if SCENARIOS[scenario]["require_gpu"]:
            categories.append("gpu")
        total = 0.0
        for category in categories:
            price = self._min_prices.get(category)
            if price is None:
                return None
            total += price
        return total

    # ------------------------------------------------------------------
    # Совместимость и выбор
    # ------------------------------------------------------------------

    @staticmethod
    def _cpu_motherboard_compatible(cpu, mb) -> bool:
        if cpu.socket != mb.socket:
            return False
        if mb.supported_cpu_architectures and cpu.architecture and \
                cpu.architecture not in mb.supported_cpu_architectures:
            return False
        if cpu.memory_type and mb.ram_type and \
                mb.ram_type not in [str(item).strip() for item in cpu.memory_type]:
            return False
        return True

    @staticmethod
    def _shortlist(items: list, score_fn, limit: int, cheap: int) -> list:
        if not items:
            return []
        by_score = sorted(items, key=score_fn, reverse=True)[:limit]
        by_price = sorted(items, key=lambda item: component_price(item) or 0)[:cheap]
        result = []
        seen = set()
        for item in by_score + by_price:
            if item.id in seen:
                continue
            seen.add(item.id)
            result.append(item)
        return result

    def _check(self, components: dict[str, Any]):
        return CompatibilityEngine(components).check_all()

    @staticmethod
    def _warning_count(compatibility) -> int:
        return sum(
            1 for result in compatibility.results
            if result.status == CompatibilityStatus.WARNING
        )

    def _fill(self, core: dict[str, Any], scenario: str) -> dict[str, Any] | None:
        components = dict(core)
        for category in FILL_ORDER:
            candidates = self._candidates(category, scenario, components)
            if not candidates:
                return None
            chosen = self._choose_candidate(
                category, candidates, components, scenario
            )
            if chosen is None:
                return None
            if category == "cooler":
                component_type, item = chosen
                components[component_type] = item
            else:
                components[category] = chosen
        return components

    def _candidates(
        self, category: str, scenario: str, components: dict[str, Any]
    ) -> list:
        if category == "cooler":
            result = []
            for component_type in ("air_cooler", "aio_cooler"):
                for item in self.filtered.get(component_type, []):
                    result.append((component_type, item))
            return result
        return list(self.filtered.get(category, []))

    def _choose_candidate(
        self,
        category: str,
        candidates: list,
        components: dict[str, Any],
        scenario: str,
    ):
        # Сначала самые дешёвые: сборка должна уложиться в бюджет, а
        # улучшения выполняются отдельным проходом.
        def price_of(candidate):
            item = candidate[1] if category == "cooler" else candidate
            return component_price(item) or 0.0

        warning_fallback = None
        for candidate in sorted(candidates, key=price_of):
            if category == "cooler":
                component_type, item = candidate
                new_components = dict(components)
                new_components[component_type] = item
            else:
                new_components = dict(components)
                new_components[category] = candidate

            total = total_price(new_components)
            if total > self.budget:
                continue
            if total + self._min_remaining(category) > self.budget:
                continue

            compatibility = self._check(new_components)
            if compatibility.overall_status == CompatibilityStatus.INCOMPATIBLE:
                continue
            if compatibility.overall_status == CompatibilityStatus.COMPATIBLE:
                return candidate
            if warning_fallback is None:
                warning_fallback = candidate
        return warning_fallback

    def _improve(self, components: dict[str, Any], scenario: str) -> dict[str, Any]:
        config = SCENARIOS[scenario]
        current = dict(components)

        for category in config["improvement_order"]:
            current_type, current_item = self._component_for_category(current, category)
            if current_item is None:
                continue
            current_score = component_score(current_type, current_item, scenario)
            min_gain = max(1.0, current_score * 0.02)
            base_warnings = self._warning_count(self._check(current))
            best = None

            for candidate in self._candidates(category, scenario, current):
                candidate_type, item = (
                    candidate if category == "cooler" else (category, candidate)
                )
                if item.id == current_item.id and candidate_type == current_type:
                    continue

                new_components = self._replace_component(
                    current, category, candidate_type, item
                )
                total = total_price(new_components)
                if total > self.budget:
                    continue

                compatibility = self._check(new_components)
                if compatibility.overall_status == CompatibilityStatus.INCOMPATIBLE:
                    continue

                gain = component_score(candidate_type, item, scenario) - current_score
                warnings = self._warning_count(compatibility)
                # Штрафуем только новые предупреждения: уже существующие
                # ограничения каталога не должны блокировать апгрейд.
                added_warnings = max(0, warnings - base_warnings)
                removed_warnings = max(0, base_warnings - warnings)
                value = gain - added_warnings * 10.0 + removed_warnings * 5.0
                if gain < min_gain or value <= 0:
                    continue

                candidate_price = component_price(item) or 0.0
                if best is None or value > best[0] or (
                    value == best[0] and candidate_price < best[4]
                ):
                    best = (
                        value, candidate_type, item, new_components, candidate_price
                    )

            if best is not None:
                current = best[3]

        return current

    def _repair(self, components: dict[str, Any], scenario: str) -> dict[str, Any]:
        """Убирает предупреждения совместимости, не выходя за бюджет.

        Например, после апгрейда видеокарты может понадобиться более
        мощный блок питания. Репэйр не гонится за производительностью —
        он только снижает число предупреждений.
        """
        current = dict(components)
        for _ in range(3):
            base_warnings = self._warning_count(self._check(current))
            if base_warnings == 0:
                break

            changed = False
            for category in ("psu", "cooler", "case"):
                current_type, current_item = self._component_for_category(
                    current, category
                )
                if current_item is None:
                    continue

                best = None
                for candidate in self._candidates(category, scenario, current):
                    candidate_type, item = (
                        candidate if category == "cooler" else (category, candidate)
                    )
                    if item.id == current_item.id and candidate_type == current_type:
                        continue

                    new_components = self._replace_component(
                        current, category, candidate_type, item
                    )
                    total = total_price(new_components)
                    if total > self.budget:
                        continue

                    compatibility = self._check(new_components)
                    if compatibility.overall_status == CompatibilityStatus.INCOMPATIBLE:
                        continue

                    warnings = self._warning_count(compatibility)
                    if warnings >= base_warnings:
                        continue

                    price = component_price(item) or 0.0
                    score = (base_warnings - warnings, -price)
                    if best is None or score > best[0]:
                        best = (score, new_components)

                if best is not None:
                    current = best[1]
                    base_warnings = self._warning_count(self._check(current))
                    changed = True

            if not changed:
                break

        return current

    @staticmethod
    def _component_for_category(
        components: dict[str, Any], category: str
    ) -> tuple[str, Any]:
        if category == "cooler":
            for component_type in ("air_cooler", "aio_cooler"):
                item = components.get(component_type)
                if item is not None:
                    return component_type, item
            return "air_cooler", None
        return category, components.get(category)

    @staticmethod
    def _replace_component(
        components: dict[str, Any],
        category: str,
        component_type: str,
        item,
    ) -> dict[str, Any]:
        result = dict(components)
        if category == "cooler":
            result.pop("air_cooler", None)
            result.pop("aio_cooler", None)
            result[component_type] = item
        else:
            result[category] = item
        return result

    def _make_candidate(
        self, components: dict[str, Any], scenario: str
    ) -> Candidate | None:
        total = total_price(components)
        if total > self.budget:
            return None

        compatibility = self._check(components)
        if compatibility.overall_status == CompatibilityStatus.INCOMPATIBLE:
            return None

        raw = build_raw_scores(components, scenario)
        performance = normalized_scores(raw, self.maximums[scenario])
        warnings = self._warning_count(compatibility)
        overall = overall_score(performance, scenario, warnings)
        signature = tuple(sorted(
            (component_type, getattr(item, "id", None))
            for component_type, item in components.items()
        ))
        return Candidate(
            components=components,
            total_price=total,
            raw_scores=raw,
            performance=performance,
            overall=overall,
            warning_count=warnings,
            compatibility=compatibility,
            signature=signature,
        )

    @staticmethod
    def _select_distinct(
        pool: list[Candidate], selected: list[Candidate]
    ) -> Candidate | None:
        if not selected:
            return pool[0]

        fallback = None
        fallback_difference = -1
        for candidate in pool:
            difference = min(
                candidate.difference_count(existing) for existing in selected
            )
            if difference >= 2:
                return candidate
            if difference > fallback_difference:
                fallback = candidate
                fallback_difference = difference

        # Минимум одно отличие обязательно, иначе сборки будут одинаковыми.
        if fallback_difference >= 1:
            return fallback
        return None
