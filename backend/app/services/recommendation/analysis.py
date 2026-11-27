"""Объяснения, преимущества/недостатки и сравнение сборок.

Все формулировки строятся из реальных полей каталога: объёма памяти,
частот, числа ядер, пропускной способности, мощности БП и т.д.
"""

from __future__ import annotations

from typing import Any

from app.schemas import CompatibilityStatus
from app.services.recommendation.scenarios import SCENARIOS


def _num(value: Any, default: float = 0.0) -> float:
    if value is None or isinstance(value, bool):
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _price(value: float | None) -> str:
    if value is None:
        return "—"
    return f"{value:,.0f}".replace(",", " ") + " ₽"


def _get(components: dict[str, Any], category: str):
    if category == "cooler":
        for component_type in ("air_cooler", "aio_cooler"):
            item = components.get(component_type)
            if item is not None:
                return component_type, item
        return None, None
    return category, components.get(category)


def _component_name(item, fallback: str = "—") -> str:
    return getattr(item, "name", None) or fallback


def _cpu_text(cpu) -> str:
    if cpu is None:
        return "—"
    cores = int(_num(cpu.cores))
    threads = int(_num(cpu.threads))
    return f"{cpu.name} · {cores} ядер / {threads} потоков"


def _gpu_text(gpu) -> str:
    if gpu is None:
        return "Встроенная графика"
    vram = int(_num(gpu.vram_gb))
    return f"{gpu.name} · {vram} ГБ"


def _ram_text(ram) -> str:
    if ram is None:
        return "—"
    return (
        f"{ram.name} · {int(_num(ram.capacity_gb))} ГБ "
        f"{ram.type or ''} {int(_num(ram.speed_mhz))} МГц"
    ).strip()


def _storage_text(storage) -> str:
    if storage is None:
        return "—"
    return (
        f"{storage.name} · {int(_num(storage.capacity_gb))} ГБ, "
        f"чтение {int(_num(storage.read_speed_mbps))} МБ/с"
    )


def _status_text(status) -> str:
    if status == CompatibilityStatus.COMPATIBLE:
        return "Полностью совместимо"
    if status == CompatibilityStatus.WARNING:
        return "Есть замечания"
    return "Несовместимо"


def _dedupe(messages: list[str]) -> list[str]:
    result = []
    seen = set()
    for message in messages:
        if message and message not in seen:
            seen.add(message)
            result.append(message)
    return result


def _compatibility_messages(compatibility) -> list[str]:
    return _dedupe([result.message for result in compatibility.results])


