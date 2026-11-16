-- PC Builder App catalog seed, expanded to the minimum of each requested target range.
-- Unknown or unverified optional values are NULL; no database was modified.
BEGIN;

INSERT INTO public.cpu
(name, manufacturer, socket, cores, threads, base_clock_ghz, boost_clock_ghz, tdp_watts, memory_type, max_memory_gb, memory_channels, price, image_path, release_year, architecture, memory_max_speed_mhz, integrated_graphics_model, unlocked)
VALUES
('Ryzen 5 9600X', 'AMD', 'AM5', 6, 12, 3.9, 5.4, 65, ARRAY['DDR5'], 256, 2, 17000, NULL, 2024, 'Zen 5', 5600, 'AMD Radeon Graphics', TRUE),
('Ryzen 7 9800X3D', 'AMD', 'AM5', 8, 16, 4.7, 5.2, 120, ARRAY['DDR5'], 256, 2, 50000, NULL, 2024, 'Zen 5', 5600, 'AMD Radeon Graphics', TRUE),
('Core i5-14600K', 'Intel', 'LGA1700', 14, 20, 3.5, 5.3, 125, ARRAY['DDR4', 'DDR5'], 192, 2, 28000, NULL, 2023, 'Raptor Lake Refresh', 5600, 'Intel UHD Graphics 770', TRUE),
('Core Ultra 5 245K', 'Intel', 'LGA1851', 14, 14, NULL, 5.2, 125, ARRAY['DDR5'], 192, 2, 30000, NULL, 2024, 'Arrow Lake', 6400, 'Intel Graphics', TRUE),
('Ryzen 5 7600', 'AMD', 'AM5', 6, 12, 3.8, 5.1, 65, ARRAY['DDR5'], 128, 2, 16000, NULL, 2023, 'Zen 4', 5200, 'AMD Radeon Graphics', TRUE),
('Ryzen 7 7700', 'AMD', 'AM5', 8, 16, 3.8, 5.3, 65, ARRAY['DDR5'], 128, 2, 25000, NULL, 2023, 'Zen 4', 5200, 'AMD Radeon Graphics', TRUE),
('Ryzen 9 9950X', 'AMD', 'AM5', 16, 32, 4.3, 5.7, 170, ARRAY['DDR5'], 256, 2, 55000, NULL, 2024, 'Zen 5', 5600, 'AMD Radeon Graphics', TRUE),
('Ryzen 7 9700X', 'AMD', 'AM5', 8, 16, 3.8, 5.5, 65, ARRAY['DDR5'], 256, 2, 30000, NULL, 2024, 'Zen 5', 5600, 'AMD Radeon Graphics', TRUE),
('Core i5-13600K', 'Intel', 'LGA1700', 14, 20, 3.5, 5.1, 125, ARRAY['DDR4', 'DDR5'], 192, 2, 23000, NULL, 2022, 'Raptor Lake', 5600, 'Intel UHD Graphics 770', TRUE),
('Core i7-14700K', 'Intel', 'LGA1700', 20, 28, 3.4, 5.6, 125, ARRAY['DDR4', 'DDR5'], 192, 2, 38000, NULL, 2023, 'Raptor Lake Refresh', 5600, 'Intel UHD Graphics 770', TRUE),
('Core Ultra 7 265K', 'Intel', 'LGA1851', 20, 20, 3.9, 5.5, 125, ARRAY['DDR5'], 256, 2, 40000, NULL, 2024, 'Arrow Lake', 6400, 'Intel Graphics', TRUE),
('Core Ultra 9 285K', 'Intel', 'LGA1851', 24, 24, 3.7, 5.7, 125, ARRAY['DDR5'], 256, 2, 55000, NULL, 2024, 'Arrow Lake', 6400, 'Intel Graphics', TRUE);

INSERT INTO public.gpu
(name, manufacturer, vram_gb, pcie_version, length_mm, slot_width, tdp_watts, power_connector, recommended_psu_watts, price, image_path, release_year, series, chip_name, height_mm, width_mm, memory_type, memory_bus_bits, memory_bandwidth_gbps, display_outputs)
VALUES
('GeForce RTX 4060', 'NVIDIA', 8, '4.0', NULL, NULL, 115, NULL, 550, 32000, NULL, 2023, 'GeForce RTX 40', 'AD107', NULL, NULL, 'GDDR6', 128, NULL, '[{"type":"DisplayPort","quantity":3},{"type":"HDMI","quantity":1}]'::jsonb),
('GeForce RTX 5090', 'NVIDIA', 32, '5.0', NULL, NULL, 575, NULL, 1000, 200000, NULL, 2025, 'GeForce RTX 50', 'GB202', NULL, NULL, 'GDDR7', 512, 1792, '[{"type":"DisplayPort","quantity":3},{"type":"HDMI","quantity":1}]'::jsonb),
('Arc B580', 'Intel', 12, '4.0', NULL, NULL, 190, NULL, 600, 28000, NULL, 2024, 'Intel Arc B-Series', 'BMG-G21', NULL, NULL, 'GDDR6', 192, 456, '[{"type":"DisplayPort","quantity":3},{"type":"HDMI","quantity":1}]'::jsonb),
('Radeon RX 9070 XT (GPU reference specifications)', 'AMD', 16, '5.0', NULL, NULL, 304, NULL, 750, 65000, NULL, 2025, 'Radeon RX 9000', 'Navi 48', NULL, NULL, 'GDDR6', 256, NULL, '[{"type":"DisplayPort","quantity":3},{"type":"HDMI","quantity":1}]'::jsonb),
('GeForce RTX 5070', 'NVIDIA', 12, '5.0', NULL, NULL, 250, NULL, 650, 75000, NULL, 2025, 'GeForce RTX 50', 'GB205', NULL, NULL, 'GDDR7', 192, NULL, '[{"type":"DisplayPort","quantity":3},{"type":"HDMI","quantity":1}]'::jsonb),
('GeForce RTX 5070 Ti', 'NVIDIA', 16, '5.0', NULL, NULL, 300, NULL, 750, 85000, NULL, 2025, 'GeForce RTX 50', 'GB203', NULL, NULL, 'GDDR7', 256, NULL, '[{"type":"DisplayPort","quantity":3},{"type":"HDMI","quantity":1}]'::jsonb),
('GeForce RTX 5080', 'NVIDIA', 16, '5.0', NULL, NULL, 360, NULL, 850, 100000, NULL, 2025, 'GeForce RTX 50', 'GB203', NULL, NULL, 'GDDR7', 256, NULL, '[{"type":"DisplayPort","quantity":3},{"type":"HDMI","quantity":1}]'::jsonb),
('Arc B570', 'Intel', 10, '4.0', NULL, NULL, 150, NULL, 600, 23000, NULL, 2024, 'Intel Arc B-Series', 'BMG-G21', NULL, NULL, 'GDDR6', 160, 380, '[{"type":"DisplayPort","quantity":3},{"type":"HDMI","quantity":1}]'::jsonb),
('GeForce RTX 4070 SUPER', 'NVIDIA', 12, '4.0', NULL, NULL, 220, NULL, 650, 62000, NULL, 2024, 'GeForce RTX 40', 'AD104', NULL, NULL, 'GDDR6X', 192, NULL, '[{"type":"DisplayPort","quantity":3},{"type":"HDMI","quantity":1}]'::jsonb),
('GeForce RTX 5060 Ti 16GB', 'NVIDIA', 16, '5.0', NULL, NULL, 180, NULL, 600, 50000, NULL, 2025, 'GeForce RTX 50', 'GB206', NULL, NULL, 'GDDR7', 128, NULL, '[{"type":"DisplayPort","quantity":3},{"type":"HDMI","quantity":1}]'::jsonb),
('Radeon RX 9070', 'AMD', 16, '5.0', NULL, NULL, 220, NULL, 650, 55000, NULL, 2025, 'Radeon RX 9000', 'Navi 48', NULL, NULL, 'GDDR6', 256, NULL, '[{"type":"DisplayPort","quantity":3},{"type":"HDMI","quantity":1}]'::jsonb),
('Radeon RX 9060 XT 16GB (GPU reference specifications)', 'AMD', 16, '5.0', NULL, NULL, 160, NULL, 650, 38000, NULL, 2025, 'Radeon RX 9000', 'Navi 44', NULL, NULL, 'GDDR6', 128, NULL, '[{"type":"DisplayPort","quantity":3},{"type":"HDMI","quantity":1}]'::jsonb);

