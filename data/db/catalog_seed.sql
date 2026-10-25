-- PC Builder App catalog seed, expanded to the minimum of each requested target range.
-- Unknown or unverified optional values are NULL; no database was modified.
BEGIN;

INSERT INTO public.cpu
(name, manufacturer, socket, cores, threads, base_clock_ghz, boost_clock_ghz, tdp_watts, memory_type, max_memory_gb, memory_channels, price, image_path, release_year, architecture, memory_max_speed_mhz, integrated_graphics_model, unlocked)
VALUES
('Ryzen 5 9600X', 'AMD', 'AM5', 6, 12, 3.9, 5.4, 65, ARRAY['DDR5'], 256, 2, NULL, NULL, 2024, 'Zen 5', 5600, 'AMD Radeon Graphics', TRUE),
('Ryzen 7 9800X3D', 'AMD', 'AM5', 8, 16, 4.7, 5.2, 120, ARRAY['DDR5'], 256, 2, NULL, NULL, 2024, 'Zen 5', 5600, 'AMD Radeon Graphics', TRUE),
('Core i5-14600K', 'Intel', 'LGA1700', 14, 20, 3.5, 5.3, 125, ARRAY['DDR4', 'DDR5'], 192, 2, NULL, NULL, 2023, 'Raptor Lake Refresh', 5600, 'Intel UHD Graphics 770', TRUE),
('Core Ultra 5 245K', 'Intel', 'LGA1851', 14, 14, NULL, 5.2, 125, ARRAY['DDR5'], 192, 2, NULL, NULL, 2024, 'Arrow Lake', 6400, 'Intel Graphics', TRUE),
('Ryzen 5 7600', 'AMD', 'AM5', 6, 12, 3.8, 5.1, 65, ARRAY['DDR5'], 128, 2, NULL, NULL, 2023, 'Zen 4', 5200, 'AMD Radeon Graphics', TRUE),
('Ryzen 7 7700', 'AMD', 'AM5', 8, 16, 3.8, 5.3, 65, ARRAY['DDR5'], 128, 2, NULL, NULL, 2023, 'Zen 4', 5200, 'AMD Radeon Graphics', TRUE),
('Ryzen 9 9950X', 'AMD', 'AM5', 16, 32, 4.3, 5.7, 170, ARRAY['DDR5'], 256, 2, NULL, NULL, 2024, 'Zen 5', 5600, 'AMD Radeon Graphics', TRUE),
('Ryzen 7 9700X', 'AMD', 'AM5', 8, 16, 3.8, 5.5, 65, ARRAY['DDR5'], 256, 2, NULL, NULL, 2024, 'Zen 5', 5600, 'AMD Radeon Graphics', TRUE),
('Core i5-13600K', 'Intel', 'LGA1700', 14, 20, 3.5, 5.1, 125, ARRAY['DDR4', 'DDR5'], 192, 2, NULL, NULL, 2022, 'Raptor Lake', 5600, 'Intel UHD Graphics 770', TRUE),
('Core i7-14700K', 'Intel', 'LGA1700', 20, 28, 3.4, 5.6, 125, ARRAY['DDR4', 'DDR5'], 192, 2, NULL, NULL, 2023, 'Raptor Lake Refresh', 5600, 'Intel UHD Graphics 770', TRUE),
('Core Ultra 7 265K', 'Intel', 'LGA1851', 20, 20, 3.9, 5.5, 125, ARRAY['DDR5'], 256, 2, NULL, NULL, 2024, 'Arrow Lake', 6400, 'Intel Graphics', TRUE),
('Core Ultra 9 285K', 'Intel', 'LGA1851', 24, 24, 3.7, 5.7, 125, ARRAY['DDR5'], 256, 2, NULL, NULL, 2024, 'Arrow Lake', 6400, 'Intel Graphics', TRUE);

