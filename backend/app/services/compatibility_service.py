import re
from typing import Any

from app.schemas import CompatibilityStatus, ComponentCompatibility, CompatibilityCheckResponse


# ---------------------------------------------------------------------------
# Вспомогательные парсеры
# ---------------------------------------------------------------------------

def _parse_generation(value) -> int | None:
    """'4.0' -> 4, 'PCIe 5.0 x4' -> 5, 'ATX 3.1' -> 3."""
    if value is None:
        return None
    m = re.search(r"(\d+)", str(value))
    return int(m.group(1)) if m else None


def _parse_int(value) -> int | None:
    if value is None:
        return None
    m = re.search(r"\d+", str(value))
    return int(m.group(0)) if m else None


def _lanes_to_int(value) -> int | None:
    """'x16' -> 16, 16 -> 16."""
    if value is None:
        return None
    m = re.search(r"x\s*(\d+)", str(value), re.IGNORECASE)
    if m:
        return int(m.group(1))
    return _parse_int(value)


def _is_native_12v(value) -> bool:
    """Относится ли строка к разъёму 12VHPWR / 12V-2x6."""
    if not value:
        return False
    norm = str(value).upper().replace(" ", "").replace("-", "").replace("_", "")
    return "12VHPWR" in norm or "12V2X6" in norm


def _connector_types(raw) -> list[str]:
    """Список типов разъёмов из jsonb-поля вида [{"type": "...", "quantity": n}]."""
    if not isinstance(raw, list):
        return []
    return [str(item.get("type", "")).upper() for item in raw if isinstance(item, dict)]


def _connector_quantity(raw) -> int:
    if not isinstance(raw, list):
        return 0
    total = 0
    for item in raw:
        if isinstance(item, dict):
            total += int(item.get("quantity") or 0)
    return total


def _has_usb_c(container) -> bool:
    """Есть ли в структуре упоминание USB Type-C."""
    if isinstance(container, dict):
        for key, value in container.items():
            norm = str(key).upper().replace("_", "").replace("-", "").replace(" ", "")
            if ("TYPEC" in norm or "USBC" in norm) and (not isinstance(value, int) or value > 0):
                return True
        return False
    if isinstance(container, list):
        for item in container:
            if isinstance(item, dict):
                norm = str(item.get("type", "")).upper().replace("_", "").replace("-", "").replace(" ", "")
                if "TYPEC" in norm or "USBC" in norm:
                    return True
        return False
    return False