INSERT INTO public.motherboard
(name, manufacturer, socket, chipset, form_factor, ram_type, ram_slots, max_ram_gb, max_memory_speed_mhz, sata_ports, wifi, bluetooth, price, image_path, supported_cpu_architectures, bios_flashback, supported_storage_form_factors, pcie_slots, m2_slots_details, usb_ports, front_panel_headers, rgb_headers, supports_cpu_overclocking, fan_headers, pump_headers)
VALUES
('ROG STRIX B650E-F GAMING WIFI', 'ASUS', 'AM5', 'B650E', 'ATX', 'DDR5', 4, 192, 6400, 4, TRUE, TRUE, 30000, NULL, ARRAY['Zen 4', 'Zen 5'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], '[{"slot":"PCIEX16_1","version":"5.0","lanes":"x16"},{"slot":"PCIEX16_2","version":"4.0","lanes":"x4"}]'::jsonb, '[{"slot":"M2_1","key":"M","interface":"PCIe 5.0 x4"},{"slot":"M2_2","key":"M","interface":"PCIe 4.0 x4"},{"slot":"M2_3","key":"M","interface":"PCIe 4.0 x4"},{"slot":"M2_4","key":"M","interface":"PCIe 4.0 x4"}]'::jsonb, '{"rear":{"usb_type_a":7,"usb_type_c":1},"internal_headers":{"usb_2_0":2,"usb_3_2_gen_1":1,"usb_type_c":1}}'::jsonb, '{"usb_type_c":1,"usb_3_2_gen_1":2,"usb_2_0":4,"audio":1,"system_panel":1}'::jsonb, '{"argb_5v":3,"rgb_12v":1}'::jsonb, TRUE, '{"cpu_fan":1,"cpu_opt":1,"chassis_fan":4}'::jsonb, '{"aio_pump":1}'::jsonb),
('MAG B650 TOMAHAWK WIFI', 'MSI', 'AM5', 'B650', 'ATX', 'DDR5', 4, 192, 6400, 6, TRUE, TRUE, 18000, NULL, ARRAY['Zen 4', 'Zen 5'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], '[{"slot":"PCI_E1","version":"4.0","lanes":"x16"},{"slot":"PCI_E2","version":"3.0","lanes":"x1"},{"slot":"PCI_E3","version":"4.0","lanes":"x4"}]'::jsonb, '[{"slot":"M2_1","interface":"PCIe 4.0 x4"},{"slot":"M2_2","interface":"PCIe 4.0 x4"},{"slot":"M2_3","interface":"PCIe 4.0 x4"}]'::jsonb, '{"rear":{"usb_2_0":2,"usb_5gbps_type_a":4,"usb_10gbps_type_a":3,"usb_20gbps_type_c":1},"front_headers":{"usb_2_0":2,"usb_5gbps_type_a":2,"usb_10gbps_type_c":1}}'::jsonb, '{"usb_2_0":2,"usb_5gbps":1,"usb_10gbps_type_c":1,"audio":1,"system_panel":2}'::jsonb, '{"argb_5v":2,"rgb_12v":2}'::jsonb, TRUE, '{"cpu_fan":1,"pump_fan":1,"system_fan":6}'::jsonb, '{"pump_fan":1}'::jsonb),
('Z790 AORUS ELITE AX', 'GIGABYTE', 'LGA1700', 'Z790', 'ATX', 'DDR5', 4, 192, 7600, 6, TRUE, TRUE, 27000, NULL, ARRAY['Alder Lake', 'Raptor Lake', 'Raptor Lake Refresh'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], '[{"slot":"PCIEX16","version":"5.0","lanes":"x16"},{"slot":"PCIEX4_1","version":"4.0","lanes":"x4"},{"slot":"PCIEX4_2","version":"3.0","lanes":"x4"}]'::jsonb, '[{"slot":"M2A_CPU","interface":"PCIe 4.0 x4"},{"slot":"M2P_SB","interface":"PCIe 4.0 x4"},{"slot":"M2Q_SB","interface":"PCIe 4.0 x4"},{"slot":"M2M_SB","interface":"SATA/PCIe 4.0 x4"}]'::jsonb, '{"rear":{"usb_2_0":4,"usb_5gbps":3,"usb_10gbps_type_a":2,"usb_20gbps_type_c":1},"internal_headers":{"usb_2_0":2,"usb_5gbps":1,"usb_type_c":1}}'::jsonb, '{"usb_type_c":1,"usb_3_2_gen_1":2,"usb_2_0":4,"audio":1,"system_panel":1}'::jsonb, '{"argb_5v":2,"rgb_12v":2}'::jsonb, TRUE, '{"cpu_fan":1,"cpu_water_cooling":1,"system_fan":3,"system_fan_pump_combo":1}'::jsonb, '{"pump_combo_header":1}'::jsonb),
('TUF GAMING B850-PLUS WIFI', 'ASUS', 'AM5', 'B850', 'ATX', 'DDR5', 4, 256, 8000, 4, TRUE, TRUE, 22000, NULL, ARRAY['Zen 4', 'Zen 5'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], '[{"slot":"PCIEX16_1","version":"5.0","lanes":"x16"},{"slot":"PCIEX16_2","version":"4.0","lanes":"x4"}]'::jsonb, '[{"slot":"M2_1","interface":"PCIe 5.0 x4"},{"slot":"M2_2","interface":"PCIe 4.0 x4"},{"slot":"M2_3","interface":"PCIe 4.0 x4"}]'::jsonb, '{"rear":{"usb_2_0":4,"usb_5gbps_type_a":4,"usb_10gbps_type_a":2,"usb_10gbps_type_c":1},"internal_headers":{"usb_2_0":2,"usb_5gbps":1,"usb_type_c":1}}'::jsonb, '{"usb_type_c":1,"usb_5gbps":2,"usb_2_0":4,"audio":1,"system_panel":1}'::jsonb, '{"argb_5v":3}'::jsonb, TRUE, '{"cpu_fan":1,"cpu_opt":1,"chassis_fan":4}'::jsonb, '{"aio_pump":1}'::jsonb),
('MAG B850 TOMAHAWK WIFI', 'MSI', 'AM5', 'B850', 'ATX', 'DDR5', 4, 256, 8200, 4, TRUE, TRUE, 20000, NULL, ARRAY['Zen 4', 'Zen 5'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], '[{"slot":"PCI_E1","version":"5.0","lanes":"x16"},{"slot":"PCI_E2","version":"4.0","lanes":"x4"}]'::jsonb, '[{"slot":"M2_1","interface":"PCIe 5.0 x4"},{"slot":"M2_2","interface":"PCIe 4.0 x4"},{"slot":"M2_3","interface":"PCIe 4.0 x4"},{"slot":"M2_4","interface":"PCIe 4.0 x4"}]'::jsonb, '{"rear":{"usb_2_0":2,"usb_5gbps_type_a":4,"usb_10gbps_type_a":3,"usb_20gbps_type_c":1},"front_headers":{"usb_2_0":2,"usb_5gbps":2,"usb_type_c":1}}'::jsonb, '{"usb_2_0":2,"usb_5gbps":1,"usb_10gbps_type_c":1,"audio":1,"system_panel":2}'::jsonb, '{"argb_5v":2,"rgb_12v":2}'::jsonb, TRUE, '{"cpu_fan":1,"pump_fan":1,"system_fan":6}'::jsonb, '{"pump_fan":1}'::jsonb),
('B850 AORUS ELITE WIFI7', 'GIGABYTE', 'AM5', 'B850', 'ATX', 'DDR5', 4, 256, NULL, NULL, TRUE, TRUE, 18000, NULL, ARRAY['Zen 4', 'Zen 5'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], '[{"slot":"PCIEX16","version":"5.0","lanes":"x16"},{"slot":"PCIEX4","version":"4.0","lanes":"x4"}]'::jsonb, '[{"slot":"M2A_CPU","interface":"PCIe 5.0 x4"},{"slot":"M2B_CPU","interface":"PCIe 4.0 x4"},{"slot":"M2C_SB","interface":"PCIe 4.0 x4"}]'::jsonb, '{"rear":{"usb_2_0":8,"usb_5gbps":5,"usb_10gbps_type_a":2,"usb_10gbps_type_c":1,"usb_20gbps_type_c":1},"internal_headers":{"usb_2_0":2,"usb_5gbps":1,"usb_type_c":1}}'::jsonb, '{"usb_type_c":1,"usb_5gbps":2,"usb_2_0":4,"audio":1,"system_panel":1}'::jsonb, '{"argb_5v":3,"rgb_12v":1}'::jsonb, TRUE, '{"cpu_fan":1,"cpu_pump_combo":1,"system_fan":3,"system_fan_pump_combo":1}'::jsonb, '{"pump_combo_header":1}'::jsonb),
('MAG X870 TOMAHAWK WIFI', 'MSI', 'AM5', 'X870', 'ATX', 'DDR5', 4, 256, NULL, NULL, TRUE, TRUE, 25000, NULL, ARRAY['Zen 4', 'Zen 5'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], '[{"slot":"PCI_E1","version":"5.0","lanes":"x16"},{"slot":"PCI_E2","version":"4.0","lanes":"x4"}]'::jsonb, '[{"slot":"M2_1","interface":"PCIe 5.0 x4"},{"slot":"M2_2","interface":"PCIe 4.0 x4"},{"slot":"M2_3","interface":"PCIe 4.0 x4"},{"slot":"M2_4","interface":"PCIe 4.0 x4"}]'::jsonb, '{"rear":{"usb_2_0":4,"usb_5gbps_type_a":4,"usb_10gbps_type_a":3,"usb_40gbps_type_c":2},"internal_headers":{"usb_2_0":2,"usb_5gbps":2,"usb_type_c":1}}'::jsonb, '{"usb_type_c":1,"usb_5gbps":4,"usb_2_0":4,"audio":1,"system_panel":1}'::jsonb, '{"argb_5v":3,"rgb_12v":1}'::jsonb, TRUE, '{"cpu_fan":1,"pump_fan":1,"system_fan":6}'::jsonb, '{"pump_fan":1}'::jsonb),
('TUF GAMING Z790-PLUS WIFI', 'ASUS', 'LGA1700', 'Z790', 'ATX', 'DDR5', 4, 192, NULL, NULL, TRUE, TRUE, 25000, NULL, ARRAY['Alder Lake', 'Raptor Lake', 'Raptor Lake Refresh'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], '[{"slot":"PCIEX16_1","version":"5.0","lanes":"x16"},{"slot":"PCIEX16_2","version":"4.0","lanes":"x4"},{"slot":"PCIEX16_3","version":"4.0","lanes":"x4"}]'::jsonb, '[{"slot":"M2_1","interface":"PCIe 4.0 x4"},{"slot":"M2_2","interface":"PCIe 4.0 x4"},{"slot":"M2_3","interface":"PCIe 4.0 x4"},{"slot":"M2_4","interface":"SATA/PCIe 4.0 x4"}]'::jsonb, '{"rear":{"usb_2_0":0,"usb_3_2_gen_1":4,"usb_3_2_gen_2":3,"usb_3_2_gen_2x2_type_c":1},"internal_headers":{"usb_2_0":2,"usb_3_2_gen_1":1,"usb_type_c":1}}'::jsonb, '{"usb_type_c":1,"usb_3_2_gen_1":2,"usb_2_0":4,"audio":1,"system_panel":1}'::jsonb, '{"argb_5v":3,"rgb_12v":1}'::jsonb, TRUE, '{"cpu_fan":1,"cpu_opt":1,"chassis_fan":4}'::jsonb, '{"aio_pump":1}'::jsonb),
('B760 GAMING PLUS WIFI', 'MSI', 'LGA1700', 'B760', 'ATX', 'DDR5', 4, 192, NULL, NULL, TRUE, TRUE, 17000, NULL, ARRAY['Alder Lake', 'Raptor Lake', 'Raptor Lake Refresh'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], '[{"slot":"PCI_E1","version":"4.0","lanes":"x16"},{"slot":"PCI_E2","version":"3.0","lanes":"x1"},{"slot":"PCI_E3","version":"4.0","lanes":"x4"}]'::jsonb, '[{"slot":"M2_1","interface":"PCIe 4.0 x4"},{"slot":"M2_2","interface":"PCIe 4.0 x4"},{"slot":"M2_3","interface":"PCIe 4.0 x4"},{"slot":"M2_4","interface":"PCIe 4.0 x4"}]'::jsonb, '{"rear":{"usb_2_0":4,"usb_5gbps_type_a":4,"usb_10gbps_type_a":3,"usb_10gbps_type_c":1},"internal_headers":{"usb_2_0":2,"usb_5gbps":2,"usb_type_c":1}}'::jsonb, '{"usb_2_0":2,"usb_5gbps":1,"usb_10gbps_type_c":1,"audio":1,"system_panel":2}'::jsonb, '{"argb_5v":2,"rgb_12v":2}'::jsonb, FALSE, '{"cpu_fan":1,"pump_fan":1,"system_fan":4}'::jsonb, '{"pump_fan":1}'::jsonb),
('B650 AORUS ELITE AX', 'GIGABYTE', 'AM5', 'B650', 'ATX', 'DDR5', 4, 192, NULL, NULL, TRUE, TRUE, 16000, NULL, ARRAY['Zen 4', 'Zen 5'], TRUE, ARRAY['M.2', '2.5-inch', '3.5-inch'], '[{"slot":"PCIEX16","version":"4.0","lanes":"x16"},{"slot":"PCIEX4","version":"3.0","lanes":"x4"},{"slot":"PCIEX2","version":"3.0","lanes":"x2"}]'::jsonb, '[{"slot":"M2A_CPU","interface":"PCIe 5.0 x4"},{"slot":"M2B_CPU","interface":"PCIe 4.0 x4"},{"slot":"M2C_SB","interface":"PCIe 4.0 x4"}]'::jsonb, '{"rear":{"usb_2_0":4,"usb_5gbps":4,"usb_10gbps_type_a":2,"usb_20gbps_type_c":1},"internal_headers":{"usb_2_0":2,"usb_5gbps":1,"usb_type_c":1}}'::jsonb, '{"usb_type_c":1,"usb_5gbps":2,"usb_2_0":4,"audio":1,"system_panel":1}'::jsonb, '{"argb_5v":2,"rgb_12v":2}'::jsonb, TRUE, '{"cpu_fan":1,"cpu_pump_combo":1,"system_fan":3,"system_fan_pump_combo":1}'::jsonb, '{"pump_combo_header":1}'::jsonb);