INSERT INTO public.gpu
(name, manufacturer, vram_gb, pcie_version, length_mm, slot_width, tdp_watts, power_connector, recommended_psu_watts, price, image_path, release_year, series, chip_name, height_mm, width_mm, memory_type, memory_bus_bits, memory_bandwidth_gbps, display_outputs, recommended_resolution)
VALUES
('GeForce RTX 4060', 'NVIDIA', 8, '4.0', NULL, NULL, 115, NULL, 550, NULL, NULL, 2023, 'GeForce RTX 40', 'AD107', NULL, NULL, 'GDDR6', 128, NULL, NULL, '1080p'),
('GeForce RTX 5090', 'NVIDIA', 32, '5.0', NULL, NULL, 575, NULL, 1000, NULL, NULL, 2025, 'GeForce RTX 50', 'GB202', NULL, NULL, 'GDDR7', 512, 1792, NULL, '4K'),
('Arc B580', 'Intel', 12, '4.0', NULL, NULL, 190, NULL, 600, NULL, NULL, 2024, 'Intel Arc B-Series', 'BMG-G21', NULL, NULL, 'GDDR6', 192, 456, NULL, '1440p'),
('Radeon RX 9070 XT (GPU reference specifications)', 'AMD', 16, '5.0', NULL, NULL, 304, NULL, 750, NULL, NULL, 2025, 'Radeon RX 9000', 'Navi 48', NULL, NULL, 'GDDR6', 256, NULL, NULL, '1440p/4K'),
('GeForce RTX 5070', 'NVIDIA', 12, '5.0', NULL, NULL, 250, NULL, 650, NULL, NULL, 2025, 'GeForce RTX 50', 'GB205', NULL, NULL, 'GDDR7', 192, NULL, NULL, '1440p'),
('GeForce RTX 5070 Ti', 'NVIDIA', 16, '5.0', NULL, NULL, 300, NULL, 750, NULL, NULL, 2025, 'GeForce RTX 50', 'GB203', NULL, NULL, 'GDDR7', 256, NULL, NULL, '1440p/4K'),
('GeForce RTX 5080', 'NVIDIA', 16, '5.0', NULL, NULL, 360, NULL, 850, NULL, NULL, 2025, 'GeForce RTX 50', 'GB203', NULL, NULL, 'GDDR7', 256, NULL, NULL, '4K'),
('Arc B570', 'Intel', 10, '4.0', NULL, NULL, 150, NULL, 600, NULL, NULL, 2024, 'Intel Arc B-Series', 'BMG-G21', NULL, NULL, 'GDDR6', 160, 380, NULL, '1080p/1440p'),
('GeForce RTX 4070 SUPER', 'NVIDIA', 12, '4.0', NULL, NULL, 220, NULL, 650, NULL, NULL, 2024, 'GeForce RTX 40', 'AD104', NULL, NULL, 'GDDR6X', 192, NULL, NULL, '1440p'),
('GeForce RTX 5060 Ti 16GB', 'NVIDIA', 16, '5.0', NULL, NULL, 180, NULL, 600, NULL, NULL, 2025, 'GeForce RTX 50', 'GB206', NULL, NULL, 'GDDR7', 128, NULL, NULL, '1080p/1440p'),
('Radeon RX 9070', 'AMD', 16, '5.0', NULL, NULL, 220, NULL, 650, NULL, NULL, 2025, 'Radeon RX 9000', 'Navi 48', NULL, NULL, 'GDDR6', 256, NULL, NULL, '1440p'),
('Radeon RX 9060 XT 16GB (GPU reference specifications)', 'AMD', 16, '5.0', NULL, NULL, 160, NULL, 650, NULL, NULL, 2025, 'Radeon RX 9000', 'Navi 44', NULL, NULL, 'GDDR6', 128, NULL, NULL, '1080p/1440p');

