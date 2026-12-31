-- =====================================================================
-- ECOTRACE DATABASE SCHEMA
-- Target Database: MySQL 8.0+ / MariaDB 10.4+ (XAMPP Compatible)
-- University of Mumbai - TYCS Semester 6 Major Project
-- =====================================================================

CREATE DATABASE IF NOT EXISTS `ecotrace_db` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `ecotrace_db`;

SET FOREIGN_KEY_CHECKS = 0;

-- 1. Users Table (Core Auth with RBAC)
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `email` VARCHAR(150) NOT NULL UNIQUE,
    `password_hash` VARCHAR(255) NOT NULL,
    `full_name` VARCHAR(100) NOT NULL,
    `phone` VARCHAR(20) NULL,
    `role` ENUM('resident', 'worker', 'admin', 'recycler') NOT NULL DEFAULT 'resident',
    `is_active` BOOLEAN NOT NULL DEFAULT TRUE,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX `idx_users_role` (`role`),
    INDEX `idx_users_email` (`email`)
) ENGINE=InnoDB;

-- 2. Resident Profiles
DROP TABLE IF EXISTS `resident_profiles`;
CREATE TABLE `resident_profiles` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `user_id` INT NOT NULL UNIQUE,
    `address` VARCHAR(255) NULL,
    `total_reward_points` INT NOT NULL DEFAULT 0,
    `latitude` DECIMAL(10, 8) NULL,
    `longitude` DECIMAL(11, 8) NULL,
    CONSTRAINT `fk_resident_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 3. Worker Profiles
DROP TABLE IF EXISTS `worker_profiles`;
CREATE TABLE `worker_profiles` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `user_id` INT NOT NULL UNIQUE,
    `employee_code` VARCHAR(50) NOT NULL UNIQUE,
    `is_on_duty` BOOLEAN NOT NULL DEFAULT FALSE,
    `shift_started_at` DATETIME NULL,
    `current_latitude` DECIMAL(10, 8) NULL,
    `current_longitude` DECIMAL(11, 8) NULL,
    `last_active_at` DATETIME NULL,
    CONSTRAINT `fk_worker_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 4. Recycling Centre Profiles
DROP TABLE IF EXISTS `recycling_centre_profiles`;
CREATE TABLE `recycling_centre_profiles` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `user_id` INT NOT NULL UNIQUE,
    `centre_name` VARCHAR(150) NOT NULL,
    `license_number` VARCHAR(100) NULL,
    `operating_hours` VARCHAR(100) NULL,
    CONSTRAINT `fk_recycler_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 5. Waste Reports
DROP TABLE IF EXISTS `waste_reports`;
CREATE TABLE `waste_reports` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `resident_id` INT NOT NULL,
    `description` TEXT NULL,
    `reported_category` ENUM('plastic', 'paper', 'metal', 'glass', 'organic', 'electronic', 'mixed') NOT NULL,
    `confirmed_category` ENUM('plastic', 'paper', 'metal', 'glass', 'organic', 'electronic', 'mixed') NULL,
    `latitude` DECIMAL(10, 8) NOT NULL,
    `longitude` DECIMAL(11, 8) NOT NULL,
    `address` VARCHAR(255) NULL,
    `status` ENUM('pending', 'verified', 'assigned', 'collected', 'rejected') NOT NULL DEFAULT 'pending',
    `is_duplicate` BOOLEAN NOT NULL DEFAULT FALSE,
    `duplicate_of_id` INT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT `fk_report_resident` FOREIGN KEY (`resident_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_report_duplicate` FOREIGN KEY (`duplicate_of_id`) REFERENCES `waste_reports` (`id`) ON DELETE SET NULL,
    INDEX `idx_reports_status` (`status`),
    INDEX `idx_reports_coords` (`latitude`, `longitude`)
) ENGINE=InnoDB;

-- 6. Waste Media (Uploads)
DROP TABLE IF EXISTS `waste_media`;
CREATE TABLE `waste_media` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `report_id` INT NOT NULL,
    `file_path` VARCHAR(255) NOT NULL,
    `file_type` VARCHAR(50) NOT NULL,
    `uploaded_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_media_report` FOREIGN KEY (`report_id`) REFERENCES `waste_reports` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 7. AI Predictions
DROP TABLE IF EXISTS `ai_predictions`;
CREATE TABLE `ai_predictions` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `report_id` INT NOT NULL UNIQUE,
    `predicted_category` VARCHAR(50) NOT NULL,
    `confidence_score` DECIMAL(5, 4) NOT NULL,
    `model_version` VARCHAR(50) NOT NULL DEFAULT 'MobileNetV2-Waste-v1',
    `raw_probabilities_json` TEXT NULL,
    `is_accepted_by_user` BOOLEAN NOT NULL DEFAULT TRUE,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_ai_report` FOREIGN KEY (`report_id`) REFERENCES `waste_reports` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 8. Bins (Physical Smart Bins with QR)