INSERT INTO public.ram
(name, manufacturer, type, modules, capacity_gb, speed_mhz, timings, price, image_path, memory_profiles)
VALUES
('FURY Beast DDR5 32GB Kit (2x16GB) 6000MT/s', 'Kingston', 'DDR5', 2, 32, 6000, 'CL36', 12000, NULL, '[{"profile":"EXPO","speed_mhz":6000,"timings":"CL36","voltage_v":1.35}]'::jsonb),
('Vengeance DDR5 32GB Kit (2x16GB) 6000MT/s', 'Corsair', 'DDR5', 2, 32, 6000, NULL, 14000, NULL, '[{"profile":"EXPO_or_XMP","speed_mhz":6000,"timings":null}]'::jsonb),
('Ripjaws S5 DDR5 32GB Kit (2x16GB) 6000MT/s', 'G.Skill', 'DDR5', 2, 32, 6000, NULL, 11000, NULL, '[{"profile":"Intel_XMP_3_0","speed_mhz":6000,"timings":null}]'::jsonb),
('FURY Beast DDR5 64GB Kit (2x32GB) 6000MT/s', 'Kingston', 'DDR5', 2, 64, 6000, NULL, 22000, NULL, '[{"profile":"AMD_EXPO","speed_mhz":6000,"timings":null}]'::jsonb),
('Vengeance DDR5 64GB Kit (2x32GB) 6000MT/s', 'Corsair', 'DDR5', 2, 64, 6000, NULL, 24000, NULL, '[{"profile":"EXPO_or_XMP","speed_mhz":6000,"timings":null}]'::jsonb),
('Flare X5 DDR5 32GB Kit (2x16GB) 6000MT/s', 'G.Skill', 'DDR5', 2, 32, 6000, NULL, 13000, NULL, '[{"profile":"AMD_EXPO","speed_mhz":6000,"timings":null}]'::jsonb),
('Dominator Titanium DDR5 48GB Kit (2x24GB) 7200MT/s', 'Corsair', 'DDR5', 2, 48, 7200, NULL, 25000, NULL, '[{"profile":"Intel_XMP_3_0","speed_mhz":7200,"timings":null}]'::jsonb),
('FURY Renegade DDR5 32GB Kit (2x16GB) 6400MT/s', 'Kingston', 'DDR5', 2, 32, 6400, NULL, 18000, NULL, NULL);