INSERT INTO public.motherboard
(name, manufacturer, socket, chipset, form_factor, ram_type, ram_slots, max_ram_gb, max_memory_speed_mhz, sata_ports, wifi, bluetooth, price, image_path, supported_cpu_architectures, bios_flashback, supported_storage_form_factors, pcie_slots, m2_slots_details, usb_ports, front_panel_headers, rgb_headers, supports_cpu_overclocking, fan_headers, pump_headers)
VALUES
('ROG STRIX B650E-F GAMING WIFI', 'ASUS', 'AM5', 'B650E', 'ATX', 'DDR5', 4, 192, 6400, 4, TRUE, TRUE, NULL, NULL, ARRAY['Zen 4', 'Zen 5'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], NULL, NULL, NULL, NULL, NULL, TRUE, NULL, NULL),
('MAG B650 TOMAHAWK WIFI', 'MSI', 'AM5', 'B650', 'ATX', 'DDR5', 4, 192, 6400, 6, TRUE, TRUE, NULL, NULL, ARRAY['Zen 4', 'Zen 5'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], NULL, NULL, NULL, NULL, NULL, TRUE, NULL, NULL),
('Z790 AORUS ELITE AX', 'GIGABYTE', 'LGA1700', 'Z790', 'ATX', 'DDR5', 4, 192, 7600, 6, TRUE, TRUE, NULL, NULL, ARRAY['Alder Lake', 'Raptor Lake', 'Raptor Lake Refresh'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], NULL, NULL, NULL, NULL, NULL, TRUE, NULL, NULL),
('TUF GAMING B850-PLUS WIFI', 'ASUS', 'AM5', 'B850', 'ATX', 'DDR5', 4, 256, 8000, 4, TRUE, TRUE, NULL, NULL, ARRAY['Zen 4', 'Zen 5'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], NULL, NULL, NULL, NULL, NULL, TRUE, NULL, NULL),
('MAG B850 TOMAHAWK WIFI', 'MSI', 'AM5', 'B850', 'ATX', 'DDR5', 4, 256, 8200, 4, TRUE, TRUE, NULL, NULL, ARRAY['Zen 4', 'Zen 5'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], NULL, NULL, NULL, NULL, NULL, TRUE, NULL, NULL),
('B850 AORUS ELITE WIFI7', 'GIGABYTE', 'AM5', 'B850', 'ATX', 'DDR5', 4, 256, NULL, NULL, TRUE, TRUE, NULL, NULL, ARRAY['Zen 4', 'Zen 5'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], NULL, NULL, NULL, NULL, NULL, TRUE, NULL, NULL),
('MAG X870 TOMAHAWK WIFI', 'MSI', 'AM5', 'X870', 'ATX', 'DDR5', 4, 256, NULL, NULL, TRUE, TRUE, NULL, NULL, ARRAY['Zen 4', 'Zen 5'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], NULL, NULL, NULL, NULL, NULL, TRUE, NULL, NULL),
('TUF GAMING Z790-PLUS WIFI', 'ASUS', 'LGA1700', 'Z790', 'ATX', 'DDR5', 4, 192, NULL, NULL, TRUE, TRUE, NULL, NULL, ARRAY['Alder Lake', 'Raptor Lake', 'Raptor Lake Refresh'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], NULL, NULL, NULL, NULL, NULL, TRUE, NULL, NULL),
('B760 GAMING PLUS WIFI', 'MSI', 'LGA1700', 'B760', 'ATX', 'DDR5', 4, 192, NULL, NULL, TRUE, TRUE, NULL, NULL, ARRAY['Alder Lake', 'Raptor Lake', 'Raptor Lake Refresh'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], NULL, NULL, NULL, NULL, NULL, FALSE, NULL, NULL),
('B650 AORUS ELITE AX', 'GIGABYTE', 'AM5', 'B650', 'ATX', 'DDR5', 4, 192, NULL, NULL, TRUE, TRUE, NULL, NULL, ARRAY['Zen 4', 'Zen 5'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], NULL, NULL, NULL, NULL, NULL, TRUE, NULL, NULL);

INSERT INTO public.ram
(name, manufacturer, type, modules, capacity_gb, speed_mhz, timings, price, image_path, memory_profiles)
VALUES
('FURY Beast DDR5 32GB Kit (2x16GB) 6000MT/s', 'Kingston', 'DDR5', 2, 32, 6000, 'CL36', NULL, NULL, '[{"profile":"EXPO","speed_mhz":6000,"timings":"CL36","voltage_v":1.35}]'::jsonb),
('Vengeance DDR5 32GB Kit (2x16GB) 6000MT/s', 'Corsair', 'DDR5', 2, 32, 6000, NULL, NULL, NULL, NULL),
('Ripjaws S5 DDR5 32GB Kit (2x16GB) 6000MT/s', 'G.Skill', 'DDR5', 2, 32, 6000, NULL, NULL, NULL, NULL),
('FURY Beast DDR5 64GB Kit (2x32GB) 6000MT/s', 'Kingston', 'DDR5', 2, 64, 6000, NULL, NULL, NULL, NULL),
('Vengeance DDR5 64GB Kit (2x32GB) 6000MT/s', 'Corsair', 'DDR5', 2, 64, 6000, NULL, NULL, NULL, NULL),
('Flare X5 DDR5 32GB Kit (2x16GB) 6000MT/s', 'G.Skill', 'DDR5', 2, 32, 6000, NULL, NULL, NULL, NULL),
('Dominator Titanium DDR5 48GB Kit (2x24GB) 7200MT/s', 'Corsair', 'DDR5', 2, 48, 7200, NULL, NULL, NULL, NULL),
('FURY Renegade DDR5 32GB Kit (2x16GB) 6400MT/s', 'Kingston', 'DDR5', 2, 32, 6400, NULL, NULL, NULL, NULL);

