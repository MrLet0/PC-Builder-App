"""Юнит-тесты для CompatibilityEngine.

Не требуют базы данных — компоненты передаются как dict/obj-заглушки.
"""

import pytest
from app.services.compatibility_service import CompatibilityEngine, CompatibilityStatus


# ---------------------------------------------------------------------------
# Заглушки для ORM-моделей (dataclass-подобные объекты)
# ---------------------------------------------------------------------------

class _Mock:
    """Заглушка, возвращающая None для отсутствующих атрибутов."""
    def __init__(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)

    def __getattr__(self, name):
        return None

class MockCPU(_Mock):
    pass

class MockMotherboard(_Mock):
    pass

class MockRAM(_Mock):
    pass

class MockGPU(_Mock):
    pass

class MockStorage(_Mock):
    pass

class MockPSU(_Mock):
    pass

class MockCase(_Mock):
    pass

class MockAirCooler(_Mock):
    pass

class MockAIOCooler(_Mock):
    pass


# ---------------------------------------------------------------------------
# Вспомогательные
# ---------------------------------------------------------------------------

def _find_result(results, component_type):
    """Найти первый результат по component_type."""
    for r in results:
        if r.component_type == component_type:
            return r
    return None


def _has_result(results, component_type, status):
    """Есть ли результат с данным status и component_type."""
    return any(
        r.component_type == component_type and r.status == status
        for r in results
    )


# ===================================================================
# CPU ↔ Motherboard
# ===================================================================

class TestCPU_Motherboard:
    def test_socket_match(self):
        engine = CompatibilityEngine({
            "cpu": MockCPU(socket="AM5", memory_type=["DDR5"], unlocked=True),
            "motherboard": MockMotherboard(socket="AM5", ram_type="DDR5", supports_cpu_overclocking=True),
        })
        res = engine.check_all()
        assert res.overall_status == CompatibilityStatus.COMPATIBLE
        assert _find_result(res.results, "cpu").status == CompatibilityStatus.COMPATIBLE

    def test_socket_mismatch(self):
        engine = CompatibilityEngine({
            "cpu": MockCPU(socket="AM5", memory_type=["DDR5"]),
            "motherboard": MockMotherboard(socket="LGA1700", ram_type="DDR5"),
        })
        res = engine.check_all()
        assert _has_result(res.results, "cpu", CompatibilityStatus.INCOMPATIBLE)

    def test_architecture_not_supported(self):
        engine = CompatibilityEngine({
            "cpu": MockCPU(socket="AM5", architecture="Zen 5", memory_type=["DDR5"]),
            "motherboard": MockMotherboard(
                socket="AM5", ram_type="DDR5",
                supported_cpu_architectures=["Zen 4"],
            ),
        })
        res = engine.check_all()
        assert _has_result(res.results, "cpu", CompatibilityStatus.INCOMPATIBLE)

    def test_memory_type_mismatch(self):
        engine = CompatibilityEngine({
            "cpu": MockCPU(socket="AM5", memory_type=["DDR4"]),
            "motherboard": MockMotherboard(socket="AM5", ram_type="DDR5"),
        })
        res = engine.check_all()
        assert _has_result(res.results, "cpu", CompatibilityStatus.INCOMPATIBLE)

    def test_overclocking_disabled_on_cpu_unlocked(self):
        engine = CompatibilityEngine({
            "cpu": MockCPU(socket="AM5", memory_type=["DDR5"], unlocked=True),
            "motherboard": MockMotherboard(socket="AM5", ram_type="DDR5", supports_cpu_overclocking=False),
        })
        res = engine.check_all()
        assert _has_result(res.results, "cpu", CompatibilityStatus.WARNING)

    def test_overclocking_enabled_no_warning(self):
        engine = CompatibilityEngine({
            "cpu": MockCPU(socket="AM5", memory_type=["DDR5"], unlocked=True),
            "motherboard": MockMotherboard(socket="AM5", ram_type="DDR5", supports_cpu_overclocking=True),
        })
        res = engine.check_all()
        assert not _has_result(res.results, "cpu", CompatibilityStatus.WARNING)


# ===================================================================
# RAM ↔ Motherboard + CPU
# ===================================================================