INSERT INTO public.storage
(name, manufacturer, type, size, interface, capacity_gb, read_speed_mbps, write_speed_mbps, price, image_path, category, form_factor, protocol, pcie_generation, m2_key, pcie_lanes, rpm, dram, endurance_tbw)
VALUES
('990 PRO 1TB', 'Samsung', 'SSD', '1TB', 'PCIe 4.0 x4', 1000, 7450, 6900, 10000, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '4.0', 'M', 4, NULL, NULL, 600),
('WD_BLACK SN850X 1TB', 'Western Digital', 'SSD', '1TB', 'PCIe 4.0 x4', 1000, 7300, 6300, 9000, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '4.0', 'M', 4, NULL, NULL, NULL),
('990 PRO 2TB', 'Samsung', 'SSD', '2TB', 'PCIe 4.0 x4', 2000, 7450, 6900, 16000, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '4.0', 'M', 4, NULL, NULL, 1200),
('WD_BLACK SN850X 2TB', 'Western Digital', 'SSD', '2TB', 'PCIe 4.0 x4', 2000, 7300, 6600, 14000, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '4.0', 'M', 4, NULL, NULL, NULL),
('WD_BLACK SN770 1TB', 'Western Digital', 'SSD', '1TB', 'PCIe 4.0 x4', 1000, 5150, 4900, 7000, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '4.0', 'M', 4, NULL, NULL, NULL),
('Crucial T500 1TB', 'Crucial', 'SSD', '1TB', 'PCIe 4.0 x4', 1000, 7300, 6800, 9000, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '4.0', 'M', 4, NULL, NULL, NULL),
('Solidigm P44 Pro 1TB', 'Solidigm', 'SSD', '1TB', 'PCIe 4.0 x4', 1000, 7000, 6500, 9000, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '4.0', 'M', 4, NULL, NULL, NULL),
('Samsung 9100 PRO 1TB', 'Samsung', 'SSD', '1TB', 'PCIe 5.0 x4', 1000, 14700, 13300, 18000, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '5.0', 'M', 4, NULL, NULL, NULL),
('Kingston KC3000 1TB', 'Kingston', 'SSD', '1TB', 'PCIe 4.0 x4', 1000, 7000, 6000, 8000, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '4.0', 'M', 4, NULL, NULL, NULL),
('Seagate FireCuda 530 1TB', 'Seagate', 'SSD', '1TB', 'PCIe 4.0 x4', 1000, 7300, 6000, 10000, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '4.0', 'M', 4, NULL, NULL, NULL),
('Samsung 870 EVO 1TB', 'Samsung', 'SSD', '1TB', 'SATA 6Gb/s', 1000, 560, 530, 6000, NULL, 'SATA_SSD', '2.5-inch', 'SATA', NULL, NULL, NULL, NULL, NULL, 600),
('WD Red SN700 1TB', 'Western Digital', 'SSD', '1TB', 'PCIe 3.0 x4', 1000, 3430, 3000, 9000, NULL, 'M2_SSD', 'M.2 2280', 'NVMe', '3.0', 'M', 4, NULL, NULL, NULL);

