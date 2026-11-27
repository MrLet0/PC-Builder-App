"""Сервис-фасад подбора, замены и сравнения сборок."""

from __future__ import annotations

from typing import Any

from fastapi import HTTPException, status as http_status
from sqlalchemy.orm import Session

from app.repositories.catalog_repository import CatalogRepository
from app.schemas import CompatibilityStatus
from app.schemas.recommendation import (
    AlternativesRequest,
    CompareRequest,
    EvaluateRequest,
    GenerateRequest,
    RecommendationPreferences,
)
from app.services.compatibility_service import CompatibilityEngine
from app.services.recommendation.analysis import analyze_build, build_comparison
from app.services.recommendation.generator import BuildGenerator
from app.services.recommendation.scenarios import (
    SCENARIOS,
    build_raw_scores,
    component_score,
    max_scores,
    normalized_scores,
    overall_score,
)
from app.services.recommendation.serialization import (
    component_price,
    serialize_components,
    total_price,
)

CATALOG_CATEGORIES = (
    "cpu", "gpu", "motherboard", "ram", "storage",
    "psu", "case", "air_cooler", "aio_cooler",
)


class RecommendationService:
    def __init__(self, db: Session):
        self.db = db
        self.catalog_repo = CatalogRepository(db)

    # ------------------------------------------------------------------
    # Публичные операции
    # ------------------------------------------------------------------

    def generate(self, request: GenerateRequest) -> dict[str, Any]:
        preferences = request.preferences or RecommendationPreferences()
        generator = BuildGenerator(
            self.db, preferences=preferences, budget=request.budget
        )
        selected, unavailable = generator.generate()

        builds = []
        for scenario, candidate in selected.items():
            build = self._build_response(
                components=candidate.components,
                scenario=scenario,
                budget=request.budget,
                compatibility=candidate.compatibility,
                performance=candidate.performance,
                overall=candidate.overall,
                total=candidate.total_price,
            )
            builds.append(build)

        comparison = build_comparison([
            {
                "scenario": build["scenario"],
                "components": selected[build["scenario"]].components,
                "total_price": build["total_price"],
                "performance": build["performance"],
                "compatibility": selected[build["scenario"]].compatibility,
                "analysis": build["analysis"],
            }
            for build in builds
        ])

        return {
            "budget": request.budget,
            "preferences": preferences.model_dump(),
            "builds": builds,
            "unavailable": unavailable,
            "comparison": comparison,
        }

    def evaluate(self, request: EvaluateRequest) -> dict[str, Any]:
        components = self._load_components(request.components)
        if not components:
            raise HTTPException(
                status_code=http_status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="No valid components provided",
            )
        build = self._build_response(
            components=components,
            scenario=request.scenario,
            budget=request.budget,
        )
        return {"build": build}

    def compare(self, request: CompareRequest) -> dict[str, Any]:
        builds = []
        for item in request.builds:
            components = self._load_components(item.components)
            if not components:
                raise HTTPException(
                    status_code=http_status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="No valid components provided",
                )
            build = self._build_response(
                components=components,
                scenario=item.scenario,
                budget=request.budget,
            )
            builds.append(build)

        comparison = build_comparison([
            {
                "scenario": build["scenario"],
                "components": self._load_components(item.components),
                "total_price": build["total_price"],
                "performance": build["performance"],
                "compatibility": self._compatibility_for(item.components),
                "analysis": build["analysis"],
            }
            for build, item in zip(builds, request.builds)
        ])
        return {"comparison": comparison}

    def alternatives(self, request: AlternativesRequest) -> dict[str, Any]:
        current_components = self._load_components(request.components)
        if not current_components:
            raise HTTPException(
                status_code=http_status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="No valid components provided",
            )

        target = request.component_type
        current_type, current_item = self._current_for_target(
            current_components, target
        )
        if current_item is None:
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail="Current component not found in build",
            )

        scenario = request.scenario or "balanced"
        candidate_categories = (
            ("air_cooler", "aio_cooler") if target == "cooler" else (target,)
        )
        current_price = component_price(current_item) or 0.0

        alternatives = []
        for category in candidate_categories:
            for item in self.catalog_repo.get_all(category):
                if item.id == current_item.id and category == current_type:
                    continue
                price = component_price(item)
                if price is None or price <= 0:
                    continue

                new_components = self._replace(
                    current_components, target, category, item
                )
                new_total = total_price(new_components)
                over_budget = (
                    request.budget is not None and new_total > request.budget
                )

                compatibility = CompatibilityEngine(new_components).check_all()
                compatible = (
                    compatibility.overall_status != CompatibilityStatus.INCOMPATIBLE
                )
                delta = price - current_price
                notes = self._diff_notes(
                    current_item, item, target, category
                )
                notes.append(self._delta_text(delta))
                if over_budget:
                    over = new_total - request.budget
                    notes.append(
                        f"Превышает бюджет на {over:,.0f} ₽".replace(",", " ")
                    )
                notes.append(compatibility.summary)

                alternatives.append({
                    "component": serialize_components({category: item})[0],
                    "compatible": compatible,
                    "compatibility_status": compatibility.overall_status.value,
                    "compatibility_summary": compatibility.summary,
                    "messages": self._messages(compatibility),
                    "price_delta": round(delta, 2),
                    "total_price": new_total,
                    "over_budget": over_budget,
                    "notes": notes,
                    "score": round(
                        component_score(category, item, scenario), 2
                    ),
                })

        alternatives.sort(
            key=lambda item: (
                0 if item["compatible"] else 1,
                0 if not item["over_budget"] else 1,
                -item["score"],
                abs(item["price_delta"]),
            )
        )

        return {
            "component_type": target,
            "current_component_id": getattr(current_item, "id", None),
            "current_component_type": current_type,
            "current_total_price": total_price(current_components),
            "alternatives": alternatives[: request.limit],
        }

    # ------------------------------------------------------------------
    # Сборка ответа
    # ------------------------------------------------------------------

    def _build_response(
        self,
        components: dict[str, Any],
        scenario: str,
        budget: float | None,
        compatibility=None,
        performance: dict[str, float] | None = None,
        overall: float | None = None,
        total: float | None = None,
    ) -> dict[str, Any]:
        config = SCENARIOS[scenario]
        if compatibility is None:
            compatibility = CompatibilityEngine(components).check_all()
        if total is None:
            total = total_price(components)
        if performance is None:
            raw = build_raw_scores(components, scenario)
            performance = normalized_scores(raw, self._max_scores(scenario))
        warnings = sum(
            1 for result in compatibility.results
            if result.status == CompatibilityStatus.WARNING
        )
        if overall is None:
            overall = overall_score(performance, scenario, warnings)

        analysis = analyze_build(
            components=components,
            scenario=scenario,
            compatibility=compatibility,
            performance={**performance, "overall": overall},
            total=total,
            budget=budget,
        )

        return {
            "scenario": scenario,
            "title": config["title"],
            "label": config["label"],
            "icon": config["icon"],
            "description": config["description"],
            "total_price": total,
            "budget": budget,
            "remaining_budget": (
                round(budget - total, 2) if budget is not None else None
            ),
            "components": serialize_components(components),
            "compatibility": compatibility.model_dump(mode="json"),
            "analysis": analysis,
            "performance": {**performance, "overall": overall},
            "warning_count": warnings,
        }

    # ------------------------------------------------------------------
    # Вспомогательные методы
    # ------------------------------------------------------------------

    def _load_components(self, components_map: dict[str, int]) -> dict[str, Any]:
        return self.catalog_repo.get_components_by_ids(components_map or {})

    def _compatibility_for(self, components_map: dict[str, int]):
        components = self._load_components(components_map)
        return CompatibilityEngine(components).check_all()

    def _max_scores(self, scenario: str) -> dict[str, float]:
        catalog = {
            category: self.catalog_repo.get_all(category)
            for category in CATALOG_CATEGORIES
        }
        return max_scores(catalog, scenario)

    @staticmethod
    def _current_for_target(components: dict[str, Any], target: str):
        if target == "cooler":
            for component_type in ("air_cooler", "aio_cooler"):
                item = components.get(component_type)
                if item is not None:
                    return component_type, item
            return "air_cooler", None
        return target, components.get(target)

    @staticmethod
    def _replace(
        components: dict[str, Any],
        target: str,
        component_type: str,
        item,
    ) -> dict[str, Any]:
        result = dict(components)
        if target == "cooler":
            result.pop("air_cooler", None)
            result.pop("aio_cooler", None)
            result[component_type] = item
        else:
            result[target] = item
        return result

    @staticmethod
    def _messages(compatibility) -> list[str]:
        seen = set()
        messages = []
        for result in compatibility.results:
            if result.message and result.message not in seen:
                seen.add(result.message)
                messages.append(result.message)
        return messages

    @staticmethod
    def _delta_text(delta: float) -> str:
        if abs(delta) < 0.01:
            return "Цена не изменится"
        if delta > 0:
            return f"Дороже на {delta:,.0f} ₽".replace(",", " ")
        return f"Дешевле на {abs(delta):,.0f} ₽".replace(",", " ")

    @staticmethod
    def _diff_notes(current, candidate, target: str, category: str) -> list[str]:
        notes: list[str] = []
        fields = {
            "cpu": [
                ("cores", "ядер"), ("threads", "потоков"),
                ("boost_clock_ghz", "ГГц"),
            ],
            "gpu": [
                ("vram_gb", "ГБ видеопамяти"),
                ("memory_bandwidth_gbps", "ГБ/с"),
                ("tdp_watts", "Вт TDP"),
            ],
            "ram": [
                ("capacity_gb", "ГБ"), ("speed_mhz", "МГц"),
                ("modules", "модулей"),
            ],
            "storage": [
                ("capacity_gb", "ГБ"),
                ("read_speed_mbps", "МБ/с чтение"),
            ],
            "psu": [("wattage", "Вт")],
            "case": [("max_gpu_length_mm", "мм под GPU")],
            "motherboard": [("ram_slots", "слотов RAM")],
            "air_cooler": [
                ("height_mm", "мм высота"),
                ("max_tdp_watts", "Вт TDP"),
            ],
            "aio_cooler": [
                ("radiator_size_mm", "мм радиатор"),
                ("max_tdp_watts", "Вт TDP"),
            ],
        }
        for field, unit in fields.get(category, []):
            old = getattr(current, field, None)
            new = getattr(candidate, field, None)
            if old is None or new is None or old == new:
                continue
            try:
                old_value = float(old)
                new_value = float(new)
            except (TypeError, ValueError):
                continue
            if old_value == new_value:
                continue
            direction = "больше" if new_value > old_value else "меньше"
            notes.append(
                f"{unit}: {new_value:g} вместо {old_value:g} ({direction})"
            )
        if target == "cooler" and category == "aio_cooler":
            notes.append("Тип охлаждения: СЖО")
        elif target == "cooler" and category == "air_cooler":
            notes.append("Тип охлаждения: воздушное")
        return notes