class CompatibilityEngine:
    """Проверка совместимости комплектующих сборки.

    Каждая проверка относится к паре (или тройке) компонентов, и результат
    записывается на каждого участника — так проблема видна сразу на обеих
    позициях в списке, а не только на одной.
    """

    REQUIRED_COMPONENTS = ("cpu", "motherboard", "ram", "psu", "storage")

    def __init__(self, components: dict[str, Any]):
        self.components = components
        self.results: list[ComponentCompatibility] = []

    # ------------------------------------------------------------------
    # Точка входа
    # ------------------------------------------------------------------

    def check_all(self) -> CompatibilityCheckResponse:
        self.results = []
        self._check_cpu_motherboard()
        self._check_ram()
        self._check_gpu()
        self._check_storage()
        self._check_cooling()
        self._check_psu()
        self._check_case()
        self._check_build_level()
        overall_status = self._calculate_overall_status()
        can_boot = overall_status != CompatibilityStatus.INCOMPATIBLE
        summary = self._generate_summary(overall_status)
        return CompatibilityCheckResponse(
            overall_status=overall_status,
            can_boot=can_boot,
            results=self.results,
            summary=summary,
        )

    # ------------------------------------------------------------------
    # Хелперы записи результатов
    # ------------------------------------------------------------------

    def _add(self, status: CompatibilityStatus, message: str, *component_types: str) -> None:
        """Одно сообщение записывается на каждый указанный компонент."""
        for component_type in component_types:
            self.results.append(ComponentCompatibility(
                component_type=component_type,
                status=status,
                message=message,
            ))

    def _fail(self, message: str, *component_types: str) -> None:
        self._add(CompatibilityStatus.INCOMPATIBLE, message, *component_types)

    def _warn(self, message: str, *component_types: str) -> None:
        self._add(CompatibilityStatus.WARNING, message, *component_types)

    def _ok(self, message: str, *component_types: str) -> None:
        self._add(CompatibilityStatus.COMPATIBLE, message, *component_types)

    @staticmethod
    def _label(component, default: str) -> str:
        """Название компонента для сообщений; если его нет — родовое слово."""
        name = getattr(component, "name", None)
        return str(name) if name else default

    # ==================================================================
    # CPU ↔ Материнская плата
    # ==================================================================

    def _check_cpu_motherboard(self):
        cpu = self.components.get("cpu")
        mb = self.components.get("motherboard")
        if not cpu or not mb:
            return
        pair = ("cpu", "motherboard")

        # Сокет — Н
        if cpu.socket != mb.socket:
            self._fail(
                f"Сокет процессора ({cpu.socket}) не совпадает с сокетом материнской платы ({mb.socket})",
                *pair,
            )
            return

        # Чипсет / поколение — Н
        if mb.supported_cpu_architectures and cpu.architecture and \
                cpu.architecture not in mb.supported_cpu_architectures:
            self._fail(
                f"Плата на чипсете {mb.chipset or '—'} не поддерживает архитектуру процессора "
                f"{cpu.architecture} (рассчитана на: {', '.join(mb.supported_cpu_architectures)})",
                *pair,
            )
            return

        # Тип памяти, который контроллер CPU понимает, ↔ тип слотов платы — Н
        if cpu.memory_type and mb.ram_type and mb.ram_type not in [m.strip() for m in cpu.memory_type]:
            self._fail(
                f"Процессор поддерживает память {', '.join(cpu.memory_type)}, "
                f"а на материнской плате слоты {mb.ram_type}",
                *pair,
            )
            return

        # Разблокированный множитель на чипсете без разгона — З
        if cpu.unlocked and mb.supports_cpu_overclocking is False:
            self._warn(
                "Процессор с разблокированным множителем, но чипсет платы не поддерживает "
                "разгон — множитель останется заблокированным",
                *pair,
            )

        self._ok("Процессор и материнская плата совместимы", *pair)

    # ==================================================================
    # RAM ↔ Материнская плата и CPU
    # ==================================================================

    def _check_ram(self):
        ram = self.components.get("ram")
        mb = self.components.get("motherboard")
        cpu = self.components.get("cpu")
        if not ram or not mb:
            return

        # Тип памяти — Н
        if ram.type != mb.ram_type:
            self._fail(
                f"Память {ram.type} физически не подходит к слотам {mb.ram_type} материнской платы",
                "ram", "motherboard",
            )
            return

        # Число модулей ↔ число слотов — Н
        modules = ram.modules or 1
        if mb.ram_slots is not None and modules > mb.ram_slots:
            self._fail(
                f"Модулей памяти {modules}, а слотов на материнской плате {mb.ram_slots}",
                "ram", "motherboard",
            )
            return

        # Объём ↔ максимум платы — Н
        total_gb = (ram.capacity_gb or 0) * modules
        if mb.max_ram_gb is not None and total_gb > mb.max_ram_gb:
            self._fail(
                f"Суммарный объём памяти {total_gb} ГБ превышает максимум материнской платы "
                f"({mb.max_ram_gb} ГБ)",
                "ram", "motherboard",
            )
            return

        # Объём ↔ максимум процессора — Н
        if cpu and cpu.max_memory_gb is not None and total_gb > cpu.max_memory_gb:
            self._fail(
                f"Суммарный объём памяти {total_gb} ГБ превышает максимум, поддерживаемый "
                f"процессором ({cpu.max_memory_gb} ГБ)",
                "ram", "cpu",
            )
            return

        # Частота ↔ лимит платы и CPU — З
        limits = []
        if mb.max_memory_speed_mhz:
            limits.append(("материнской платы", mb.max_memory_speed_mhz, "motherboard"))
        if cpu and cpu.memory_max_speed_mhz:
            limits.append(("процессора", cpu.memory_max_speed_mhz, "cpu"))
        if ram.speed_mhz and limits:
            over = [item for item in limits if ram.speed_mhz > item[1]]
            if over:
                cap_label, cap, _ = min(over, key=lambda item: item[1])
                involved = ["ram"] + [key for _label, _cap, key in over]
                self._warn(
                    f"Частота памяти {ram.speed_mhz} МГц выше поддерживаемой {cap_label} "
                    f"({cap} МГц) — память запустится на {cap} МГц",
                    *involved,
                )

        # Один модуль при двухканальном контроллере — З
        if modules == 1 and cpu and cpu.memory_channels and cpu.memory_channels > 1:
            self._warn(
                "Модуль памяти один, а контроллер процессора двухканальный — память будет "
                "работать в одноканальном режиме и потеряет в производительности",
                "ram", "cpu",
            )

        self._ok("Память совместима с материнской платой и процессором", "ram", "motherboard")

    # ==================================================================
    # GPU ↔ Материнская плата, корпус, БП
    # ==================================================================

    def _check_gpu(self):
        gpu = self.components.get("gpu")
        if not gpu:
            return

        mb = self.components.get("motherboard")
        case = self.components.get("case")
        psu = self.components.get("psu")

        # Слот PCIe x16 на плате — Н
        x16_slot = None
        if isinstance(mb.pcie_slots if mb else None, list):
            for slot in mb.pcie_slots:
                if isinstance(slot, dict) and _lanes_to_int(slot.get("lanes")) == 16:
                    x16_slot = slot
                    break
            if x16_slot is None:
                self._fail(
                    "На материнской плате нет полноформатного слота PCIe x16 для видеокарты",
                    "gpu", "motherboard",
                )
                return

        # Поколение PCIe карты ↔ слота — З
        if x16_slot and gpu.pcie_version:
            gpu_gen = _parse_generation(gpu.pcie_version)
            slot_gen = _parse_generation(x16_slot.get("version"))
            if gpu_gen and slot_gen and slot_gen < gpu_gen:
                self._warn(
                    f"Видеокарта с интерфейсом PCIe {gpu.pcie_version} встаёт в слот "
                    f"{x16_slot.get('slot')} поколения {x16_slot.get('version')} — "
                    f"пропускная способность будет на уровне слота {x16_slot.get('slot')} {x16_slot.get('version')}",
                    "gpu", "motherboard",
                )

        # Длина карты ↔ корпус — Н
        if case and gpu.length_mm and case.max_gpu_length_mm and gpu.length_mm > case.max_gpu_length_mm:
            self._fail(
                f"Длина видеокарты {gpu.length_mm} мм не помещается в корпус "
                f"(максимум {case.max_gpu_length_mm} мм)",
                "gpu", "case",
            )
            return

        # Разъём питания ↔ БП — Н / З
        if psu and gpu.power_connector:
            psu_types = _connector_types(psu.gpu_power_connectors)
            has_native = any(_is_native_12v(t) for t in psu_types)
            has_pcie = any(
                "PCIE" in t or "62" in t.replace("+", "") or "8PIN" in t or "8_PIN" in t
                for t in psu_types
            )
            if _is_native_12v(gpu.power_connector):
                if not has_native:
                    if has_pcie:
                        self._warn(
                            f"Видеокарте нужен разъём {gpu.power_connector}, у блока питания его нет — "
                            f"потребуется переходник с PCIe 8-pin",
                            "gpu", "psu",
                        )
                    else:
                        self._fail(
                            f"Видеокарте нужен разъём {gpu.power_connector}, а у блока питания нет "
                            f"ни одного подходящего разъёма питания",
                            "gpu", "psu",
                        )
                        return
            elif not has_native and not has_pcie:
                self._fail(
                    f"Видеокарте нужен разъём питания {gpu.power_connector}, "
                    f"а у блока питания нет подходящих разъёмов",
                    "gpu", "psu",
                )
                return

        # Рекомендованная мощность БП для карты — З
        if psu and gpu.recommended_psu_watts and psu.wattage < gpu.recommended_psu_watts:
            self._warn(
                f"Блок питания {psu.wattage} Вт ниже рекомендованного производителем для "
                f"видеокарты ({gpu.recommended_psu_watts} Вт)",
                "gpu", "psu",
            )
            return

        self._ok("Видеокарта совместима с системой", "gpu")

    # ==================================================================
    # Накопители ↔ материнская плата и корпус
    # ==================================================================

    def _check_storage(self):
        st = self.components.get("storage")
        if not st:
            return

        mb = self.components.get("motherboard")
        case = self.components.get("case")

        interface = str(st.interface or "")
        form = str(st.form_factor or "")
        is_m2 = "M.2" in form.upper() or st.category == "M2_SSD"
        is_nvme = "PCIe" in interface or str(st.protocol or "").upper() == "NVME"
        slots = mb.m2_slots_details if mb and isinstance(mb.m2_slots_details, list) else []

        # M.2 ↔ слоты платы — Н
        if is_m2 and mb:
            if slots:
                if is_nvme and not any(
                    "PCIE" in str(s.get("interface", "")).upper() or "NVME" in str(s.get("interface", "")).upper()
                    for s in slots if isinstance(s, dict)
                ):
                    self._fail(
                        "Накопитель NVMe M.2, а на материнской плате нет M.2-слотов с интерфейсом PCIe",
                        "storage", "motherboard",
                    )
                    return
                if not is_nvme and "SATA" in interface and not any(
                    "SATA" in str(s.get("interface", "")).upper()
                    for s in slots if isinstance(s, dict)
                ):
                    self._warn(
                        "M.2 SATA-накопитель: ни в одном M.2-слоте платы не указан режим SATA — "
                        "уточните поддержку в документации",
                        "storage", "motherboard",
                    )
            elif mb.supported_storage_form_factors and "M.2" not in mb.supported_storage_form_factors:
                self._fail(
                    "Накопитель формата M.2, а материнская плата не поддерживает M.2",
                    "storage", "motherboard",
                )
                return

        # SATA-порты — Н
        if "SATA" in interface and mb and mb.sata_ports is not None and mb.sata_ports == 0:
            self._fail(
                "SATA-накопителю нужен SATA-порт, а на материнской плате их нет",
                "storage", "motherboard",
            )
            return

        # Поколение PCIe накопителя ↔ слота — З
        if st.pcie_generation and slots:
            st_gen = _parse_generation(st.pcie_generation)
            slot_gens = [
                (_parse_generation(s.get("interface")), s.get("slot"))
                for s in slots if isinstance(s, dict)
            ]
            slot_gens = [(g, name) for g, name in slot_gens if g]
            if st_gen and slot_gens:
                best_gen, best_name = max(slot_gens, key=lambda item: item[0])
                if st_gen > best_gen:
                    self._warn(
                        f"Накопитель с PCIe {st.pcie_generation} встаёт в слот {best_name} "
                        f"поколения {best_gen}.0 — скорость будет ограничена слотом",
                        "storage", "motherboard",
                    )

        # Отсеки в корпусе — Н
        if case and isinstance(case.drive_bays, list) and case.drive_bays:
            bay_types = [str(b.get("type", "")) for b in case.drive_bays if isinstance(b, dict)]
            if st.category == "HDD" or "3.5" in form:
                if not any("3.5" in t for t in bay_types):
                    self._fail(
                        "В корпусе нет отсека 3.5\" для жёсткого диска",
                        "storage", "case",
                    )
                    return
            elif st.category == "SATA_SSD" or "2.5" in form:
                if not any("2.5" in t for t in bay_types):
                    self._fail(
                        f"В корпусе нет отсека 2.5\" для накопителя "
                        f"{self._label(st, '2.5\"')}",
                        "storage", "case",
                    )
                    return

        self._ok("Накопитель совместим с системой", "storage")

    # ==================================================================
    # Кулер процессора ↔ CPU, плата, корпус
    # ==================================================================

    def _check_cooling(self):
        cpu = self.components.get("cpu")
        mb = self.components.get("motherboard")
        case = self.components.get("case")
        air = self.components.get("air_cooler")
        aio = self.components.get("aio_cooler")

        if air and aio:
            self._warn(
                "Выбраны одновременно башенный кулер и СЖО — в сборке обычно стоит только один "
                "охладитель процессора",
                "air_cooler", "aio_cooler",
            )

        for cooler, key in ((air, "air_cooler"), (aio, "aio_cooler")):
            if not cooler:
                continue
            sockets = list(cooler.supported_sockets or [])

            # Крепление ↔ сокет — Н (кулер, CPU и плата: сокет физически на плате)
            if cpu and cpu.socket not in sockets:
                self._fail(
                    f"Крепление охладителя {self._label(cooler, '')} не поддерживает сокет {cpu.socket} "
                    f"(совместимые сокеты: {', '.join(sockets) if sockets else '—'})",
                    key, "cpu", "motherboard",
                )
                continue

            # Мощность охлаждения ↔ TDP — З
            if cpu and cooler.max_tdp_watts and cpu.tdp_watts > cooler.max_tdp_watts:
                self._warn(
                    f"TDP процессора {cpu.tdp_watts} Вт выше расчётной мощности охлаждения "
                    f"охладителя {self._label(cooler, '')} ({cooler.max_tdp_watts} Вт)",
                    key, "cpu",
                )

            # Габариты ↔ корпус — Н
            if key == "air_cooler" and case and cooler.height_mm and case.max_cooler_height_mm:
                if cooler.height_mm > case.max_cooler_height_mm:
                    self._fail(
                        f"Высота башенного кулера {cooler.height_mm} мм превышает максимум корпуса "
                        f"({case.max_cooler_height_mm} мм)",
                        key, "case",
                    )
                    continue
            if key == "aio_cooler" and case and cooler.radiator_size_mm:
                sizes = [
                    _parse_int(r.get("radiator_size_mm"))
                    for r in (case.radiator_support or []) if isinstance(r, dict)
                ]
                sizes = [s for s in sizes if s]
                if sizes and cooler.radiator_size_mm not in sizes and cooler.radiator_size_mm > max(sizes):
                    self._fail(
                        f"Радиатор СЖО {cooler.radiator_size_mm} мм не помещается в корпус "
                        f"(поддерживаются радиаторы {', '.join(str(s) for s in sorted(sizes))} мм)",
                        key, "case",
                    )
                    continue
                if sizes and cooler.radiator_size_mm not in sizes:
                    self._warn(
                        f"Радиатор СЖО {cooler.radiator_size_mm} мм не указан в списке поддерживаемых "
                        f"корпусом ({', '.join(str(s) for s in sorted(sizes))} мм) — проверьте место установки",
                        key, "case",
                    )

            self._ok("Система охлаждения совместима", key, "cpu")

        # Кулер не выбран — З (в БД нет признака комплектного кулера у CPU)
        if not air and not aio and cpu:
            self._warn(
                "Охладитель процессора не выбран — у большинства процессоров комплектного кулера "
                "нет, проверьте комплектацию",
                "cpu",
            )

    # ==================================================================
    # Блок питания ↔ вся сборка
    # ==================================================================

    def _check_psu(self):
        psu = self.components.get("psu")
        if not psu:
            return

        cpu = self.components.get("cpu")
        gpu = self.components.get("gpu")
        case = self.components.get("case")
        st = self.components.get("storage")

        # Сумма потребления — Н
        consumers = []
        total = 0
        if cpu:
            total += cpu.tdp_watts
            consumers.append("cpu")
        if gpu:
            total += gpu.tdp_watts
            consumers.append("gpu")
        # Плата, накопители, помпа и вентиляторы
        estimate = total + 80
        if psu.wattage < estimate:
            self._fail(
                f"Блока питания {psu.wattage} Вт не хватит: потребление комплектующих "
                f"оценивается примерно в {estimate} Вт",
                "psu", *consumers,
            )
            return

        # Запас мощности — З
        recommended = int(estimate * 1.25)
        if psu.wattage < recommended:
            self._warn(
                f"Запас мощности блока питания меньше 25%: при потреблении ~{estimate} Вт "
                f"рекомендуется БП от {recommended} Вт, текущий — {psu.wattage} Вт",
                "psu", *consumers,
            )

        # Разъём питания процессора — Н
        if cpu:
            cpu_types = _connector_types(psu.cpu_power_connectors)
            if cpu_types and not any(
                "EPS" in t or "44" in t.replace("+", "") or "8PIN" in t or "8_PIN" in t or "ATX12V" in t
                for t in cpu_types
            ):
                self._fail(
                    "У блока питания нет разъёма питания процессора (EPS 4+4 или 8-pin)",
                    "psu", "cpu", "motherboard",
                )

        # SATA-разъёмы для накопителя — Н
        if st and "SATA" in str(st.interface or ""):
            if isinstance(psu.sata_power_connectors, list) and _connector_quantity(psu.sata_power_connectors) == 0:
                self._fail(
                    "Для SATA-накопителя у блока питания нет разъёмов питания SATA",
                    "psu", "storage",
                )

        # Форм-фактор ↔ корпус — Н
        if case and psu.form_factor and case.psu_form_factor and \
                str(psu.form_factor).upper() != str(case.psu_form_factor).upper():
            self._fail(
                f"Форм-фактор блока питания ({psu.form_factor}) не подходит корпусу, "
                f"который рассчитан на {case.psu_form_factor}",
                "psu", "case",
            )
            return

        # Длина БП ↔ отсек корпуса — З
        if case and psu.length_mm and case.max_psu_length_mm and psu.length_mm > case.max_psu_length_mm:
            self._warn(
                f"Длина блока питания {psu.length_mm} мм превышает максимум корпуса "
                f"({case.max_psu_length_mm} мм) — с учётом кабелей он может не встать",
                "psu", "case",
            )

        # Стандарт ATX 3.x для 12VHPWR / 12V-2x6 — З
        if gpu and _is_native_12v(gpu.power_connector):
            version = str(psu.atx_version or "")
            generation = _parse_generation(version)
            if version and generation is not None and generation < 3:
                self._warn(
                    f"Видеокарте нужен разъём 12VHPWR/12V-2x6 — рекомендуется блок питания "
                    f"стандарта ATX 3.x, а текущий {version}",
                    "psu", "gpu",
                )
            elif not version:
                self._warn(
                    "Видеокарте нужен разъём 12VHPWR/12V-2x6 — проверьте, что блок питания "
                    "соответствует стандарту ATX 3.x",
                    "psu", "gpu",
                )

        self._ok("Блок питания подходит для сборки", "psu")

    # ==================================================================
    # Корпус ↔ плата и кулер
    # ==================================================================

    def _check_case(self):
        case = self.components.get("case")
        if not case:
            return

        mb = self.components.get("motherboard")

        # Форм-фактор платы ↔ корпус — Н
        if mb and mb.form_factor:
            supported = list(case.supported_form_factors or [])
            if mb.form_factor not in supported:
                self._fail(
                    f"Корпус не поддерживает форм-фактор материнской платы {mb.form_factor} "
                    f"(поддерживаются: {', '.join(supported) if supported else '—'})",
                    "case", "motherboard",
                )
                return

        # USB-C передней панели ↔ внутренний разъём на плате — З
        if _has_usb_c(case.front_ports) and mb and isinstance(mb.usb_ports, dict):
            headers = mb.usb_ports.get("internal_headers") or mb.usb_ports.get("front_headers") or {}
            if not _has_usb_c(headers):
                self._warn(
                    "У корпуса есть разъём USB-C на передней панели, а на материнской плате нет "
                    "внутреннего коннектора USB Type-C — подключить его некуда",
                    "case", "motherboard",
                )

        self._ok("Корпус совместим с материнской платой", "case")

    # ==================================================================
    # Сводные проверки сборки
    # ==================================================================

    def _check_build_level(self):
        # Нет обязательного компонента — З
        missing = [name for name in self.REQUIRED_COMPONENTS if name not in self.components]
        if missing:
            self._warn(
                "В сборке нет обязательных компонентов: " + ", ".join(missing),
                "build",
            )

        # Нет вывода изображения — Н
        cpu = self.components.get("cpu")
        gpu = self.components.get("gpu")
        if cpu and not gpu and not (cpu.integrated_graphics_model or ""):
            self._fail(
                "У процессора нет встроенной графики, а дискретная видеокарта не выбрана — "
                "изображения на мониторе не будет",
                "cpu", "gpu",
            )

        # Дисбаланс CPU и GPU (узкое место) — З
        if cpu and gpu:
            if cpu.tdp_watts >= 125 and (gpu.tdp_watts or 0) <= 150:
                self._warn(
                    "Возможное узкое место: топовый процессор с видеокартой начального уровня — "
                    "в играх производительность упрётся в видеокарту",
                    "cpu", "gpu",
                )
            elif cpu.tdp_watts <= 65 and (gpu.tdp_watts or 0) >= 250:
                self._warn(
                    "Возможное узкое место: мощная видеокарта с процессором начального уровня — "
                    "процессор не сможет полностью загрузить видеокарту",
                    "cpu", "gpu",
                )

        # Требования Windows 11 — З
        if cpu and cpu.release_year and cpu.release_year < 2021:
            self._warn(
                f"Процессор {cpu.release_year} года выпуска может официально не поддерживаться "
                f"Windows 11 — проверьте список Microsoft, а также наличие TPM 2.0 и UEFI на плате",
                "cpu", "motherboard",
            )

    # ==================================================================
    # Итог
    # ==================================================================

    def _calculate_overall_status(self) -> CompatibilityStatus:
        if not self.results:
            return CompatibilityStatus.COMPATIBLE
        if any(r.status == CompatibilityStatus.INCOMPATIBLE for r in self.results):
            return CompatibilityStatus.INCOMPATIBLE
        if any(r.status == CompatibilityStatus.WARNING for r in self.results):
            return CompatibilityStatus.WARNING
        return CompatibilityStatus.COMPATIBLE

    def _generate_summary(self, overall_status: CompatibilityStatus) -> str:
        if overall_status == CompatibilityStatus.INCOMPATIBLE:
            return "Обнаружены критические проблемы совместимости — ПК не запустится"
        if overall_status == CompatibilityStatus.WARNING:
            return "ПК запустится, но есть замечания по совместимости"
        return "Все комплектующие полностью совместимы"