def analyze_build(
    components: dict[str, Any],
    scenario: str,
    compatibility,
    performance: dict[str, float],
    total: float,
    budget: float | None,
) -> dict[str, Any]:
    """Формирует описание сборки, преимущества, недостатки и обоснование."""
    config = SCENARIOS[scenario]
    cpu = components.get("cpu")
    gpu = components.get("gpu")
    mb = components.get("motherboard")
    ram = components.get("ram")
    storage = components.get("storage")
    psu = components.get("psu")
    case = components.get("case")
    cooler_type, cooler = _get(components, "cooler")

    pros: list[str] = []
    cons: list[str] = []
    reasoning: list[str] = []

    # ---------- Сводка ----------
    if scenario == "gaming":
        summary = (
            f"Игровая сборка на {_component_name(cpu)} и {_component_name(gpu)}: "
            f"{int(_num(getattr(gpu, 'vram_gb', 0)))} ГБ видеопамяти и "
            f"{int(_num(getattr(ram, 'capacity_gb', 0)))} ГБ оперативной памяти."
        )
    elif scenario == "workstation":
        summary = (
            f"Рабочая станция на {_component_name(cpu)}: "
            f"{int(_num(getattr(cpu, 'cores', 0)))} ядер / "
            f"{int(_num(getattr(cpu, 'threads', 0)))} потоков и "
            f"{int(_num(getattr(ram, 'capacity_gb', 0)))} ГБ памяти."
        )
    else:
        summary = (
            f"Сбалансированная сборка: {_component_name(cpu)} + "
            f"{_component_name(gpu)}, "
            f"{int(_num(getattr(ram, 'capacity_gb', 0)))} ГБ оперативной памяти."
        )

    # ---------- Процессор ----------
    if cpu is not None:
        cores = int(_num(cpu.cores))
        threads = int(_num(cpu.threads))
        boost = _num(cpu.boost_clock_ghz)
        if cores >= 12:
            pros.append(
                f"Процессор {cpu.name}: {cores} ядер / {threads} потоков — "
                f"высокая многопоточная производительность."
            )
        elif cores >= 8:
            pros.append(
                f"Процессор {cpu.name}: {cores} ядер / {threads} потоков — "
                f"хороший запас для игр и рабочих задач."
            )
        if boost >= 5.0:
            pros.append(
                f"Высокая турбо-частота {boost:g} ГГц у {cpu.name}."
            )
        if cores < 6:
            cons.append(
                f"У процессора {cpu.name} всего {cores} ядер — "
                f"многопоточные задачи будут выполняться медленнее."
            )
        reasoning.append(
            f"Процессор {cpu.name} выбран по соотношению числа ядер, частоты "
            f"и цены ({_price(getattr(cpu, 'price', None))})."
        )

    # ---------- Видеокарта ----------
    if gpu is None:
        cons.append(
            "Нет дискретной видеокарты — 3D-производительность ограничена "
            "встроенной графикой процессора."
        )
    else:
        vram = int(_num(gpu.vram_gb))
        bandwidth = _num(gpu.memory_bandwidth_gbps)
        if vram >= 16:
            pros.append(
                f"Видеокарта {gpu.name}: {vram} ГБ видеопамяти — запас для "
                f"текстур в 1440p и 4K."
            )
        elif vram >= 12:
            pros.append(
                f"Видеокарта {gpu.name}: {vram} ГБ видеопамяти — уверенный "
                f"уровень для 1080p/1440p."
            )
        elif vram < 8:
            cons.append(
                f"Видеопамяти {vram} ГБ у {gpu.name} может не хватить "
                f"для новых игр в высоком разрешении."
            )
        if bandwidth >= 800:
            pros.append(
                f"Высокая пропускная способность памяти видеокарты: "
                f"{bandwidth:g} ГБ/с."
            )
        reasoning.append(
            f"Видеокарта {gpu.name} выбрана как лучший вариант по объёму "
            f"видеопамяти и пропускной способности в рамках бюджета "
            f"({_price(getattr(gpu, 'price', None))})."
        )

    # ---------- Память ----------
    if ram is not None:
        capacity = int(_num(ram.capacity_gb))
        modules = int(_num(ram.modules, 1))
        speed = int(_num(ram.speed_mhz))
        if capacity >= 64:
            pros.append(
                f"{capacity} ГБ оперативной памяти — большой запас для "
                f"виртуальных машин, монтажа и 3D."
            )
        elif capacity >= 32:
            pros.append(
                f"{capacity} ГБ оперативной памяти — комфортно для игр, "
                f"браузера и рабочих приложений."
            )
        if modules >= 2:
            pros.append(
                "Память установлена двумя модулями — работает "
                "в двухканальном режиме."
            )
        if speed >= 6000:
            pros.append(f"Высокая частота памяти: {speed} МГц.")
        if scenario == "workstation" and capacity < 32:
            cons.append(
                f"Для рабочей станции {capacity} ГБ памяти может быть мало "
                f"в тяжёлых проектах."
            )
        reasoning.append(
            f"Память {ram.name} ({capacity} ГБ, {speed} МГц) подобрана "
            f"под платформу и бюджет."
        )

    # ---------- Накопитель ----------
    if storage is not None:
        capacity = int(_num(storage.capacity_gb))
        read = int(_num(storage.read_speed_mbps))
        if read >= 7000:
            pros.append(
                f"Очень быстрый накопитель {storage.name}: "
                f"чтение до {read} МБ/с."
            )
        elif read >= 3000:
            pros.append(
                f"Быстрый NVMe-накопитель {storage.name}: "
                f"чтение до {read} МБ/с."
            )
        if capacity >= 2000:
            pros.append(
                f"Ёмкость {capacity} ГБ — место для игр и рабочих файлов."
            )
        elif capacity < 1000:
            cons.append(
                f"Ёмкости {capacity} ГБ может не хватить для игр и программ."
            )
        reasoning.append(
            f"Накопитель {storage.name} ({capacity} ГБ, {read} МБ/с) "
            f"обеспечивает быструю загрузку системы и приложений."
        )

    # ---------- Блок питания ----------
    if psu is not None:
        wattage = int(_num(psu.wattage))
        required = _num(getattr(cpu, "tdp_watts", 0)) + \
            _num(getattr(gpu, "tdp_watts", 0)) + 80
        recommended = required * 1.25
        if wattage >= recommended:
            pros.append(
                f"Блок питания {psu.name} на {wattage} Вт — есть запас "
                f"мощности относительно расчётного потребления "
                f"~{int(required)} Вт."
            )
        elif wattage < recommended:
            cons.append(
                f"Запас блока питания меньше 25%: при потреблении "
                f"~{int(required)} Вт рекомендуется от {int(recommended)} Вт, "
                f"установлен {wattage} Вт."
            )
        reasoning.append(
            f"Блок питания {psu.name} на {wattage} Вт покрывает питание "
            f"процессора и видеокарты."
        )

    # ---------- Корпус и охлаждение ----------
    if case is not None:
        fans = int(_num(case.included_fans_count))
        if fans >= 3:
            pros.append(
                f"Корпус {case.name} с {fans} вентиляторами в комплекте — "
                f"хорошая продуваемость."
            )
        gpu_length = _num(getattr(gpu, "length_mm", 0))
        max_gpu = _num(getattr(case, "max_gpu_length_mm", 0))
        if gpu_length and max_gpu and max_gpu >= gpu_length:
            pros.append(
                f"Корпус вмещает видеокарту длиной {int(gpu_length)} мм "
                f"(лимит {int(max_gpu)} мм)."
            )
        reasoning.append(
            f"Корпус {case.name} выбран с учётом форм-фактора платы, "
            f"длины видеокарты и габаритов охлаждения."
        )

    if cooler is not None:
        cooler_name = _component_name(cooler)
        cooler_label = "СЖО" if cooler_type == "aio_cooler" else "Кулер"
        max_tdp = _num(getattr(cooler, "max_tdp_watts", 0))
        cpu_tdp = _num(getattr(cpu, "tdp_watts", 0))
        if max_tdp and cpu_tdp and max_tdp >= cpu_tdp:
            pros.append(
                f"{cooler_label} {cooler_name} рассчитан на TDP до "
                f"{int(max_tdp)} Вт — покрывает {int(cpu_tdp)} Вт процессора."
            )
        reasoning.append(
            f"Охлаждение {cooler_name} подобрано под сокет процессора "
            f"и тепловыделение сборки."
        )

    # ---------- Совместимость ----------
    if compatibility.overall_status == CompatibilityStatus.COMPATIBLE:
        pros.append("Все проверки совместимости пройдены без замечаний.")
    for message in _compatibility_messages(compatibility):
        if compatibility.overall_status != CompatibilityStatus.COMPATIBLE:
            cons.append(message)

    # ---------- Оценка сценария ----------
    if scenario == "gaming" and performance.get("gpu", 0) < 40 and \
            performance.get("cpu", 0) > 65:
        cons.append(
            "Видеокарта ограничивает игровую производительность сильнее, "
            "чем процессор."
        )
    if scenario == "workstation" and performance.get("cpu", 0) < 50:
        cons.append(
            "Процессорная производительность невысока для тяжёлых "
            "рабочих задач."
        )

    if budget is not None and total > budget:
        cons.append("Стоимость сборки превышает заданный бюджет.")

    # Убираем повторы, сохраняя порядок.
    pros = _dedupe(pros)
    cons = _dedupe(cons)
    reasoning = _dedupe(reasoning)

    key_specs = [
        {"label": "Процессор", "value": _cpu_text(cpu)},
        {"label": "Видеокарта", "value": _gpu_text(gpu)},
        {"label": "Материнская плата", "value": _component_name(mb)},
        {"label": "Память", "value": _ram_text(ram)},
        {"label": "Накопитель", "value": _storage_text(storage)},
        {
            "label": "Блок питания",
            "value": (
                f"{psu.name} · {int(_num(psu.wattage))} Вт"
                if psu is not None else "—"
            ),
        },
        {"label": "Корпус", "value": _component_name(case)},
        {
            "label": "Охлаждение",
            "value": _component_name(cooler),
        },
    ]

    return {
        "summary": summary,
        "pros": pros,
        "cons": cons,
        "reasoning": reasoning,
        "key_specs": key_specs,
        "scenario_label": config["label"],
    }