class TestRAM:
    def test_ram_type_mismatch(self):
        engine = CompatibilityEngine({
            "ram": MockRAM(type="DDR4", capacity_gb=16, modules=1),
            "motherboard": MockMotherboard(ram_type="DDR5", ram_slots=4, max_ram_gb=128),
        })
        res = engine.check_all()
        assert _has_result(res.results, "ram", CompatibilityStatus.INCOMPATIBLE)

    def test_too_many_modules(self):
        engine = CompatibilityEngine({
            "ram": MockRAM(type="DDR5", capacity_gb=16, modules=5),
            "motherboard": MockMotherboard(ram_type="DDR5", ram_slots=4, max_ram_gb=128),
        })
        res = engine.check_all()
        assert _has_result(res.results, "ram", CompatibilityStatus.INCOMPATIBLE)

    def test_exceeds_motherboard_capacity(self):
        engine = CompatibilityEngine({
            "ram": MockRAM(type="DDR5", capacity_gb=64, modules=4),
            "motherboard": MockMotherboard(ram_type="DDR5", ram_slots=4, max_ram_gb=128),
        })
        res = engine.check_all()
        assert _has_result(res.results, "ram", CompatibilityStatus.INCOMPATIBLE)

    def test_exceeds_cpu_capacity(self):
        engine = CompatibilityEngine({
            "ram": MockRAM(type="DDR5", capacity_gb=64, modules=4),
            "motherboard": MockMotherboard(ram_type="DDR5", ram_slots=4, max_ram_gb=256),
            "cpu": MockCPU(max_memory_gb=128, memory_type=["DDR5"]),
        })
        res = engine.check_all()
        assert _has_result(res.results, "ram", CompatibilityStatus.INCOMPATIBLE)

    def test_speed_too_high(self):
        engine = CompatibilityEngine({
            "ram": MockRAM(type="DDR5", capacity_gb=16, modules=2, speed_mhz=7200),
            "motherboard": MockMotherboard(ram_type="DDR5", ram_slots=4, max_ram_gb=128, max_memory_speed_mhz=6400),
            "cpu": MockCPU(memory_type=["DDR5"], memory_max_speed_mhz=5600),
        })
        res = engine.check_all()
        assert _has_result(res.results, "ram", CompatibilityStatus.WARNING)

    def test_single_module_dual_channel_warning(self):
        engine = CompatibilityEngine({
            "ram": MockRAM(type="DDR5", capacity_gb=32, modules=1),
            "motherboard": MockMotherboard(ram_type="DDR5", ram_slots=4, max_ram_gb=128),
            "cpu": MockCPU(memory_type=["DDR5"], memory_channels=2),
        })
        res = engine.check_all()
        assert _has_result(res.results, "ram", CompatibilityStatus.WARNING)

    def test_ram_compatible(self):
        engine = CompatibilityEngine({
            "ram": MockRAM(type="DDR5", capacity_gb=16, modules=2, speed_mhz=6000),
            "motherboard": MockMotherboard(ram_type="DDR5", ram_slots=4, max_ram_gb=128, max_memory_speed_mhz=6400),
            "cpu": MockCPU(memory_type=["DDR5"], memory_max_speed_mhz=5600),
        })
        res = engine.check_all()
        assert _find_result(res.results, "ram").status == CompatibilityStatus.COMPATIBLE


# ===================================================================
# GPU
# ===================================================================

