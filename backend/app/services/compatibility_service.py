from typing import Any
from app.schemas import CompatibilityStatus, ComponentCompatibility, CompatibilityCheckResponse


class CompatibilityEngine:
    def __init__(self, components: dict[str, Any]):
        self.components = components
        self.results: list[ComponentCompatibility] = []

    def check_all(self) -> CompatibilityCheckResponse:
        self.results = []
        self._check_cpu_motherboard()
        self._check_ram_motherboard()
        self._check_gpu_compatibility()
        self._check_cooling()
        self._check_psu()
        self._check_case()
        self._check_storage()
        overall_status = self._calculate_overall_status()
        can_boot = overall_status != CompatibilityStatus.INCOMPATIBLE
        summary = self._generate_summary(overall_status, can_boot)
        return CompatibilityCheckResponse(
            overall_status=overall_status,
            can_boot=can_boot,
            results=self.results,
            summary=summary,
        )

    def _check_cpu_motherboard(self):
        cpu = self.components.get("cpu")
        motherboard = self.components.get("motherboard")
        if not cpu or not motherboard:
            return
        if cpu.socket != motherboard.socket:
            self.results.append(ComponentCompatibility(
                component_type="cpu",
                status=CompatibilityStatus.INCOMPATIBLE,
                message=f"❌ CPU сокет {cpu.socket} не совместим с материнской платой {motherboard.socket}"
            ))
            return
        if cpu.memory_type and motherboard.ram_type:
            cpu_memory_types = [m.strip() for m in cpu.memory_type]
            if motherboard.ram_type not in cpu_memory_types:
                self.results.append(ComponentCompatibility(
                    component_type="cpu",
                    status=CompatibilityStatus.WARNING,
                    message=f"⚠️ Несоответствие типов памяти CPU и материнской платы"
                ))
                return
        self.results.append(ComponentCompatibility(
            component_type="cpu",
            status=CompatibilityStatus.COMPATIBLE,
            message=f"✅ CPU совместим с материнской платой"
        ))

    def _check_ram_motherboard(self):
        ram = self.components.get("ram")
        motherboard = self.components.get("motherboard")
        if not ram or not motherboard:
            return
        if ram.type != motherboard.ram_type:
            self.results.append(ComponentCompatibility(
                component_type="ram",
                status=CompatibilityStatus.INCOMPATIBLE,
                message=f"❌ RAM типа {ram.type} не совместима с материнской платой ({motherboard.ram_type})"
            ))
            return
        if ram.speed_mhz and motherboard.max_memory_speed_mhz and ram.speed_mhz > motherboard.max_memory_speed_mhz:
            self.results.append(ComponentCompatibility(
                component_type="ram",
                status=CompatibilityStatus.WARNING,
                message=f"⚠️ RAM будет работать на пониженной частоте"
            ))
            return
        self.results.append(ComponentCompatibility(
            component_type="ram",
            status=CompatibilityStatus.COMPATIBLE,
            message=f"✅ RAM совместима с материнской платой"
        ))

    def _check_gpu_compatibility(self):
        gpu = self.components.get("gpu")
        case = self.components.get("case")
        if not gpu:
            return
        if case and gpu.length_mm and case.max_gpu_length_mm:
            if gpu.length_mm > case.max_gpu_length_mm:
                self.results.append(ComponentCompatibility(
                    component_type="gpu",
                    status=CompatibilityStatus.INCOMPATIBLE,
                    message=f"❌ GPU не поместится в корпус"
                ))
                return
        self.results.append(ComponentCompatibility(
            component_type="gpu",
            status=CompatibilityStatus.COMPATIBLE,
            message=f"✅ GPU совместима с системой"
        ))

    def _check_cooling(self):
        cpu = self.components.get("cpu")
        air_cooler = self.components.get("air_cooler")
        aio_cooler = self.components.get("aio_cooler")
        case = self.components.get("case")
        cooler = air_cooler or aio_cooler
        if not cooler or not cpu:
            return
        cooler_type = "air_cooler" if air_cooler else "aio_cooler"
        if cpu.socket not in cooler.supported_sockets:
            self.results.append(ComponentCompatibility(
                component_type=cooler_type,
                status=CompatibilityStatus.INCOMPATIBLE,
                message=f"❌ Кулер не поддерживает сокет {cpu.socket}"
            ))
            return
        if cooler.max_tdp_watts and cpu.tdp_watts > cooler.max_tdp_watts:
            self.results.append(ComponentCompatibility(
                component_type=cooler_type,
                status=CompatibilityStatus.WARNING,
                message=f"⚠️ TDP CPU превышает возможности кулера"
            ))
            return
        self.results.append(ComponentCompatibility(
            component_type=cooler_type,
            status=CompatibilityStatus.COMPATIBLE,
            message=f"✅ Система охлаждения совместима"
        ))

    def _check_psu(self):
        psu = self.components.get("psu")
        cpu = self.components.get("cpu")
        gpu = self.components.get("gpu")
        if not psu:
            return
        total_tdp = 0
        if cpu:
            total_tdp += cpu.tdp_watts
        if gpu:
            total_tdp += gpu.tdp_watts
        recommended = int(total_tdp * 1.3) + 100
        if psu.wattage < total_tdp + 50:
            self.results.append(ComponentCompatibility(
                component_type="psu",
                status=CompatibilityStatus.INCOMPATIBLE,
                message=f"❌ Мощности БП недостаточно"
            ))
            return
        if psu.wattage < recommended:
            self.results.append(ComponentCompatibility(
                component_type="psu",
                status=CompatibilityStatus.WARNING,
                message=f"⚠️ БП работает на пределе, рекомендуется {recommended}W+"
            ))
            return
        self.results.append(ComponentCompatibility(
            component_type="psu",
            status=CompatibilityStatus.COMPATIBLE,
            message=f"✅ БП достаточен для системы"
        ))

    def _check_case(self):
        case = self.components.get("case")
        motherboard = self.components.get("motherboard")
        if not case or not motherboard:
            return
        if motherboard.form_factor not in case.supported_form_factors:
            self.results.append(ComponentCompatibility(
                component_type="case",
                status=CompatibilityStatus.INCOMPATIBLE,
                message=f"❌ Корпус не поддерживает форм-фактор {motherboard.form_factor}"
            ))
            return
        self.results.append(ComponentCompatibility(
            component_type="case",
            status=CompatibilityStatus.COMPATIBLE,
            message=f"✅ Корпус поддерживает материнскую плату"
        ))

    def _check_storage(self):
        storage = self.components.get("storage")
        if not storage:
            return
        self.results.append(ComponentCompatibility(
            component_type="storage",
            status=CompatibilityStatus.COMPATIBLE,
            message=f"✅ Накопитель совместим с системой"
        ))

    def _calculate_overall_status(self) -> CompatibilityStatus:
        if not self.results:
            return CompatibilityStatus.COMPATIBLE
        if any(r.status == CompatibilityStatus.INCOMPATIBLE for r in self.results):
            return CompatibilityStatus.INCOMPATIBLE
        if any(r.status == CompatibilityStatus.WARNING for r in self.results):
            return CompatibilityStatus.WARNING
        return CompatibilityStatus.COMPATIBLE

    def _generate_summary(self, overall_status: CompatibilityStatus, can_boot: bool) -> str:
        if overall_status == CompatibilityStatus.INCOMPATIBLE:
            return "🔴 Обнаружены критические проблемы совместимости"
        if overall_status == CompatibilityStatus.WARNING:
            return "🟡 ПК запустится, но есть проблемы с совместимостью"
        return "🟢 Все комплектующие полностью совместимы"