INSERT INTO public.storage
(name, manufacturer, type, size, interface, capacity_gb, read_speed_mbps, write_speed_mbps, price, image_path, category, form_factor, protocol, pcie_generation, m2_key, pcie_lanes, rpm, dram, endurance_tbw)
VALUES
('990 PRO 1TB', 'Samsung', 'SSD', '1TB', 'PCIe 4.0 x4', 1000, 7450, 6900, NULL, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '4.0', 'M', 4, NULL, NULL, 600),
('WD_BLACK SN850X 1TB', 'Western Digital', 'SSD', '1TB', 'PCIe 4.0 x4', 1000, 7300, 6300, NULL, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '4.0', 'M', 4, NULL, NULL, NULL),
('990 PRO 2TB', 'Samsung', 'SSD', '2TB', 'PCIe 4.0 x4', 2000, 7450, 6900, NULL, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '4.0', 'M', 4, NULL, NULL, 1200),
('WD_BLACK SN850X 2TB', 'Western Digital', 'SSD', '2TB', 'PCIe 4.0 x4', 2000, 7300, 6600, NULL, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '4.0', 'M', 4, NULL, NULL, NULL),
('WD_BLACK SN770 1TB', 'Western Digital', 'SSD', '1TB', 'PCIe 4.0 x4', 1000, 5150, 4900, NULL, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '4.0', 'M', 4, NULL, NULL, NULL),
('Crucial T500 1TB', 'Crucial', 'SSD', '1TB', 'PCIe 4.0 x4', 1000, 7300, 6800, NULL, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '4.0', 'M', 4, NULL, NULL, NULL),
('Solidigm P44 Pro 1TB', 'Solidigm', 'SSD', '1TB', 'PCIe 4.0 x4', 1000, 7000, 6500, NULL, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '4.0', 'M', 4, NULL, NULL, NULL),
('Samsung 9100 PRO 1TB', 'Samsung', 'SSD', '1TB', 'PCIe 5.0 x4', 1000, 14700, 13300, NULL, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '5.0', 'M', 4, NULL, NULL, NULL),
('Kingston KC3000 1TB', 'Kingston', 'SSD', '1TB', 'PCIe 4.0 x4', 1000, 7000, 6000, NULL, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '4.0', 'M', 4, NULL, NULL, NULL),
('Seagate FireCuda 530 1TB', 'Seagate', 'SSD', '1TB', 'PCIe 4.0 x4', 1000, 7300, 6000, NULL, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '4.0', 'M', 4, NULL, NULL, NULL),
('Samsung 870 EVO 1TB', 'Samsung', 'SSD', '1TB', 'SATA 6Gb/s', 1000, 560, 530, NULL, NULL, 'SATA_SSD', '2.5-inch', 'SATA', NULL, NULL, NULL, NULL, NULL, 600),
('WD Red SN700 1TB', 'Western Digital', 'SSD', '1TB', 'PCIe 3.0 x4', 1000, 3430, 3000, NULL, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '3.0', 'M', 4, NULL, NULL, NULL);