class TestGPU:
    def test_gpu_too_long_for_case(self):
        engine = CompatibilityEngine({
            "gpu": MockGPU(length_mm=350, tdp_watts=300, power_connector=None, recommended_psu_watts=750),
            "case": MockCase(max_gpu_length_mm=320),
        })
        res = engine.check_all()
        assert _has_result(res.results, "gpu", CompatibilityStatus.INCOMPATIBLE)

    def test_gpu_pcie_version_mismatch(self):
        engine = CompatibilityEngine({
            "gpu": MockGPU(pcie_version="5.0", tdp_watts=200, power_connector=None, recommended_psu_watts=600),
            "motherboard": MockMotherboard(pcie_slots=[
                {"slot": "PCIEX16_1", "version": "4.0", "lanes": "x16"},
            ]),
        })
        res = engine.check_all()
        assert _has_result(res.results, "gpu", CompatibilityStatus.WARNING)

    def test_gpu_psu_connector_missing(self):
        engine = CompatibilityEngine({
            "gpu": MockGPU(tdp_watts=300, power_connector="12VHPWR", recommended_psu_watts=850),
            "psu": MockPSU(
                wattage=850,
                gpu_power_connectors=[{"type": "PCIe_6+2_PIN", "quantity": 2}],
            ),
        })
        res = engine.check_all()
        assert _has_result(res.results, "gpu", CompatibilityStatus.INCOMPATIBLE)

    def test_gpu_psu_recommended_low(self):
        engine = CompatibilityEngine({
            "gpu": MockGPU(tdp_watts=300, power_connector=None, recommended_psu_watts=850),
            "psu": MockPSU(wattage=650, gpu_power_connectors=[], cpu_power_connectors=[]),
        })
        res = engine.check_all()
        assert _has_result(res.results, "gpu", CompatibilityStatus.INCOMPATIBLE)


# ===================================================================
# Storage
# ===================================================================

class TestStorage:
    def test_m2_nvme_no_pcie_slot(self):
        engine = CompatibilityEngine({
            "storage": MockStorage(form_factor="M.2 2280", interface="PCIe 4.0 x4"),
            "motherboard": MockMotherboard(
                m2_slots_details=[{"slot": "M2_1", "interface": "SATA"}],
            ),
        })
        res = engine.check_all()
        assert _has_result(res.results, "storage", CompatibilityStatus.INCOMPATIBLE)

    def test_sata_no_ports(self):
        engine = CompatibilityEngine({
            "storage": MockStorage(interface="SATA 6Gb/s"),
            "motherboard": MockMotherboard(sata_ports=0),
        })
        res = engine.check_all()
        assert _has_result(res.results, "storage", CompatibilityStatus.INCOMPATIBLE)

    def test_ssd_pcie_generation_lower(self):
        engine = CompatibilityEngine({
            "storage": MockStorage(pcie_generation="5.0"),
            "motherboard": MockMotherboard(
                m2_slots_details=[{"slot": "M2_1", "interface": "PCIe 4.0 x4"}],
            ),
        })
        res = engine.check_all()
        assert _has_result(res.results, "storage", CompatibilityStatus.WARNING)


# ===================================================================
# Cooling
# ===================================================================

class TestCooling:
    def test_air_cooler_socket_mismatch(self):
        engine = CompatibilityEngine({
            "cpu": MockCPU(socket="LGA1700", tdp_watts=125),
            "air_cooler": MockAirCooler(
                supported_sockets=["AM5", "AM4"],
                max_tdp_watts=200,
            ),
        })
        res = engine.check_all()
        assert _has_result(res.results, "air_cooler", CompatibilityStatus.INCOMPATIBLE)

    def test_air_cooler_tdp_exceeded(self):
        engine = CompatibilityEngine({
            "cpu": MockCPU(socket="AM5", tdp_watts=170),
            "air_cooler": MockAirCooler(
                supported_sockets=["AM5"],
                max_tdp_watts=120,
            ),
        })
        res = engine.check_all()
        assert _has_result(res.results, "air_cooler", CompatibilityStatus.WARNING)

    def test_air_cooler_height_exceeds_case(self):
        engine = CompatibilityEngine({
            "cpu": MockCPU(socket="AM5", tdp_watts=65),
            "air_cooler": MockAirCooler(
                supported_sockets=["AM5"],
                height_mm=180,
            ),
            "case": MockCase(max_cooler_height_mm=170),
        })
        res = engine.check_all()
        assert _has_result(res.results, "air_cooler", CompatibilityStatus.INCOMPATIBLE)

    def test_aio_socket_mismatch(self):
        engine = CompatibilityEngine({
            "cpu": MockCPU(socket="LGA1700", tdp_watts=125),
            "aio_cooler": MockAIOCooler(
                supported_sockets=["AM5", "AM4"],
                radiator_size_mm=240,
            ),
        })
        res = engine.check_all()
        assert _has_result(res.results, "aio_cooler", CompatibilityStatus.INCOMPATIBLE)

    def test_aio_radiator_too_big(self):
        engine = CompatibilityEngine({
            "cpu": MockCPU(socket="AM5", tdp_watts=120),
            "aio_cooler": MockAIOCooler(
                supported_sockets=["AM5"],
                radiator_size_mm=360,
            ),
            "case": MockCase(radiator_support=[{"position": "top", "radiator_size_mm": 240}]),
        })
        res = engine.check_all()
        assert _has_result(res.results, "aio_cooler", CompatibilityStatus.INCOMPATIBLE)

    def test_no_cooler_warning(self):
        engine = CompatibilityEngine({
            "cpu": MockCPU(socket="AM5", tdp_watts=65),
        })
        res = engine.check_all()
        assert _has_result(res.results, "cpu", CompatibilityStatus.WARNING)


