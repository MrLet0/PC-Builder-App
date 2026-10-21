BEGIN TRANSACTION;
CREATE TABLE IF NOT EXISTS "cooler" (
	"id"	INTEGER,
	"name"	TEXT NOT NULL,
	"manufacturer"	TEXT NOT NULL,
	"type"	TEXT NOT NULL,
	"supported_sockets"	TEXT NOT NULL,
	"height_mm"	INTEGER,
	"fan_size_mm"	INTEGER,
	"max_tdp_watts"	INTEGER,
	"price"	REAL,
	"image_path"	TEXT,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "cpu" (
	"id"	INTEGER,
	"name"	TEXT NOT NULL,
	"manufacturer"	TEXT NOT NULL,
	"socket"	TEXT NOT NULL,
	"cores"	INTEGER NOT NULL,
	"threads"	INTEGER NOT NULL,
	"base_clock_ghz"	REAL,
	"boost_clock_ghz"	REAL,
	"tdp_watts"	INTEGER NOT NULL,
	"has_igpu"	INTEGER NOT NULL DEFAULT 0,
	"memory_type"	TEXT,
	"max_memory_gb"	INTEGER,
	"memory_channels"	INTEGER,
	"price"	REAL,
	"image_path"	TEXT,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "gpu" (
	"id"	INTEGER,
	"name"	TEXT NOT NULL,
	"manufacturer"	TEXT NOT NULL,
	"vram_gb"	INTEGER,
	"pcie_version"	TEXT,
	"length_mm"	INTEGER,
	"slot_width"	INTEGER,
	"tdp_watts"	INTEGER NOT NULL,
	"power_connector"	TEXT,
	"recommended_psu_watts"	INTEGER,
	"price"	REAL,
	"image_path"	TEXT,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "motherboard" (
	"id"	INTEGER,
	"name"	TEXT NOT NULL,
	"manufacturer"	TEXT NOT NULL,
	"socket"	TEXT NOT NULL,
	"chipset"	TEXT,
	"form_factor"	TEXT NOT NULL,
	"ram_type"	TEXT NOT NULL,
	"ram_slots"	INTEGER NOT NULL,
	"max_ram_gb"	INTEGER NOT NULL,
	"max_memory_speed_mhz"	INTEGER,
	"pcie_x16_version"	TEXT,
	"pcie_x16_slots"	INTEGER DEFAULT 1,
	"m2_slots"	INTEGER DEFAULT 0,
	"sata_ports"	INTEGER DEFAULT 0,
	"wifi"	INTEGER DEFAULT 0,
	"bluetooth"	INTEGER DEFAULT 0,
	"price"	REAL,
	"image_path"	TEXT,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "pc_case" (
	"id"	INTEGER,
	"name"	TEXT NOT NULL,
	"manufacturer"	TEXT NOT NULL,
	"supported_form_factors"	TEXT NOT NULL,
	"max_gpu_length_mm"	INTEGER,
	"max_cooler_height_mm"	INTEGER,
	"max_psu_length_mm"	INTEGER,
	"psu_form_factor"	TEXT,
	"supported_fans"	TEXT,
	"price"	REAL,
	"image_path"	TEXT,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "psu" (
	"id"	INTEGER,
	"name"	TEXT NOT NULL,
	"manufacturer"	TEXT NOT NULL,
	"wattage"	INTEGER NOT NULL,
	"efficiency_rating"	TEXT,
	"modular"	TEXT,
	"form_factor"	TEXT,
	"cpu_power_connectors"	TEXT,
	"gpu_power_connectors "	TEXT,
	"price"	REAL,
	"image_path"	TEXT,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "ram" (
	"id"	INTEGER,
	"name"	TEXT NOT NULL,
	"manufacturer"	TEXT NOT NULL,
	"type"	TEXT NOT NULL,
	"modules"	INTEGER DEFAULT 1,
	"capacity_gb"	INTEGER NOT NULL,
	"speed_mhz"	INTEGER,
	"timings"	TEXT,
	"price"	REAL,
	"image_path"	TEXT,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "storage" (
	"id"	INTEGER,
	"name"	TEXT NOT NULL,
	"manufacturer"	TEXT NOT NULL,
	"type"	TEXT NOT NULL,
	"size"	TEXT NOT NULL,
	"interface"	TEXT NOT NULL,
	"capacity_gb"	INTEGER NOT NULL,
	"read_speed_mbps"	INTEGER NOT NULL,
	"write_speed_mbps"	INTEGER NOT NULL,
	"price"	REAL,
	"image_path"	TEXT,
	PRIMARY KEY("id" AUTOINCREMENT)
);
COMMIT;