INSERT INTO public.psu
(name, manufacturer, wattage, efficiency_rating, modular, form_factor, cpu_power_connectors, gpu_power_connectors, price, image_path, length_mm, atx_version, sata_power_connectors)
VALUES
('FOCUS GX-850 ATX 3.1', 'Seasonic', 850, '80 PLUS Gold', 'fully_modular', 'ATX', '[{"type":"EPS_8PIN","quantity":2}]'::jsonb, '[{"type":"12V_2x6","quantity":1}]'::jsonb, NULL, NULL, 140, 'ATX 3.1', '[{"type":"SATA_POWER","quantity":8}]'::jsonb),
('Pure Power 12 M 750W', 'be quiet!', 750, '80 PLUS Gold', 'fully_modular', 'ATX', '[{"type":"EPS_8PIN","quantity":2}]'::jsonb, '[{"type":"12VHPWR","quantity":1}]'::jsonb, NULL, NULL, NULL, 'ATX 3.0', NULL),
('RM850x (2021)', 'Corsair', 850, '80 PLUS Gold', 'fully_modular', 'ATX', '[{"type":"EPS_8PIN","quantity":2}]'::jsonb, '[{"type":"PCIe_8PIN","quantity":4}]'::jsonb, NULL, NULL, 160, 'ATX 2.4', '[{"type":"SATA_POWER","quantity":12}]'::jsonb),
('FOCUS GX-750 ATX 3.1', 'Seasonic', 750, '80 PLUS Gold', 'fully_modular', 'ATX', NULL, NULL, NULL, NULL, 140, 'ATX 3.1', NULL),
('RM750e (2023)', 'Corsair', 750, '80 PLUS Gold', 'fully_modular', 'ATX', NULL, NULL, NULL, NULL, 140, 'ATX 3.0', NULL),
('MAG A850GL PCIE5', 'MSI', 850, '80 PLUS Gold', 'fully_modular', 'ATX', NULL, NULL, NULL, NULL, 140, 'ATX 3.0', NULL),
('Pure Power 12 M 850W', 'be quiet!', 850, '80 PLUS Gold', 'fully_modular', 'ATX', NULL, NULL, NULL, NULL, NULL, 'ATX 3.0', NULL),
('RM1000x (2024)', 'Corsair', 1000, '80 PLUS Gold', 'fully_modular', 'ATX', NULL, NULL, NULL, NULL, NULL, 'ATX 3.1', NULL);

INSERT INTO public.air_cooler
(name, manufacturer, supported_sockets, height_mm, max_tdp_watts, fan_size_mm, fan_connector, lighting_type, price, image_path)
VALUES
('NH-D15 G2', 'Noctua', ARRAY['AM5', 'AM4', 'LGA1851', 'LGA1700', 'LGA1200'], 168, NULL, 140, 'PWM 4-pin', 'NONE', NULL, NULL),
('AK620', 'DeepCool', ARRAY['AM5', 'AM4', 'LGA1700', 'LGA1200'], 160, 260, 120, 'PWM 4-pin', 'NONE', NULL, NULL),
('Freezer 36', 'ARCTIC', ARRAY['AM5', 'AM4', 'LGA1851', 'LGA1700'], 159, NULL, 120, 'PWM 4-pin', 'NONE', NULL, NULL),
('Peerless Assassin 120 SE', 'Thermalright', ARRAY['AM5', 'AM4', 'LGA1700', 'LGA1200'], 155, NULL, 120, 'PWM 4-pin', 'NONE', NULL, NULL),
('AK400', 'DeepCool', ARRAY['AM5', 'AM4', 'LGA1700', 'LGA1200'], 155, NULL, 120, 'PWM 4-pin', 'NONE', NULL, NULL),
('Phantom Spirit 120 SE', 'Thermalright', ARRAY['AM5', 'AM4', 'LGA1700', 'LGA1200'], 154, NULL, 120, 'PWM 4-pin', 'NONE', NULL, NULL);

INSERT INTO public.aio_cooler
(name, manufacturer, supported_sockets, radiator_size_mm, fan_count, fan_size_mm, fan_connector, pump_connector, lighting_type, max_tdp_watts, price, image_path)
VALUES
('Liquid Freezer III 240', 'ARCTIC', ARRAY['AM5', 'AM4', 'LGA1851', 'LGA1700'], 240, 2, 120, 'PWM 4-pin', 'PWM 4-pin', 'NONE', NULL, NULL, NULL),
('Kraken 240', 'NZXT', ARRAY['AM5', 'AM4', 'LGA1700', 'LGA1200'], 240, 2, 120, 'PWM 4-pin', 'USB 2.0 internal header', 'RGB', NULL, NULL, NULL),
('iCUE LINK H150i RGB', 'Corsair', ARRAY['AM5', 'AM4', 'LGA1851', 'LGA1700'], 360, 3, 120, 'iCUE LINK', 'iCUE LINK', 'RGB', NULL, NULL, NULL),
('Liquid Freezer III 360', 'ARCTIC', ARRAY['AM5', 'AM4', 'LGA1851', 'LGA1700'], 360, 3, 120, 'PWM 4-pin', 'PWM 4-pin', 'NONE', NULL, NULL, NULL),
('Galahad II Trinity 360', 'Lian Li', ARRAY['AM5', 'AM4', 'LGA1700', 'LGA1200'], 360, 3, 120, 'PWM 4-pin', '3-pin', 'ARGB_5V', NULL, NULL, NULL),
('LS720 SE', 'DeepCool', ARRAY['AM5', 'AM4', 'LGA1700', 'LGA1200'], 360, 3, 120, 'PWM 4-pin', '3-pin', 'ARGB_5V', NULL, NULL, NULL);