# ===================================================================
# PSU
# ===================================================================

class TestPSU:
    def test_insufficient_power(self):
        engine = CompatibilityEngine({
            "psu": MockPSU(wattage=400),
            "cpu": MockCPU(tdp_watts=125),
            "gpu": MockGPU(tdp_watts=300),
        })
        res = engine.check_all()
        assert _has_result(res.results, "psu", CompatibilityStatus.INCOMPATIBLE)

    def test_power_low_headroom(self):
        engine = CompatibilityEngine({
            "psu": MockPSU(wattage=600),
            "cpu": MockCPU(tdp_watts=65),
            "gpu": MockGPU(tdp_watts=150),
        })
        res = engine.check_all()
        # ~280W + 50 = 330W, 600W > 330*1.3=429 → compatible
        assert _find_result(res.results, "psu").status == CompatibilityStatus.COMPATIBLE

    def test_no_eps_connector(self):
        engine = CompatibilityEngine({
            "psu": MockPSU(
                wattage=750,
                cpu_power_connectors=[{"type": "PCIe_6+2_PIN", "quantity": 2}],
            ),
            "cpu": MockCPU(tdp_watts=65),
        })
        res = engine.check_all()
        assert _has_result(res.results, "psu", CompatibilityStatus.INCOMPATIBLE)

    def test_psu_form_factor_mismatch(self):
        engine = CompatibilityEngine({
            "psu": MockPSU(wattage=550, form_factor="SFX"),
            "case": MockCase(psu_form_factor="ATX"),
        })
        res = engine.check_all()
        assert _has_result(res.results, "psu", CompatibilityStatus.INCOMPATIBLE)

    def test_psu_too_long_for_case(self):
        engine = CompatibilityEngine({
            "psu": MockPSU(wattage=750, form_factor="ATX", length_mm=200),
            "case": MockCase(psu_form_factor="ATX", max_psu_length_mm=180),
        })
        res = engine.check_all()
        assert _has_result(res.results, "psu", CompatibilityStatus.WARNING)

    def test_atx3_missing_for_12v_connector(self):
        engine = CompatibilityEngine({
            "psu": MockPSU(
                wattage=750,
                atx_version="ATX 2.4",
                cpu_power_connectors=[{"type": "EPS_4+4_PIN", "quantity": 2}],
                gpu_power_connectors=[{"type": "PCIe_6+2_PIN", "quantity": 2}],
            ),
            "gpu": MockGPU(tdp_watts=300, power_connector="12V_2x6"),
            "cpu": MockCPU(tdp_watts=65),
        })
        res = engine.check_all()
        assert _has_result(res.results, "psu", CompatibilityStatus.WARNING)


# ===================================================================
# Case
# ===================================================================