DROP TABLE IF EXISTS `bins`;
CREATE TABLE `bins` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `bin_code` VARCHAR(50) NOT NULL UNIQUE,
    `qr_token` VARCHAR(128) NOT NULL UNIQUE,
    `capacity_liters` INT NOT NULL DEFAULT 500,
    `current_fill_percentage` INT NOT NULL DEFAULT 0,
    `waste_category` ENUM('plastic', 'paper', 'metal', 'glass', 'organic', 'electronic', 'mixed') NOT NULL,
    `latitude` DECIMAL(10, 8) NOT NULL,
    `longitude` DECIMAL(11, 8) NOT NULL,
    `address` VARCHAR(255) NULL,
    `status` ENUM('active', 'full', 'maintenance', 'inactive') NOT NULL DEFAULT 'active',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 9. Collection Requests
DROP TABLE IF EXISTS `collection_requests`;
CREATE TABLE `collection_requests` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `report_id` INT NULL,
    `bin_id` INT NULL,
    `priority` ENUM('low', 'medium', 'high', 'urgent') NOT NULL DEFAULT 'medium',
    `status` ENUM('queued', 'scheduled', 'in_progress', 'completed', 'cancelled') NOT NULL DEFAULT 'queued',
    `scheduled_date` DATE NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_req_report` FOREIGN KEY (`report_id`) REFERENCES `waste_reports` (`id`) ON DELETE SET NULL,
    CONSTRAINT `fk_req_bin` FOREIGN KEY (`bin_id`) REFERENCES `bins` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB;

-- 10. Vehicles
DROP TABLE IF EXISTS `vehicles`;
CREATE TABLE `vehicles` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `registration_number` VARCHAR(30) NOT NULL UNIQUE,
    `vehicle_type` VARCHAR(50) NOT NULL DEFAULT 'Compactor Truck',
    `capacity_kg` DECIMAL(10, 2) NOT NULL DEFAULT 2000.00,
    `fuel_type` VARCHAR(30) NOT NULL DEFAULT 'Diesel',
    `status` ENUM('available', 'assigned', 'on_route', 'idle', 'maintenance', 'offline') NOT NULL DEFAULT 'available',
    `current_latitude` DECIMAL(10, 8) NULL,
    `current_longitude` DECIMAL(11, 8) NULL,
    `last_gps_update` DATETIME NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 11. Assignments (Worker + Vehicle + Task)
DROP TABLE IF EXISTS `assignments`;
CREATE TABLE `assignments` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `request_id` INT NOT NULL,
    `worker_id` INT NOT NULL,
    `vehicle_id` INT NOT NULL,
    `assigned_by_id` INT NOT NULL,
    `assigned_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `status` ENUM('assigned', 'accepted', 'in_transit', 'completed', 'reassigned') NOT NULL DEFAULT 'assigned',
    CONSTRAINT `fk_assign_req` FOREIGN KEY (`request_id`) REFERENCES `collection_requests` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_assign_worker` FOREIGN KEY (`worker_id`) REFERENCES `users` (`id`) ON DELETE RESTRICT,
    CONSTRAINT `fk_assign_vehicle` FOREIGN KEY (`vehicle_id`) REFERENCES `vehicles` (`id`) ON DELETE RESTRICT,
    CONSTRAINT `fk_assign_admin` FOREIGN KEY (`assigned_by_id`) REFERENCES `users` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 12. Vehicle Locations (GPS Telemetry History)
DROP TABLE IF EXISTS `vehicle_locations`;
CREATE TABLE `vehicle_locations` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `vehicle_id` INT NOT NULL,
    `worker_id` INT NOT NULL,
    `latitude` DECIMAL(10, 8) NOT NULL,
    `longitude` DECIMAL(11, 8) NOT NULL,
    `speed_kmh` DECIMAL(6, 2) NULL DEFAULT 0.0,
    `heading_degrees` DECIMAL(6, 2) NULL,
    `recorded_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_loc_vehicle` FOREIGN KEY (`vehicle_id`) REFERENCES `vehicles` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_loc_worker` FOREIGN KEY (`worker_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
    INDEX `idx_vloc_time` (`vehicle_id`, `recorded_at`)
) ENGINE=InnoDB;

-- 13. Collection Routes
DROP TABLE IF EXISTS `collection_routes`;
CREATE TABLE `collection_routes` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(100) NOT NULL,
    `vehicle_id` INT NOT NULL,
    `worker_id` INT NOT NULL,
    `total_distance_km` DECIMAL(8, 2) NOT NULL DEFAULT 0.0,
    `estimated_duration_minutes` INT NOT NULL DEFAULT 0,
    `status` ENUM('draft', 'active', 'completed', 'cancelled') NOT NULL DEFAULT 'draft',
    `route_geometry_json` LONGTEXT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_route_vehicle` FOREIGN KEY (`vehicle_id`) REFERENCES `vehicles` (`id`) ON DELETE RESTRICT,
    CONSTRAINT `fk_route_worker` FOREIGN KEY (`worker_id`) REFERENCES `users` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 14. Route Stops
DROP TABLE IF EXISTS `route_stops`;
CREATE TABLE `route_stops` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `route_id` INT NOT NULL,
    `request_id` INT NOT NULL,
    `stop_order` INT NOT NULL,
    `latitude` DECIMAL(10, 8) NOT NULL,
    `longitude` DECIMAL(11, 8) NOT NULL,
    `address` VARCHAR(255) NULL,
    `status` ENUM('pending', 'arrived', 'completed', 'skipped') NOT NULL DEFAULT 'pending',
    `arrival_time` DATETIME NULL,
    `departure_time` DATETIME NULL,
    CONSTRAINT `fk_stop_route` FOREIGN KEY (`route_id`) REFERENCES `collection_routes` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_stop_req` FOREIGN KEY (`request_id`) REFERENCES `collection_requests` (`id`) ON DELETE CASCADE,
    UNIQUE KEY `uk_route_stop_order` (`route_id`, `stop_order`)
) ENGINE=InnoDB;

-- 15. Collection Evidence
DROP TABLE IF EXISTS `collection_evidence`;
CREATE TABLE `collection_evidence` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `assignment_id` INT NOT NULL,
    `before_image_path` VARCHAR(255) NULL,
    `after_image_path` VARCHAR(255) NOT NULL,
    `qr_verified` BOOLEAN NOT NULL DEFAULT FALSE,
    `qr_verified_at` DATETIME NULL,
    `verified_by_worker_id` INT NOT NULL,
    `collected_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `notes` TEXT NULL,
    CONSTRAINT `fk_evid_assignment` FOREIGN KEY (`assignment_id`) REFERENCES `assignments` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_evid_worker` FOREIGN KEY (`verified_by_worker_id`) REFERENCES `users` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 16. Recycling Centres
DROP TABLE IF EXISTS `recycling_centres`;
CREATE TABLE `recycling_centres` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `manager_id` INT NULL,
    `name` VARCHAR(150) NOT NULL,
    `contact_phone` VARCHAR(20) NULL,
    `email` VARCHAR(150) NULL,
    `address` VARCHAR(255) NOT NULL,
    `latitude` DECIMAL(10, 8) NOT NULL,
    `longitude` DECIMAL(11, 8) NOT NULL,
    `operating_hours` VARCHAR(100) NOT NULL DEFAULT '9:00 AM - 6:00 PM',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_rc_manager` FOREIGN KEY (`manager_id`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB;

-- 17. Accepted Waste Types
DROP TABLE IF EXISTS `accepted_waste_types`;
CREATE TABLE `accepted_waste_types` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `centre_id` INT NOT NULL,
    `waste_category` ENUM('plastic', 'paper', 'metal', 'glass', 'organic', 'electronic', 'mixed') NOT NULL,
    `rate_per_kg` DECIMAL(8, 2) NOT NULL DEFAULT 0.00,
    CONSTRAINT `fk_awt_centre` FOREIGN KEY (`centre_id`) REFERENCES `recycling_centres` (`id`) ON DELETE CASCADE,
    UNIQUE KEY `uk_centre_waste` (`centre_id`, `waste_category`)
) ENGINE=InnoDB;

-- 18. Recycling Records (Transactions)
DROP TABLE IF EXISTS `recycling_records`;
CREATE TABLE `recycling_records` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `centre_id` INT NOT NULL,
    `resident_id` INT NULL,
    `waste_category` VARCHAR(50) NOT NULL,
    `weight_kg` DECIMAL(10, 2) NOT NULL,
    `points_issued` INT NOT NULL DEFAULT 0,
    `recorded_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_rr_centre` FOREIGN KEY (`centre_id`) REFERENCES `recycling_centres` (`id`) ON DELETE RESTRICT,
    CONSTRAINT `fk_rr_resident` FOREIGN KEY (`resident_id`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB;

-- 19. Reward Transactions (Immutable Ledger)
DROP TABLE IF EXISTS `reward_transactions`;
CREATE TABLE `reward_transactions` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `user_id` INT NOT NULL,
    `report_id` INT NULL,
    `points` INT NOT NULL,
    `transaction_type` ENUM('earned_report', 'earned_recycle', 'redeemed', 'bonus', 'adjustment') NOT NULL,
    `description` VARCHAR(255) NOT NULL,
    `reference_hash` VARCHAR(64) NOT NULL UNIQUE,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_reward_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_reward_report` FOREIGN KEY (`report_id`) REFERENCES `waste_reports` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB;

-- 20. Notifications
DROP TABLE IF EXISTS `notifications`;
CREATE TABLE `notifications` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `user_id` INT NOT NULL,
    `title` VARCHAR(150) NOT NULL,
    `message` TEXT NOT NULL,
    `notification_type` VARCHAR(50) NOT NULL,
    `is_read` BOOLEAN NOT NULL DEFAULT FALSE,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_notif_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 21. Activity Logs (Audit Trail)
DROP TABLE IF EXISTS `activity_logs`;
CREATE TABLE `activity_logs` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `user_id` INT NULL,
    `action` VARCHAR(100) NOT NULL,
    `entity_name` VARCHAR(50) NOT NULL,
    `entity_id` INT NULL,
    `details_json` TEXT NULL,
    `ip_address` VARCHAR(45) NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_log_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE SET NULL,
    INDEX `idx_log_action` (`action`, `created_at`)
) ENGINE=InnoDB;

SET FOREIGN_KEY_CHECKS = 1;