INSERT INTO public.psu
(name, manufacturer, wattage, efficiency_rating, modular, form_factor, cpu_power_connectors, gpu_power_connectors, price, image_path, length_mm, atx_version, sata_power_connectors)
VALUES
('FOCUS GX-850 ATX 3.1', 'Seasonic', 850, '80 PLUS Gold', 'fully_modular', 'ATX', '[{"type":"EPS_4+4_PIN","quantity":2}]'::jsonb, '[{"type":"12V_2x6","quantity":1},{"type":"PCIe_6+2_PIN","quantity":3}]'::jsonb, 17000, NULL, 140, 'ATX 3.1', '[{"type":"SATA_POWER","quantity":8}]'::jsonb),
('Pure Power 12 M 750W', 'be quiet!', 750, '80 PLUS Gold', 'fully_modular', 'ATX', '[{"type":"EPS_4+4_PIN","quantity":2}]'::jsonb, '[{"type":"12VHPWR","quantity":1},{"type":"PCIe_6+2_PIN","quantity":2}]'::jsonb, 11000, NULL, NULL, 'ATX 3.0', '[{"type":"SATA_POWER","quantity":6}]'::jsonb),
('RM850x (2021)', 'Corsair', 850, '80 PLUS Gold', 'fully_modular', 'ATX', '[{"type":"EPS_4+4_PIN","quantity":2}]'::jsonb, '[{"type":"PCIe_6+2_PIN","quantity":6}]'::jsonb, 14000, NULL, 160, 'ATX 2.4', '[{"type":"SATA_POWER","quantity":14}]'::jsonb),
('FOCUS GX-750 ATX 3.1', 'Seasonic', 750, '80 PLUS Gold', 'fully_modular', 'ATX', '[{"type":"EPS_4+4_PIN","quantity":2}]'::jsonb, '[{"type":"12V_2x6","quantity":1},{"type":"PCIe_6+2_PIN","quantity":3}]'::jsonb, 14000, NULL, 140, 'ATX 3.1', '[{"type":"SATA_POWER","quantity":8}]'::jsonb),
('RM750e (2023)', 'Corsair', 750, '80 PLUS Gold', 'fully_modular', 'ATX', '[{"type":"EPS_4+4_PIN","quantity":2}]'::jsonb, '[{"type":"12VHPWR","quantity":1},{"type":"PCIe_6+2_PIN","quantity":2}]'::jsonb, 10000, NULL, 140, 'ATX 3.0', '[{"type":"SATA_POWER","quantity":8}]'::jsonb),
('MAG A850GL PCIE5', 'MSI', 850, '80 PLUS Gold', 'fully_modular', 'ATX', '[{"type":"EPS_4+4_PIN","quantity":2}]'::jsonb, '[{"type":"12VHPWR","quantity":1},{"type":"PCIe_6+2_PIN","quantity":3}]'::jsonb, 12000, NULL, 140, 'ATX 3.0', '[{"type":"SATA_POWER","quantity":8}]'::jsonb),
('Pure Power 12 M 850W', 'be quiet!', 850, '80 PLUS Gold', 'fully_modular', 'ATX', '[{"type":"EPS_4+4_PIN","quantity":2}]'::jsonb, '[{"type":"12VHPWR","quantity":1},{"type":"PCIe_6+2_PIN","quantity":3}]'::jsonb, 13000, NULL, NULL, 'ATX 3.0', '[{"type":"SATA_POWER","quantity":8}]'::jsonb),
('RM1000x (2024)', 'Corsair', 1000, '80 PLUS Gold', 'fully_modular', 'ATX', '[{"type":"EPS_4+4_PIN","quantity":2}]'::jsonb, '[{"type":"12V_2x6","quantity":1},{"type":"PCIe_6+2_PIN","quantity":4}]'::jsonb, 18000, NULL, NULL, 'ATX 3.1', '[{"type":"SATA_POWER","quantity":12}]'::jsonb);

INSERT INTO public.air_cooler
(name, manufacturer, supported_sockets, height_mm, max_tdp_watts, fan_size_mm, fan_connector, lighting_type, price, image_path)
VALUES
('NH-D15 G2', 'Noctua', ARRAY['AM5', 'AM4', 'LGA1851', 'LGA1700', 'LGA1200'], 168, NULL, 140, 'PWM 4-pin', 'NONE', 10000, NULL),
('AK620', 'DeepCool', ARRAY['AM5', 'AM4', 'LGA1700', 'LGA1200'], 160, 260, 120, 'PWM 4-pin', 'NONE', 5000, NULL),
('Freezer 36', 'ARCTIC', ARRAY['AM5', 'AM4', 'LGA1851', 'LGA1700'], 159, NULL, 120, 'PWM 4-pin', 'NONE', 2500, NULL),
('Peerless Assassin 120 SE', 'Thermalright', ARRAY['AM5', 'AM4', 'LGA1700', 'LGA1200'], 155, NULL, 120, 'PWM 4-pin', 'NONE', 3500, NULL),
('AK400', 'DeepCool', ARRAY['AM5', 'AM4', 'LGA1700', 'LGA1200'], 155, NULL, 120, 'PWM 4-pin', 'NONE', 2500, NULL),
('Phantom Spirit 120 SE', 'Thermalright', ARRAY['AM5', 'AM4', 'LGA1700', 'LGA1200'], 154, NULL, 120, 'PWM 4-pin', 'NONE', 3500, NULL);

INSERT INTO public.aio_cooler
(name, manufacturer, supported_sockets, radiator_size_mm, fan_count, fan_size_mm, fan_connector, pump_connector, lighting_type, max_tdp_watts, price, image_path)
VALUES
('Liquid Freezer III 240', 'ARCTIC', ARRAY['AM5', 'AM4', 'LGA1851', 'LGA1700'], 240, 2, 120, 'PWM 4-pin', 'PWM 4-pin', 'NONE', NULL, 8000, NULL),
('Kraken 240', 'NZXT', ARRAY['AM5', 'AM4', 'LGA1700', 'LGA1200'], 240, 2, 120, 'PWM 4-pin', 'USB 2.0 internal header', 'RGB', NULL, 15000, NULL),
('iCUE LINK H150i RGB', 'Corsair', ARRAY['AM5', 'AM4', 'LGA1851', 'LGA1700'], 360, 3, 120, 'iCUE LINK', 'iCUE LINK', 'RGB', NULL, 22000, NULL),
('Liquid Freezer III 360', 'ARCTIC', ARRAY['AM5', 'AM4', 'LGA1851', 'LGA1700'], 360, 3, 120, 'PWM 4-pin', 'PWM 4-pin', 'NONE', NULL, 11000, NULL),
('Galahad II Trinity 360', 'Lian Li', ARRAY['AM5', 'AM4', 'LGA1700', 'LGA1200'], 360, 3, 120, 'PWM 4-pin', '3-pin', 'ARGB_5V', NULL, 9000, NULL),
('LS720 SE', 'DeepCool', ARRAY['AM5', 'AM4', 'LGA1700', 'LGA1200'], 360, 3, 120, 'PWM 4-pin', '3-pin', 'ARGB_5V', NULL, 8000, NULL);