class TestCase:
    def test_form_factor_mismatch(self):
        engine = CompatibilityEngine({
            "motherboard": MockMotherboard(form_factor="E-ATX"),
            "case": MockCase(supported_form_factors=["ATX", "Micro-ATX", "Mini-ITX"]),
        })
        res = engine.check_all()
        assert _has_result(res.results, "case", CompatibilityStatus.INCOMPATIBLE)

    def test_cooler_height_exceeds_case(self):
        engine = CompatibilityEngine({
            "cpu": MockCPU(socket="AM5", tdp_watts=65),
            "air_cooler": MockAirCooler(supported_sockets=["AM5"], height_mm=180),
            "case": MockCase(supported_form_factors=["ATX"], max_cooler_height_mm=170),
        })
        res = engine.check_all()
        assert _has_result(res.results, "case", CompatibilityStatus.INCOMPATIBLE)

    def test_usb_c_port_no_header(self):
        engine = CompatibilityEngine({
            "case": MockCase(
                front_ports=[
                    {"type": "USB-C", "quantity": 1},
                ],
            ),
            "motherboard": MockMotherboard(
                usb_ports={"internal_headers": {"usb_2_0": 2, "usb_5gbps": 1}},
            ),
        })
        res = engine.check_all()
        assert _has_result(res.results, "case", CompatibilityStatus.WARNING)

    def test_case_compatible(self):
        engine = CompatibilityEngine({
            "motherboard": MockMotherboard(form_factor="ATX"),
            "case": MockCase(supported_form_factors=["E-ATX", "ATX", "Micro-ATX", "Mini-ITX"]),
        })
        res = engine.check_all()
        assert _find_result(res.results, "case").status == CompatibilityStatus.COMPATIBLE


# ===================================================================
# Build-level checks
# ===================================================================

