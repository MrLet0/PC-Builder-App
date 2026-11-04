from sqlalchemy import String, Integer, Numeric, Boolean, Text, ARRAY, JSON, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class CPU(Base):
    __tablename__ = "cpu"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    manufacturer: Mapped[str] = mapped_column(Text, nullable=False)
    socket: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    cores: Mapped[int] = mapped_column(Integer, nullable=False)
    threads: Mapped[int] = mapped_column(Integer, nullable=False)
    base_clock_ghz: Mapped[float | None] = mapped_column(Numeric(4, 2))
    boost_clock_ghz: Mapped[float | None] = mapped_column(Numeric(4, 2))
    tdp_watts: Mapped[int] = mapped_column(Integer, nullable=False)
    memory_type: Mapped[list | None] = mapped_column(ARRAY(Text))
    max_memory_gb: Mapped[int | None] = mapped_column(Integer)
    memory_channels: Mapped[int | None] = mapped_column(Integer)
    price: Mapped[float | None] = mapped_column(Numeric(12, 2))
    image_path: Mapped[str | None] = mapped_column(Text)
    release_year: Mapped[int | None] = mapped_column(Integer)
    architecture: Mapped[str | None] = mapped_column(Text)
    memory_max_speed_mhz: Mapped[int | None] = mapped_column(Integer)
    integrated_graphics_model: Mapped[str | None] = mapped_column(Text)
    unlocked: Mapped[bool | None] = mapped_column(Boolean)


class GPU(Base):
    __tablename__ = "gpu"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    manufacturer: Mapped[str] = mapped_column(Text, nullable=False)
    vram_gb: Mapped[int | None] = mapped_column(Integer)
    pcie_version: Mapped[str | None] = mapped_column(Text, index=True)
    length_mm: Mapped[int | None] = mapped_column(Integer)
    slot_width: Mapped[int | None] = mapped_column(Integer)
    tdp_watts: Mapped[int] = mapped_column(Integer, nullable=False)
    power_connector: Mapped[str | None] = mapped_column(Text)
    recommended_psu_watts: Mapped[int | None] = mapped_column(Integer)
    price: Mapped[float | None] = mapped_column(Numeric(12, 2))
    image_path: Mapped[str | None] = mapped_column(Text)
    release_year: Mapped[int | None] = mapped_column(Integer)
    series: Mapped[str | None] = mapped_column(Text)
    chip_name: Mapped[str | None] = mapped_column(Text)
    height_mm: Mapped[int | None] = mapped_column(Integer)
    width_mm: Mapped[int | None] = mapped_column(Integer)
    memory_type: Mapped[str | None] = mapped_column(Text)
    memory_bus_bits: Mapped[int | None] = mapped_column(Integer)
    memory_bandwidth_gbps: Mapped[float | None] = mapped_column(Numeric(8, 2))
    display_outputs: Mapped[dict | None] = mapped_column(JSON)


class Motherboard(Base):
    __tablename__ = "motherboard"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    manufacturer: Mapped[str] = mapped_column(Text, nullable=False)
    socket: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    chipset: Mapped[str | None] = mapped_column(Text)
    form_factor: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    ram_type: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    ram_slots: Mapped[int] = mapped_column(Integer, nullable=False)
    max_ram_gb: Mapped[int] = mapped_column(Integer, nullable=False)
    max_memory_speed_mhz: Mapped[int | None] = mapped_column(Integer)
    sata_ports: Mapped[int] = mapped_column(Integer, default=0)
    wifi: Mapped[bool] = mapped_column(Boolean, default=False)
    bluetooth: Mapped[bool] = mapped_column(Boolean, default=False)
    price: Mapped[float | None] = mapped_column(Numeric(12, 2))
    image_path: Mapped[str | None] = mapped_column(Text)
    supported_cpu_architectures: Mapped[list | None] = mapped_column(ARRAY(Text))
    bios_flashback: Mapped[bool] = mapped_column(Boolean, default=False)
    supported_storage_form_factors: Mapped[list | None] = mapped_column(ARRAY(Text))
    pcie_slots: Mapped[dict | None] = mapped_column(JSON)
    m2_slots_details: Mapped[dict | None] = mapped_column(JSON)
    usb_ports: Mapped[dict | None] = mapped_column(JSON)
    front_panel_headers: Mapped[dict | None] = mapped_column(JSON)
    rgb_headers: Mapped[dict | None] = mapped_column(JSON)
    supports_cpu_overclocking: Mapped[bool] = mapped_column(Boolean, default=False)
    fan_headers: Mapped[dict | None] = mapped_column(JSON)
    pump_headers: Mapped[dict | None] = mapped_column(JSON)


class RAM(Base):
    __tablename__ = "ram"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    manufacturer: Mapped[str] = mapped_column(Text, nullable=False)
    type: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    modules: Mapped[int] = mapped_column(Integer, default=1)
    capacity_gb: Mapped[int] = mapped_column(Integer, nullable=False)
    speed_mhz: Mapped[int | None] = mapped_column(Integer, index=True)
    timings: Mapped[str | None] = mapped_column(Text)
    price: Mapped[float | None] = mapped_column(Numeric(12, 2))
    image_path: Mapped[str | None] = mapped_column(Text)
    memory_profiles: Mapped[dict | None] = mapped_column(JSON)