INSERT INTO public.pc_case
(name, manufacturer, supported_form_factors, max_gpu_length_mm, max_cooler_height_mm, max_psu_length_mm, psu_form_factor, supported_fans, price, image_path, radiator_support, drive_bays, included_fans_count, front_ports, side_panel_type)
VALUES
('LANCOOL 216', 'Lian Li', ARRAY['E-ATX', 'ATX', 'Micro-ATX', 'Mini-ITX'], 392, 180, 220, 'ATX', '[{"position":"front","fan_size_mm":160,"quantity":2},{"position":"rear","fan_size_mm":140,"quantity":1}]'::jsonb, 11000, NULL, '[{"position":"front","radiator_size_mm":360},{"position":"top","radiator_size_mm":360},{"position":"rear","radiator_size_mm":140}]'::jsonb, '[{"type":"2.5_inch","quantity":4},{"type":"3.5_inch","quantity":2}]'::jsonb, 3, '[{"type":"USB-A","quantity":2},{"type":"USB-C","quantity":1},{"type":"audio_combo_jack","quantity":1}]'::jsonb, 'Tempered glass'),
('North', 'Fractal Design', ARRAY['ATX', 'Micro-ATX', 'Mini-ITX'], 355, 170, NULL, 'ATX', '[{"position":"front","fan_size_mm":140,"quantity":2},{"position":"rear","fan_size_mm":120,"quantity":1}]'::jsonb, 10000, NULL, '[{"position":"front","radiator_size_mm":360},{"position":"top","radiator_size_mm":240},{"position":"rear","radiator_size_mm":120}]'::jsonb, '[{"type":"2.5_inch","quantity":2},{"type":"3.5_inch","quantity":2}]'::jsonb, 2, '[{"type":"USB-A","quantity":2},{"type":"USB-C","quantity":1},{"type":"audio_combo_jack","quantity":1}]'::jsonb, 'Tempered glass'),
('H7 Flow (2024)', 'NZXT', ARRAY['ATX', 'Micro-ATX', 'Mini-ITX'], NULL, NULL, NULL, 'ATX', '[{"position":"front","fan_size_mm":140,"quantity":3},{"position":"top","fan_size_mm":140,"quantity":3},{"position":"rear","fan_size_mm":120,"quantity":1}]'::jsonb, 13000, NULL, '[{"position":"front","radiator_size_mm":360},{"position":"top","radiator_size_mm":360},{"position":"rear","radiator_size_mm":120}]'::jsonb, '[{"type":"2.5_inch","quantity":2},{"type":"3.5_inch","quantity":2}]'::jsonb, NULL, '[{"type":"USB-A","quantity":2},{"type":"USB-C","quantity":1},{"type":"audio_combo_jack","quantity":1}]'::jsonb, 'Tempered glass'),
('4000D AIRFLOW', 'Corsair', ARRAY['ATX', 'Micro-ATX', 'Mini-ITX'], 360, 170, 220, 'ATX', '[{"position":"front","fan_size_mm":120,"quantity":3},{"position":"top","fan_size_mm":120,"quantity":2},{"position":"rear","fan_size_mm":120,"quantity":1}]'::jsonb, 7000, NULL, '[{"position":"front","radiator_size_mm":360},{"position":"top","radiator_size_mm":280},{"position":"rear","radiator_size_mm":120}]'::jsonb, '[{"type":"2.5_inch","quantity":2},{"type":"3.5_inch","quantity":2}]'::jsonb, 2, '[{"type":"USB-A","quantity":2},{"type":"USB-C","quantity":1},{"type":"audio_combo_jack","quantity":1}]'::jsonb, 'Tempered glass'),
('H5 Flow (2022)', 'NZXT', ARRAY['ATX', 'Micro-ATX', 'Mini-ITX'], 365, 165, NULL, 'ATX', '[{"position":"front","fan_size_mm":120,"quantity":2},{"position":"rear","fan_size_mm":120,"quantity":1}]'::jsonb, 8000, NULL, '[{"position":"front","radiator_size_mm":280},{"position":"top","radiator_size_mm":240},{"position":"rear","radiator_size_mm":120}]'::jsonb, '[{"type":"2.5_inch","quantity":2},{"type":"3.5_inch","quantity":1}]'::jsonb, 1, '[{"type":"USB-A","quantity":2},{"type":"USB-C","quantity":1},{"type":"audio_combo_jack","quantity":1}]'::jsonb, 'Tempered glass'),
('Pop Air', 'Fractal Design', ARRAY['ATX', 'Micro-ATX', 'Mini-ITX'], 405, 170, NULL, 'ATX', '[{"position":"front","fan_size_mm":120,"quantity":2},{"position":"rear","fan_size_mm":120,"quantity":1}]'::jsonb, 6000, NULL, '[{"position":"front","radiator_size_mm":280},{"position":"top","radiator_size_mm":240},{"position":"rear","radiator_size_mm":120}]'::jsonb, '[{"type":"2.5_inch","quantity":2},{"type":"3.5_inch","quantity":2}]'::jsonb, 3, '[{"type":"USB-A","quantity":2},{"type":"audio_combo_jack","quantity":1}]'::jsonb, 'Tempered glass'),
('North XL', 'Fractal Design', ARRAY['E-ATX', 'ATX', 'Micro-ATX', 'Mini-ITX'], 413, 185, NULL, 'ATX', '[{"position":"front","fan_size_mm":140,"quantity":2},{"position":"rear","fan_size_mm":120,"quantity":1}]'::jsonb, 13000, NULL, '[{"position":"front","radiator_size_mm":360},{"position":"top","radiator_size_mm":240},{"position":"rear","radiator_size_mm":120}]'::jsonb, '[{"type":"2.5_inch","quantity":2},{"type":"3.5_inch","quantity":2}]'::jsonb, NULL, '[{"type":"USB-A","quantity":2},{"type":"USB-C","quantity":1},{"type":"audio_combo_jack","quantity":1}]'::jsonb, 'Tempered glass'),
('3500X', 'Corsair', ARRAY['E-ATX', 'ATX', 'Micro-ATX', 'Mini-ITX'], NULL, NULL, NULL, 'ATX', '[{"position":"front","fan_size_mm":120,"quantity":3},{"position":"side","fan_size_mm":120,"quantity":3},{"position":"bottom","fan_size_mm":120,"quantity":2},{"position":"rear","fan_size_mm":120,"quantity":1}]'::jsonb, 12000, NULL, '[{"position":"side","radiator_size_mm":360},{"position":"top","radiator_size_mm":360},{"position":"bottom","radiator_size_mm":240}]'::jsonb, '[{"type":"2.5_inch","quantity":2},{"type":"3.5_inch","quantity":2}]'::jsonb, NULL, '[{"type":"USB-A","quantity":2},{"type":"USB-C","quantity":1},{"type":"audio_combo_jack","quantity":1}]'::jsonb, 'Tempered glass');

-- ---------------------------------------------------------------------------
-- Уточняющие характеристики комплектующих.
--
-- INSERT'ы выше задают минимум, необходимый для проверки совместимости.
-- Здесь дозаполняются остальные полезные поля: габариты, разъёмы питания,
-- пропускная способность памяти, тайминги, ресурс накопителей и т.д.
-- Значения привязаны к name, поэтому блок не зависит от порядка строк.
-- Цены в INSERT'ах ниже — ориентировочные (примерная стоимость на момент
-- сборки каталога), а не актуальные розничные; служат для приблизительного
-- расчёта итоговой цены сборки.
-- ---------------------------------------------------------------------------

UPDATE public.cpu AS t SET base_clock_ghz = v.base_clock_ghz
FROM (VALUES
  ('Core Ultra 5 245K', 4.2)
) AS v(name, base_clock_ghz)
WHERE t.name = v.name;

UPDATE public.gpu AS t SET
  length_mm = v.length_mm,
  height_mm = v.height_mm,
  width_mm = v.width_mm,
  slot_width = v.slot_width,
  power_connector = v.power_connector,
  memory_bandwidth_gbps = v.memory_bandwidth_gbps