class TestBuildLevel:
    def test_missing_components(self):
        engine = CompatibilityEngine({
            "cpu": MockCPU(socket="AM5", memory_type=["DDR5"], tdp_watts=65),
            "motherboard": MockMotherboard(socket="AM5", ram_type="DDR5"),
            # missing: ram, psu, storage
        })
        res = engine.check_all()
        assert _has_result(res.results, "build", CompatibilityStatus.WARNING)

    def test_no_igpu_no_dgpu(self):
        engine = CompatibilityEngine({
            "cpu": MockCPU(
                socket="AM5", memory_type=["DDR5"], tdp_watts=65,
                integrated_graphics_model=None,
            ),
            "motherboard": MockMotherboard(socket="AM5", ram_type="DDR5"),
            "ram": MockRAM(type="DDR5", capacity_gb=16, modules=2),
            "psu": MockPSU(wattage=550, cpu_power_connectors=[{"type": "EPS_4+4_PIN", "quantity": 2}]),
            "storage": MockStorage(interface="PCIe 4.0 x4", capacity_gb=500),
            # no GPU
        })
        res = engine.check_all()
        assert _has_result(res.results, "build", CompatibilityStatus.INCOMPATIBLE)

    def test_has_igpu_no_dgpu_ok(self):
        engine = CompatibilityEngine({
            "cpu": MockCPU(
                socket="AM5", memory_type=["DDR5"], tdp_watts=65,
                integrated_graphics_model="AMD Radeon Graphics",
            ),
            "motherboard": MockMotherboard(socket="AM5", ram_type="DDR5"),
            "ram": MockRAM(type="DDR5", capacity_gb=16, modules=2),
            "psu": MockPSU(wattage=550, cpu_power_connectors=[{"type": "EPS_4+4_PIN", "quantity": 2}]),
            "storage": MockStorage(interface="PCIe 4.0 x4", capacity_gb=500),
            # no GPU — ok because iGPU present
        })
        res = engine.check_all()
        assert not _has_result(res.results, "build", CompatibilityStatus.INCOMPATIBLE)

    def test_cpu_gpu_bottleneck_high_cpu_low_gpu(self):
        engine = CompatibilityEngine({
            "cpu": MockCPU(socket="AM5", memory_type=["DDR5"], tdp_watts=170),
            "motherboard": MockMotherboard(socket="AM5", ram_type="DDR5"),
            "ram": MockRAM(type="DDR5", capacity_gb=16, modules=2),
            "psu": MockPSU(wattage=850, cpu_power_connectors=[{"type": "EPS_4+4_PIN", "quantity": 2}]),
            "storage": MockStorage(interface="PCIe 4.0 x4", capacity_gb=500),
            "gpu": MockGPU(tdp_watts=115),
        })
        res = engine.check_all()
        assert _has_result(res.results, "build", CompatibilityStatus.WARNING)

    def test_cpu_gpu_bottleneck_low_cpu_high_gpu(self):
        engine = CompatibilityEngine({
            "cpu": MockCPU(socket="AM5", memory_type=["DDR5"], tdp_watts=65),
            "motherboard": MockMotherboard(socket="AM5", ram_type="DDR5"),
            "ram": MockRAM(type="DDR5", capacity_gb=16, modules=2),
            "psu": MockPSU(wattage=850, cpu_power_connectors=[{"type": "EPS_4+4_PIN", "quantity": 2}]),
            "storage": MockStorage(interface="PCIe 4.0 x4", capacity_gb=500),
            "gpu": MockGPU(tdp_watts=300),
        })
        res = engine.check_all()
        assert _has_result(res.results, "build", CompatibilityStatus.WARNING)

    def test_windows11_old_cpu(self):
        engine = CompatibilityEngine({
            "cpu": MockCPU(
                socket="AM4", memory_type=["DDR4"], tdp_watts=65,
                release_year=2019,
            ),
            "motherboard": MockMotherboard(socket="AM4", ram_type="DDR4"),
            "ram": MockRAM(type="DDR4", capacity_gb=16, modules=2),
            "psu": MockPSU(wattage=550, cpu_power_connectors=[{"type": "EPS_4+4_PIN", "quantity": 2}]),
            "storage": MockStorage(interface="SATA 6Gb/s", capacity_gb=500),
        })
        res = engine.check_all()
        assert _has_result(res.results, "build", CompatibilityStatus.WARNING)

    def test_full_build_compatible(self):
        """Полная сборка без проблем."""
        engine = CompatibilityEngine({
            "cpu": MockCPU(
                socket="AM5", architecture="Zen 5", memory_type=["DDR5"],
                tdp_watts=65, unlocked=True,
                integrated_graphics_model="AMD Radeon Graphics",
                memory_max_speed_mhz=5600,
            ),
            "motherboard": MockMotherboard(
                socket="AM5", ram_type="DDR5", ram_slots=4, max_ram_gb=256,
                max_memory_speed_mhz=6400, sata_ports=4,
                supported_cpu_architectures=["Zen 4", "Zen 5"],
                supports_cpu_overclocking=True,
                pcie_slots=[{"slot": "PCIEX16_1", "version": "5.0", "lanes": "x16"}],
                m2_slots_details=[{"slot": "M2_1", "interface": "PCIe 4.0 x4"}],
                usb_ports={"internal_headers": {"usb_2_0": 2, "usb_type_c": 1}},
            ),
            "ram": MockRAM(type="DDR5", capacity_gb=16, modules=2, speed_mhz=6000),
            "gpu": MockGPU(
                tdp_watts=220, length_mm=280,
                recommended_psu_watts=650,
                power_connector=None,
                pcie_version="4.0",
            ),
            "storage": MockStorage(
                form_factor="M.2 2280", interface="PCIe 4.0 x4",
                capacity_gb=1000, pcie_generation="4.0",
            ),
            "psu": MockPSU(
                wattage=750, form_factor="ATX",
                atx_version="ATX 3.0",
                cpu_power_connectors=[{"type": "EPS_4+4_PIN", "quantity": 2}],
                gpu_power_connectors=[
                    {"type": "12V_2x6", "quantity": 1},
                    {"type": "PCIe_6+2_PIN", "quantity": 3},
                ],
                sata_power_connectors=[{"type": "SATA_POWER", "quantity": 8}],
            ),
            "case": MockCase(
                supported_form_factors=["E-ATX", "ATX", "Micro-ATX", "Mini-ITX"],
                max_gpu_length_mm=392,
                max_cooler_height_mm=180,
                max_psu_length_mm=220,
                psu_form_factor="ATX",
                front_ports=[{"type": "USB-C", "quantity": 1}],
                radiator_support=[{"position": "top", "radiator_size_mm": 360}],
                drive_bays=[{"type": "2.5_inch", "quantity": 4}],
            ),
        })
        res = engine.check_all()
        # Должно быть COMPATIBLE или WARNING (USB-C header — единственное возможное замечание)
        assert res.can_boot
        # Проверим, что нет несовместимостей
        assert not _has_result(res.results, "build", CompatibilityStatus.INCOMPATIBLE)