def _row(
    label: str,
    values: dict[str, str],
    leader: str | None = None,
    row_type: str = "component",
) -> dict[str, Any]:
    return {
        "label": label,
        "values": values,
        "leader": leader,
        "type": row_type,
    }


def build_comparison(builds: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Сравнивает сборки по стоимости, комплектующим и характеристикам."""
    if not builds:
        return None

    scenarios = [build["scenario"] for build in builds]
    titles = {
        build["scenario"]: SCENARIOS[build["scenario"]]["title"]
        for build in builds
    }

    def values_for(func) -> dict[str, str]:
        return {build["scenario"]: func(build) for build in builds}

    def best_by(key: str) -> str | None:
        best = None
        best_value = None
        for build in builds:
            value = build.get("performance", {}).get(key)
            if value is None:
                continue
            if best_value is None or value > best_value:
                best_value = value
                best = build["scenario"]
        return best

    def components_of(build):
        return build.get("components") or {}

    def category_item(build, category: str):
        return _get(components_of(build), category)[1]

    rows = [
        _row(
            "Итоговая стоимость",
            values_for(lambda build: _price(build.get("total_price"))),
            leader=min(
                builds, key=lambda build: build.get("total_price") or 0
            )["scenario"],
            row_type="price",
        ),
        _row(
            "Процессор",
            values_for(lambda build: _cpu_text(components_of(build).get("cpu"))),
            leader=best_by("cpu"),
        ),
        _row(
            "Видеокарта",
            values_for(lambda build: _gpu_text(components_of(build).get("gpu"))),
            leader=best_by("gpu"),
        ),
        _row(
            "Материнская плата",
            values_for(
                lambda build: (
                    f"{_component_name(components_of(build).get('motherboard'))}"
                    + (
                        f" · {components_of(build)['motherboard'].chipset}"
                        if getattr(components_of(build).get("motherboard"), "chipset", None)
                        else ""
                    )
                )
            ),
        ),
        _row(
            "Память",
            values_for(lambda build: _ram_text(components_of(build).get("ram"))),
            leader=best_by("ram"),
        ),
        _row(
            "Накопитель",
            values_for(
                lambda build: _storage_text(components_of(build).get("storage"))
            ),
            leader=best_by("storage"),
        ),
        _row(
            "Блок питания",
            values_for(
                lambda build: (
                    f"{_component_name(components_of(build).get('psu'))} · "
                    f"{int(_num(getattr(components_of(build).get('psu'), 'wattage', 0)))} Вт"
                )
            ),
        ),
        _row(
            "Корпус",
            values_for(
                lambda build: _component_name(components_of(build).get("case"))
            ),
        ),
        _row(
            "Охлаждение",
            values_for(
                lambda build: _component_name(category_item(build, "cooler"))
            ),
        ),
        _row(
            "Совместимость",
            values_for(
                lambda build: _status_text(
                    build["compatibility"].overall_status
                )
            ),
            leader=_best_compatibility(builds),
            row_type="compatibility",
        ),
        _row(
            "Игровая производительность",
            values_for(
                lambda build: f"{build.get('performance', {}).get('gpu', 0):g}/100"
            ),
            leader=best_by("gpu"),
            row_type="performance",
        ),
        _row(
            "Рабочая производительность",
            values_for(
                lambda build: f"{build.get('performance', {}).get('cpu', 0):g}/100"
            ),
            leader=best_by("cpu"),
            row_type="performance",
        ),
        _row(
            "Общая оценка",
            values_for(
                lambda build: f"{build.get('performance', {}).get('overall', 0):g}/100"
            ),
            leader=best_by("overall"),
            row_type="performance",
        ),
    ]

    conclusions = []
    for build in builds:
        scenario = build["scenario"]
        components = components_of(build)
        cpu = components.get("cpu")
        gpu = components.get("gpu")
        ram = components.get("ram")
        if scenario == "gaming":
            text = (
                f"Лучший выбор для игр: {_component_name(gpu)} "
                f"({int(_num(getattr(gpu, 'vram_gb', 0)))} ГБ) и "
                f"{_component_name(cpu)} обеспечивают высокий FPS."
            )
        elif scenario == "workstation":
            text = (
                f"Лучший выбор для работы: {_component_name(cpu)} "
                f"({int(_num(getattr(cpu, 'cores', 0)))} ядер / "
                f"{int(_num(getattr(cpu, 'threads', 0)))} потоков), "
                f"{int(_num(getattr(ram, 'capacity_gb', 0)))} ГБ ОЗУ и "
                f"быстрый накопитель."
            )
        else:
            text = (
                f"Универсальный вариант: баланс между {_component_name(cpu)} "
                f"и {_component_name(gpu)} при "
                f"{int(_num(getattr(ram, 'capacity_gb', 0)))} ГБ ОЗУ."
            )
        conclusions.append({
            "scenario": scenario,
            "title": titles.get(scenario, scenario),
            "text": text,
        })

    highlights = []
    if len(builds) > 1:
        def best_item(key: str, label: str, value_func):
            best_build = max(
                builds,
                key=lambda build: build.get("performance", {}).get(key, 0),
            )
            item = value_func(best_build)
            if item is None:
                return
            highlights.append(
                f"{label} — {titles[best_build['scenario']]} "
                f"({_component_name(item)})."
            )

        best_item("gpu", "Самая мощная видеокарта", lambda build: components_of(build).get("gpu"))
        best_item("cpu", "Лучший процессор", lambda build: components_of(build).get("cpu"))
        best_item("ram", "Больше всего памяти", lambda build: components_of(build).get("ram"))
        best_item("storage", "Самый быстрый накопитель", lambda build: components_of(build).get("storage"))

        cheapest = min(builds, key=lambda build: build.get("total_price") or 0)
        highlights.append(
            f"Самый доступный вариант — {titles[cheapest['scenario']]} "
            f"({_price(cheapest.get('total_price'))})."
        )

        best_psu = max(
            builds,
            key=lambda build: _num(
                getattr(components_of(build).get("psu"), "wattage", 0)
            ),
        )
        psu = components_of(best_psu).get("psu")
        if psu is not None:
            highlights.append(
                f"Максимальный запас по блоку питания — "
                f"{titles[best_psu['scenario']]} "
                f"({int(_num(psu.wattage))} Вт)."
            )

    return {
        "scenarios": scenarios,
        "titles": titles,
        "rows": rows,
        "conclusions": conclusions,
        "highlights": _dedupe(highlights),
    }


def _best_compatibility(builds: list[dict[str, Any]]) -> str | None:
    priority = {
        CompatibilityStatus.COMPATIBLE: 0,
        CompatibilityStatus.WARNING: 1,
        CompatibilityStatus.INCOMPATIBLE: 2,
    }
    best = None
    best_value = None
    for build in builds:
        status = build["compatibility"].overall_status
        value = priority.get(status, 3)
        if best_value is None or value < best_value:
            best_value = value
            best = build["scenario"]
    return best