FROM (VALUES
  ('GeForce RTX 4060', 244, 112, 40, 2, '1x 8-pin', 272),
  ('GeForce RTX 5090', 304, 137, 61, 3, '1x 12V-2x6', 1792),
  ('Arc B580', 272, 115, 42, 2, '1x 8-pin', 456),
  ('Radeon RX 9070 XT (GPU reference specifications)', 267, 111, 51, 2, '2x 8-pin', 640),
  ('GeForce RTX 5070', 242, 112, 40, 2, '1x 12V-2x6', 672),
  ('GeForce RTX 5070 Ti', 304, 120, 50, 2, '1x 12V-2x6', 896),
  ('GeForce RTX 5080', 304, 137, 48, 2, '1x 12V-2x6', 960),
  ('Arc B570', 249, 115, 42, 2, '1x 8-pin', 380),
  ('GeForce RTX 4070 SUPER', 244, 112, 40, 2, '1x 12VHPWR', 504),
  ('GeForce RTX 5060 Ti 16GB', 244, 112, 40, 2, '1x 8-pin', 448),
  ('Radeon RX 9070', 267, 111, 51, 2, '2x 8-pin', 640),
  ('Radeon RX 9060 XT 16GB (GPU reference specifications)', 200, 111, 40, 2, '1x 8-pin', 322)
) AS v(name, length_mm, height_mm, width_mm, slot_width, power_connector, memory_bandwidth_gbps)
WHERE t.name = v.name;

UPDATE public.motherboard AS t SET
  max_memory_speed_mhz = v.max_memory_speed_mhz,
  sata_ports = v.sata_ports
FROM (VALUES
  ('B850 AORUS ELITE WIFI7', 8200, 4),
  ('MAG X870 TOMAHAWK WIFI', 8400, 4),
  ('TUF GAMING Z790-PLUS WIFI', 7800, 4),
  ('B760 GAMING PLUS WIFI', 6800, 4),
  ('B650 AORUS ELITE AX', 8000, 4)
) AS v(name, max_memory_speed_mhz, sata_ports)
WHERE t.name = v.name;

UPDATE public.ram AS t SET timings = v.timings
FROM (VALUES
  ('Vengeance DDR5 32GB Kit (2x16GB) 6000MT/s', 'CL36'),
  ('Ripjaws S5 DDR5 32GB Kit (2x16GB) 6000MT/s', 'CL36'),
  ('FURY Beast DDR5 64GB Kit (2x32GB) 6000MT/s', 'CL36'),
  ('Vengeance DDR5 64GB Kit (2x32GB) 6000MT/s', 'CL36'),
  ('Flare X5 DDR5 32GB Kit (2x16GB) 6000MT/s', 'CL32'),
  ('Dominator Titanium DDR5 48GB Kit (2x24GB) 7200MT/s', 'CL36'),
  ('FURY Renegade DDR5 32GB Kit (2x16GB) 6400MT/s', 'CL32')
) AS v(name, timings)
WHERE t.name = v.name;

UPDATE public.storage AS t SET
  dram = v.dram,
  endurance_tbw = v.endurance_tbw
FROM (VALUES
  ('990 PRO 1TB', TRUE, 600),
  ('WD_BLACK SN850X 1TB', TRUE, 600),
  ('990 PRO 2TB', TRUE, 1200),
  ('WD_BLACK SN850X 2TB', TRUE, 1200),
  ('WD_BLACK SN770 1TB', FALSE, 600),
  ('Crucial T500 1TB', TRUE, 600),
  ('Solidigm P44 Pro 1TB', TRUE, 700),
  ('Samsung 9100 PRO 1TB', TRUE, 600),
  ('Kingston KC3000 1TB', TRUE, 800),
  ('Seagate FireCuda 530 1TB', TRUE, 1275),
  ('Samsung 870 EVO 1TB', TRUE, 600),
  ('WD Red SN700 1TB', TRUE, 2000)
) AS v(name, dram, endurance_tbw)
WHERE t.name = v.name;

UPDATE public.psu AS t SET length_mm = v.length_mm
FROM (VALUES
  ('Pure Power 12 M 750W', 160),
  ('Pure Power 12 M 850W', 160),
  ('RM1000x (2024)', 180)
) AS v(name, length_mm)
WHERE t.name = v.name;

UPDATE public.pc_case AS t SET
  max_gpu_length_mm = v.max_gpu_length_mm,
  max_cooler_height_mm = v.max_cooler_height_mm,
  max_psu_length_mm = v.max_psu_length_mm,
  included_fans_count = v.included_fans_count
FROM (VALUES
  ('H7 Flow (2024)', 410, 185, 200, 3),
  ('North', 355, 170, 200, 2),
  ('H5 Flow (2022)', 365, 165, 180, 1),
  ('Pop Air', 405, 170, 200, 3),
  ('North XL', 413, 185, 250, 2),
  ('3500X', 400, 170, 200, 3)
) AS v(name, max_gpu_length_mm, max_cooler_height_mm, max_psu_length_mm, included_fans_count)
WHERE t.name = v.name;

UPDATE public.air_cooler AS t SET max_tdp_watts = v.max_tdp_watts
FROM (VALUES
  ('NH-D15 G2', 280),
  ('Freezer 36', 210),
  ('Peerless Assassin 120 SE', 245),
  ('AK400', 220),
  ('Phantom Spirit 120 SE', 280)
) AS v(name, max_tdp_watts)
WHERE t.name = v.name;

UPDATE public.aio_cooler AS t SET max_tdp_watts = v.max_tdp_watts
FROM (VALUES
  ('Liquid Freezer III 240', 250),
  ('Kraken 240', 250),
  ('iCUE LINK H150i RGB', 300),
  ('Liquid Freezer III 360', 300),
  ('Galahad II Trinity 360', 300),
  ('LS720 SE', 280)
) AS v(name, max_tdp_watts)
WHERE t.name = v.name;

-- Пути к фотографиям. Файлы лежат в data/assets, backend отдаёт их
-- по /media, поэтому в БД хранится путь относительно корня проекта.
-- Сгенерировано tools/fetch_component_images.py --emit-seed-sql.
UPDATE public.cpu AS t SET image_path = v.image_path
FROM (VALUES
  ('Ryzen 5 9600X', 'data/assets/cpu/1.jpg'),
  ('Ryzen 7 9800X3D', 'data/assets/cpu/2.jpg'),
  ('Core i5-14600K', 'data/assets/cpu/3.jpg'),
  ('Core Ultra 5 245K', 'data/assets/cpu/4.jpg'),
  ('Ryzen 5 7600', 'data/assets/cpu/5.jpg'),
  ('Ryzen 7 7700', 'data/assets/cpu/6.jpg'),
  ('Ryzen 9 9950X', 'data/assets/cpu/7.jpg'),
  ('Ryzen 7 9700X', 'data/assets/cpu/8.jpg'),
  ('Core i5-13600K', 'data/assets/cpu/9.jpg'),
  ('Core i7-14700K', 'data/assets/cpu/10.jpg'),
  ('Core Ultra 7 265K', 'data/assets/cpu/11.jpg'),
  ('Core Ultra 9 285K', 'data/assets/cpu/12.jpg')
) AS v(name, image_path)
WHERE t.name = v.name;