class Storage(Base):
    __tablename__ = "storage"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    manufacturer: Mapped[str] = mapped_column(Text, nullable=False)
    type: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    size: Mapped[str] = mapped_column(Text, nullable=False)
    interface: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    capacity_gb: Mapped[int] = mapped_column(Integer, nullable=False)
    read_speed_mbps: Mapped[int] = mapped_column(Integer, nullable=False)
    write_speed_mbps: Mapped[int] = mapped_column(Integer, nullable=False)
    price: Mapped[float | None] = mapped_column(Numeric(12, 2))
    image_path: Mapped[str | None] = mapped_column(Text)
    category: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    form_factor: Mapped[str | None] = mapped_column(Text)
    protocol: Mapped[str | None] = mapped_column(Text)
    pcie_generation: Mapped[str | None] = mapped_column(Text)
    m2_key: Mapped[str | None] = mapped_column(Text)
    pcie_lanes: Mapped[int | None] = mapped_column(Integer)
    rpm: Mapped[int | None] = mapped_column(Integer)
    dram: Mapped[bool | None] = mapped_column(Boolean)
    endurance_tbw: Mapped[int | None] = mapped_column(Integer)
    __table_args__ = (CheckConstraint(category.in_(['SATA_SSD', 'M2_SSD', 'HDD']), name='storage_category_check'),)


class PSU(Base):
    __tablename__ = "psu"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    manufacturer: Mapped[str] = mapped_column(Text, nullable=False)
    wattage: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    efficiency_rating: Mapped[str | None] = mapped_column(Text)
    modular: Mapped[str | None] = mapped_column(Text)
    form_factor: Mapped[str | None] = mapped_column(Text)
    cpu_power_connectors: Mapped[dict | None] = mapped_column(JSON)
    gpu_power_connectors: Mapped[dict | None] = mapped_column(JSON)
    price: Mapped[float | None] = mapped_column(Numeric(12, 2))
    image_path: Mapped[str | None] = mapped_column(Text)
    length_mm: Mapped[int | None] = mapped_column(Integer)
    atx_version: Mapped[str | None] = mapped_column(Text)
    sata_power_connectors: Mapped[dict | None] = mapped_column(JSON)
    __table_args__ = (CheckConstraint(modular.in_(['fully_modular', 'semi_modular', 'non_modular']), name='psu_modular_check'),)


class PCCase(Base):
    __tablename__ = "pc_case"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    manufacturer: Mapped[str] = mapped_column(Text, nullable=False)
    supported_form_factors: Mapped[list] = mapped_column(ARRAY(Text), nullable=False)
    max_gpu_length_mm: Mapped[int | None] = mapped_column(Integer)
    max_cooler_height_mm: Mapped[int | None] = mapped_column(Integer)
    max_psu_length_mm: Mapped[int | None] = mapped_column(Integer)
    psu_form_factor: Mapped[str | None] = mapped_column(Text)
    supported_fans: Mapped[dict | None] = mapped_column(JSON)
    price: Mapped[float | None] = mapped_column(Numeric(12, 2))
    image_path: Mapped[str | None] = mapped_column(Text)
    radiator_support: Mapped[dict | None] = mapped_column(JSON)
    drive_bays: Mapped[dict | None] = mapped_column(JSON)
    included_fans_count: Mapped[int | None] = mapped_column(Integer)
    front_ports: Mapped[dict | None] = mapped_column(JSON)
    side_panel_type: Mapped[str | None] = mapped_column(Text)


class AirCooler(Base):
    __tablename__ = "air_cooler"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    manufacturer: Mapped[str] = mapped_column(Text, nullable=False)
    supported_sockets: Mapped[list] = mapped_column(ARRAY(Text), nullable=False)
    height_mm: Mapped[int | None] = mapped_column(Integer)
    max_tdp_watts: Mapped[int | None] = mapped_column(Integer)
    fan_size_mm: Mapped[int | None] = mapped_column(Integer)
    fan_connector: Mapped[str | None] = mapped_column(Text)
    lighting_type: Mapped[str | None] = mapped_column(Text)
    price: Mapped[float | None] = mapped_column(Numeric(12, 2))
    image_path: Mapped[str | None] = mapped_column(Text)


class AIOCooler(Base):
    __tablename__ = "aio_cooler"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    manufacturer: Mapped[str] = mapped_column(Text, nullable=False)
    supported_sockets: Mapped[list] = mapped_column(ARRAY(Text), nullable=False)
    radiator_size_mm: Mapped[int] = mapped_column(Integer, nullable=False)
    fan_count: Mapped[int | None] = mapped_column(Integer)
    fan_size_mm: Mapped[int | None] = mapped_column(Integer)
    fan_connector: Mapped[str | None] = mapped_column(Text)
    pump_connector: Mapped[str | None] = mapped_column(Text)
    lighting_type: Mapped[str | None] = mapped_column(Text)
    max_tdp_watts: Mapped[int | None] = mapped_column(Integer)
    price: Mapped[float | None] = mapped_column(Numeric(12, 2))
    image_path: Mapped[str | None] = mapped_column(Text)
