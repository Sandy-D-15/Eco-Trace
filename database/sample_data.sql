-- =====================================================================
-- ECOTRACE SEED DATA
-- Demo credentials are created by backend/seed.py using DEMO_USER_PASSWORD.
-- =====================================================================

USE `ecotrace_db`;

-- 1. Demo users
-- Run `python backend/seed.py` with DEMO_USER_PASSWORD set before loading
-- the remaining sample records.

-- 2. Profiles
INSERT INTO `resident_profiles` (`user_id`, `address`, `total_reward_points`, `latitude`, `longitude`) VALUES
(2, 'Andheri West, SV Road, Mumbai', 150, 19.1136, 72.8697);

INSERT INTO `worker_profiles` (`user_id`, `employee_code`, `is_on_duty`, `current_latitude`, `current_longitude`) VALUES
(3, 'WRK-MUM-101', 1, 19.1170, 72.8710);

INSERT INTO `recycling_centre_profiles` (`user_id`, `centre_name`, `license_number`, `operating_hours`) VALUES
(4, 'GreenEarth Recovery Center', 'MCGM-REC-2026-88', '08:30 AM - 07:00 PM');

-- 3. Vehicles
INSERT INTO `vehicles` (`id`, `registration_number`, `vehicle_type`, `capacity_kg`, `fuel_type`, `status`, `current_latitude`, `current_longitude`, `last_gps_update`) VALUES
(1, 'MH-02-EE-4501', 'Compactor Truck (Heavy)', 3500.00, 'CNG', 'available', 19.1155, 72.8660, NOW()),
(2, 'MH-02-EE-8922', 'Electric Tipper Van', 1200.00, 'Electric', 'on_route', 19.1190, 72.8735, NOW()),
(3, 'MH-02-EE-1290', 'Rear Loader Truck', 2800.00, 'Diesel', 'idle', 19.1080, 72.8620, NOW());

-- 4. Physical Bins with Secure QR Tokens
INSERT INTO `bins` (`id`, `bin_code`, `qr_token`, `capacity_liters`, `current_fill_percentage`, `waste_category`, `latitude`, `longitude`, `address`, `status`) VALUES
(1, 'BIN-MUM-AND-01', 'ECOTRACE-BIN-AND-01-SECURE-TOKEN-A9F7', 600, 75, 'plastic', 19.1140, 72.8685, 'Near Andheri Metro Station Pillar 42', 'active'),
(2, 'BIN-MUM-AND-02', 'ECOTRACE-BIN-AND-02-SECURE-TOKEN-B8K2', 600, 30, 'organic', 19.1162, 72.8720, 'Azad Nagar Junction Market Gate', 'active'),
(3, 'BIN-MUM-AND-03', 'ECOTRACE-BIN-AND-03-SECURE-TOKEN-C3X9', 400, 90, 'electronic', 19.1120, 72.8640, 'Lokhandwala Main Circle', 'full');

-- 5. Recycling Centres
INSERT INTO `recycling_centres` (`id`, `manager_id`, `name`, `contact_phone`, `email`, `address`, `latitude`, `longitude`, `operating_hours`) VALUES
(1, 4, 'GreenEarth E-Waste & Plastic Center', '+91 9765432109', 'andheri@greenearth.org', 'Plot 14, MIDC Industrial Area, Andheri East, Mumbai', 19.1215, 72.8670, '08:30 AM - 07:00 PM'),
(2, NULL, 'CleanCity Paper & Metal Recycling Depot', '+91 9833344455', 'depot@cleancity.org', 'Saki Naka Link Road, Andheri East, Mumbai', 19.1050, 72.8820, '09:00 AM - 06:00 PM');

-- 6. Accepted Waste Types
INSERT INTO `accepted_waste_types` (`centre_id`, `waste_category`, `rate_per_kg`) VALUES
(1, 'plastic', 15.00),
(1, 'electronic', 45.00),
(1, 'metal', 30.00),
(2, 'paper', 12.00),
(2, 'metal', 32.00),
(2, 'glass', 8.00);