INSERT INTO public.pc_case
(name, manufacturer, supported_form_factors, max_gpu_length_mm, max_cooler_height_mm, max_psu_length_mm, psu_form_factor, supported_fans, price, image_path, radiator_support, drive_bays, included_fans_count, front_ports, side_panel_type)
VALUES
('LANCOOL 216', 'Lian Li', ARRAY['E-ATX', 'ATX', 'Micro-ATX', 'Mini-ITX'], 392, 180, 220, 'ATX', '[{"position":"front","fan_size_mm":160,"quantity":2},{"position":"rear","fan_size_mm":140,"quantity":1}]'::jsonb, NULL, NULL, '[{"position":"front","radiator_size_mm":360,"quantity":1},{"position":"top","radiator_size_mm":360,"quantity":1}]'::jsonb, '[{"type":"2.5","quantity":4},{"type":"3.5","quantity":2}]'::jsonb, 3, '[{"type":"USB-A","version":"3.2 Gen 1","quantity":2},{"type":"USB-C","version":"3.2 Gen 2","quantity":1},{"type":"AUDIO_JACK_3_5MM","quantity":1}]'::jsonb, 'Tempered glass'),
('North', 'Fractal Design', ARRAY['ATX', 'Micro-ATX', 'Mini-ITX'], 355, 170, NULL, 'ATX', '[{"position":"front","fan_size_mm":140,"quantity":2},{"position":"rear","fan_size_mm":120,"quantity":1}]'::jsonb, NULL, NULL, '[{"position":"front","radiator_size_mm":360,"quantity":1},{"position":"top","radiator_size_mm":240,"quantity":1}]'::jsonb, '[{"type":"2.5","quantity":2},{"type":"3.5","quantity":2}]'::jsonb, 2, NULL, 'Tempered glass'),
('H7 Flow (2024)', 'NZXT', ARRAY['ATX', 'Micro-ATX', 'Mini-ITX'], NULL, NULL, NULL, 'ATX', NULL, NULL, NULL, NULL, NULL, NULL, NULL, 'Tempered glass'),
('4000D AIRFLOW', 'Corsair', ARRAY['ATX', 'Micro-ATX', 'Mini-ITX'], 360, 170, 220, 'ATX', NULL, NULL, NULL, NULL, NULL, 2, NULL, 'Tempered glass'),
('H5 Flow (2022)', 'NZXT', ARRAY['ATX', 'Micro-ATX', 'Mini-ITX'], 365, 165, NULL, 'ATX', NULL, NULL, NULL, NULL, NULL, 1, NULL, 'Tempered glass'),
('Pop Air', 'Fractal Design', ARRAY['ATX', 'Micro-ATX', 'Mini-ITX'], 405, 170, NULL, 'ATX', NULL, NULL, NULL, NULL, NULL, 3, NULL, 'Tempered glass'),
('North XL', 'Fractal Design', ARRAY['E-ATX', 'ATX', 'Micro-ATX', 'Mini-ITX'], 413, 185, NULL, 'ATX', NULL, NULL, NULL, NULL, NULL, NULL, NULL, 'Tempered glass'),
('3500X', 'Corsair', ARRAY['E-ATX', 'ATX', 'Micro-ATX', 'Mini-ITX'], NULL, NULL, NULL, 'ATX', NULL, NULL, NULL, NULL, NULL, NULL, NULL, 'Tempered glass');

COMMIT;