UPDATE public.gpu AS t SET image_path = v.image_path
FROM (VALUES
  ('GeForce RTX 4060', 'data/assets/gpu/1.jpg'),
  ('GeForce RTX 5090', 'data/assets/gpu/2.jpg'),
  ('Arc B580', 'data/assets/gpu/3.jpg'),
  ('Radeon RX 9070 XT (GPU reference specifications)', 'data/assets/gpu/4.jpg'),
  ('GeForce RTX 5070', 'data/assets/gpu/5.jpg'),
  ('GeForce RTX 5070 Ti', 'data/assets/gpu/6.jpg'),
  ('GeForce RTX 5080', 'data/assets/gpu/7.jpg'),
  ('Arc B570', 'data/assets/gpu/8.jpg'),
  ('GeForce RTX 4070 SUPER', 'data/assets/gpu/9.jpg'),
  ('GeForce RTX 5060 Ti 16GB', 'data/assets/gpu/10.jpg'),
  ('Radeon RX 9070', 'data/assets/gpu/11.jpg'),
  ('Radeon RX 9060 XT 16GB (GPU reference specifications)', 'data/assets/gpu/12.jpg')
) AS v(name, image_path)
WHERE t.name = v.name;

UPDATE public.motherboard AS t SET image_path = v.image_path
FROM (VALUES
  ('ROG STRIX B650E-F GAMING WIFI', 'data/assets/motherboard/1.jpg'),
  ('MAG B650 TOMAHAWK WIFI', 'data/assets/motherboard/2.jpg'),
  ('Z790 AORUS ELITE AX', 'data/assets/motherboard/3.jpg'),
  ('TUF GAMING B850-PLUS WIFI', 'data/assets/motherboard/4.jpg'),
  ('MAG B850 TOMAHAWK WIFI', 'data/assets/motherboard/5.jpg'),
  ('B850 AORUS ELITE WIFI7', 'data/assets/motherboard/6.jpg'),
  ('MAG X870 TOMAHAWK WIFI', 'data/assets/motherboard/7.jpg'),
  ('TUF GAMING Z790-PLUS WIFI', 'data/assets/motherboard/8.jpg'),
  ('B760 GAMING PLUS WIFI', 'data/assets/motherboard/9.jpg'),
  ('B650 AORUS ELITE AX', 'data/assets/motherboard/10.jpg')
) AS v(name, image_path)
WHERE t.name = v.name;

UPDATE public.ram AS t SET image_path = v.image_path
FROM (VALUES
  ('FURY Beast DDR5 32GB Kit (2x16GB) 6000MT/s', 'data/assets/ram/1.jpg'),
  ('Vengeance DDR5 32GB Kit (2x16GB) 6000MT/s', 'data/assets/ram/2.jpg'),
  ('Ripjaws S5 DDR5 32GB Kit (2x16GB) 6000MT/s', 'data/assets/ram/3.jpg'),
  ('FURY Beast DDR5 64GB Kit (2x32GB) 6000MT/s', 'data/assets/ram/4.jpg'),
  ('Vengeance DDR5 64GB Kit (2x32GB) 6000MT/s', 'data/assets/ram/5.jpg'),
  ('Flare X5 DDR5 32GB Kit (2x16GB) 6000MT/s', 'data/assets/ram/6.jpg'),
  ('Dominator Titanium DDR5 48GB Kit (2x24GB) 7200MT/s', 'data/assets/ram/7.jpg'),
  ('FURY Renegade DDR5 32GB Kit (2x16GB) 6400MT/s', 'data/assets/ram/8.jpg')
) AS v(name, image_path)
WHERE t.name = v.name;

UPDATE public.storage AS t SET image_path = v.image_path
FROM (VALUES
  ('990 PRO 1TB', 'data/assets/storage/1.jpg'),
  ('WD_BLACK SN850X 1TB', 'data/assets/storage/2.jpg'),
  ('990 PRO 2TB', 'data/assets/storage/3.jpg'),
  ('WD_BLACK SN850X 2TB', 'data/assets/storage/4.jpg'),
  ('WD_BLACK SN770 1TB', 'data/assets/storage/5.jpg'),
  ('Crucial T500 1TB', 'data/assets/storage/6.jpg'),
  ('Solidigm P44 Pro 1TB', 'data/assets/storage/7.jpg'),
  ('Samsung 9100 PRO 1TB', 'data/assets/storage/8.jpg'),
  ('Kingston KC3000 1TB', 'data/assets/storage/9.jpg'),
  ('Seagate FireCuda 530 1TB', 'data/assets/storage/10.jpg'),
  ('Samsung 870 EVO 1TB', 'data/assets/storage/11.jpg'),
  ('WD Red SN700 1TB', 'data/assets/storage/12.jpg')
) AS v(name, image_path)
WHERE t.name = v.name;

UPDATE public.psu AS t SET image_path = v.image_path
FROM (VALUES
  ('FOCUS GX-850 ATX 3.1', 'data/assets/psu/1.jpg'),
  ('Pure Power 12 M 750W', 'data/assets/psu/2.jpg'),
  ('RM850x (2021)', 'data/assets/psu/3.jpg'),
  ('FOCUS GX-750 ATX 3.1', 'data/assets/psu/4.jpg'),
  ('RM750e (2023)', 'data/assets/psu/5.jpg'),
  ('MAG A850GL PCIE5', 'data/assets/psu/6.jpg'),
  ('Pure Power 12 M 850W', 'data/assets/psu/7.jpg'),
  ('RM1000x (2024)', 'data/assets/psu/8.jpg')
) AS v(name, image_path)
WHERE t.name = v.name;

UPDATE public.pc_case AS t SET image_path = v.image_path
FROM (VALUES
  ('LANCOOL 216', 'data/assets/pc_case/1.jpg'),
  ('North', 'data/assets/pc_case/2.jpg'),
  ('H7 Flow (2024)', 'data/assets/pc_case/3.jpg'),
  ('4000D AIRFLOW', 'data/assets/pc_case/4.jpg'),
  ('H5 Flow (2022)', 'data/assets/pc_case/5.jpg'),
  ('Pop Air', 'data/assets/pc_case/6.jpg'),
  ('North XL', 'data/assets/pc_case/7.jpg'),
  ('3500X', 'data/assets/pc_case/8.jpg')
) AS v(name, image_path)
WHERE t.name = v.name;

UPDATE public.air_cooler AS t SET image_path = v.image_path
FROM (VALUES
  ('NH-D15 G2', 'data/assets/air_cooler/1.jpg'),
  ('AK620', 'data/assets/air_cooler/2.jpg'),
  ('Freezer 36', 'data/assets/air_cooler/3.jpg'),
  ('Peerless Assassin 120 SE', 'data/assets/air_cooler/4.jpg'),
  ('AK400', 'data/assets/air_cooler/5.jpg'),
  ('Phantom Spirit 120 SE', 'data/assets/air_cooler/6.jpg')
) AS v(name, image_path)
WHERE t.name = v.name;

UPDATE public.aio_cooler AS t SET image_path = v.image_path
FROM (VALUES
  ('Liquid Freezer III 240', 'data/assets/aio_cooler/1.jpg'),
  ('Kraken 240', 'data/assets/aio_cooler/2.jpg'),
  ('iCUE LINK H150i RGB', 'data/assets/aio_cooler/3.jpg'),
  ('Liquid Freezer III 360', 'data/assets/aio_cooler/4.jpg'),
  ('Galahad II Trinity 360', 'data/assets/aio_cooler/5.jpg'),
  ('LS720 SE', 'data/assets/aio_cooler/6.jpg')
) AS v(name, image_path)
WHERE t.name = v.name;

COMMIT;
