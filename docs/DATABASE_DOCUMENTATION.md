# EcoTrace – Database Schema & Architecture Documentation

> **Course:** TYCS Semester 6 Major Project – University of Mumbai  
> **System:** EcoTrace (AI-Powered Smart Waste Management & Recycling Network)  
> **ORM Engine:** SQLAlchemy 2.0+ with Flask-Migrate (Alembic)

---

## 1. Relational Database Overview

EcoTrace utilizes a fully normalized, relational schema comprising **21 interconnected tables** designed to support transactional consistency, ACID compliance, historical audit logging, and high-frequency geospatial telematics.

### Supported Databases
- **Development & Testing:** SQLite 3.x (`backend/ecotrace.db`)
- **Production Enterprise Deployment:** MySQL 8.0+ / MariaDB 10.5+ / PostgreSQL 15+

---

## 2. Complete Entity-Relationship Schema (21 Tables)

### 2.1 Table: `users`
Stores core authentication credentials, role identities, and user contact details.
- **`id`** (Integer, Primary Key, Auto-increment)
- **`username`** (String(80), Unique, Not Null)
- **`email`** (String(120), Unique, Not Null, Indexed)
- **`password_hash`** (String(255), Not Null)
- **`role`** (Enum: `'admin'`, `'worker'`, `'resident'`, Default: `'resident'`, Not Null)
- **`first_name`** (String(80), Nullable)
- **`last_name`** (String(80), Nullable)
- **`phone`** (String(20), Nullable)
- **`address`** (String(255), Nullable)
- **`is_active`** (Boolean, Default: True, Not Null)
- **`created_at`** (DateTime, Default: UTC Now)
- **`updated_at`** (DateTime, Default: UTC Now, onupdate: UTC Now)

### 2.2 Table: `waste_reports`
Stores citizen-submitted waste complaints, geolocation, status, and municipal metadata.
- **`id`** (Integer, Primary Key, Auto-increment)
- **`report_uuid`** (String(36), Unique, Not Null, Indexed)
- **`resident_id`** (Integer, Foreign Key: `users.id`, Not Null)
- **`title`** (String(150), Not Null)
- **`description`** (Text, Nullable)
- **`waste_type`** (String(50), Default: `'mixed'`, Not Null)
- **`severity`** (Enum: `'low'`, `'medium'`, `'high'`, `'critical'`, Default: `'medium'`, Not Null)
- **`status`** (Enum: `'reported'`, `'verified'`, `'assigned'`, `'in_progress'`, `'collected'`, `'rejected'`, Default: `'reported'`, Not Null, Indexed)
- **`latitude`** (Float, Not Null)
- **`longitude`** (Float, Not Null)
- **`address`** (String(255), Nullable)
- **`landmark`** (String(150), Nullable)
- **`estimated_weight_kg`** (Float, Default: 0.0)
- **`is_duplicate`** (Boolean, Default: False)
- **`original_report_id`** (Integer, Foreign Key: `waste_reports.id`, Nullable)
- **`created_at`** (DateTime, Default: UTC Now, Indexed)
- **`updated_at`** (DateTime, Default: UTC Now)

### 2.3 Table: `vehicles`
Represents municipal garbage collection trucks and electric compactors.
- **`id`** (Integer, Primary Key, Auto-increment)
- **`vehicle_number`** (String(30), Unique, Not Null, Indexed)
- **`vehicle_type`** (String(50), Not Null)
- **`capacity_kg`** (Float, Not Null)
- **`fuel_type`** (String(30), Default: `'diesel'`)
- **`status`** (Enum: `'active'`, `'maintenance'`, `'retired'`, Default: `'active'`, Not Null)
- **`current_latitude`** (Float, Nullable)
- **`current_longitude`** (Float, Nullable)
- **`last_telemetry_at`** (DateTime, Nullable)
- **`created_at`** (DateTime, Default: UTC Now)

### 2.4 Table: `worker_profiles`
Maintains operational details, driver's licenses, and shift tracking for sanitation personnel.
- **`id`** (Integer, Primary Key, Auto-increment)
- **`user_id`** (Integer, Foreign Key: `users.id`, Unique, Not Null)
- **`worker_code`** (String(30), Unique, Not Null, Indexed)
- **`license_number`** (String(50), Nullable)
- **`shift_status`** (Enum: `'on_duty'`, `'off_duty'`, `'on_break'`, Default: `'off_duty'`, Not Null)
- **`assigned_vehicle_id`** (Integer, Foreign Key: `vehicles.id`, Nullable)
- **`current_latitude`** (Float, Nullable)
- **`current_longitude`** (Float, Nullable)
- **`last_active_at`** (DateTime, Nullable)

### 2.5 Table: `waste_media`
Houses image URLs, EXIF metadata, and storage paths for waste incident photos.
- **`id`** (Integer, Primary Key, Auto-increment)
- **`report_id`** (Integer, Foreign Key: `waste_reports.id`, Not Null)
- **`file_path`** (String(255), Not Null)
- **`file_type`** (String(30), Default: `'image/jpeg'`)
- **`image_hash`** (String(64), Nullable, Indexed)
- **`is_primary`** (Boolean, Default: True)
- **`created_at`** (DateTime, Default: UTC Now)

### 2.6 Table: `ai_predictions`
Stores computer vision model inferencing results, predicted classes, and probabilities.
- **`id`** (Integer, Primary Key, Auto-increment)
- **`report_id`** (Integer, Foreign Key: `waste_reports.id`, Not Null)
- **`media_id`** (Integer, Foreign Key: `waste_media.id`, Nullable)
- **`predicted_category`** (String(50), Not Null)
- **`confidence_score`** (Float, Not Null)
- **`model_version`** (String(50), Default: `'mobilenetv2_v1.0'`)
- **`raw_output_json`** (Text, Nullable)
- **`created_at`** (DateTime, Default: UTC Now)

### 2.7 Table: `duplicate_report_matches`
Audit log of duplicate report candidate pairings with perceptual and spatial similarity scores.
- **`id`** (Integer, Primary Key, Auto-increment)
- **`report_id`** (Integer, Foreign Key: `waste_reports.id`, Not Null)
- **`matched_report_id`** (Integer, Foreign Key: `waste_reports.id`, Not Null)
- **`spatial_distance_meters`** (Float, Not Null)
- **`image_similarity_score`** (Float, Not Null)
- **`verdict`** (Enum: `'confirmed_duplicate'`, `'false_positive'`, `'pending_review'`, Default: `'confirmed_duplicate'`)
- **`created_at`** (DateTime, Default: UTC Now)

### 2.8 Table: `collection_tasks`
Discrete work units scheduled for municipal waste collection.
- **`id`** (Integer, Primary Key, Auto-increment)
- **`task_code`** (String(30), Unique, Not Null, Indexed)
- **`report_id`** (Integer, Foreign Key: `waste_reports.id`, Not Null)
- **`priority`** (Enum: `'low'`, `'medium'`, `'high'`, `'urgent'`, Default: `'medium'`, Not Null)
- **`status`** (Enum: `'pending'`, `'assigned'`, `'in_progress'`, `'completed'`, `'cancelled'`, Default: `'pending'`, Not Null, Indexed)
- **`scheduled_date`** (DateTime, Nullable)
- **`completed_at`** (DateTime, Nullable)
- **`notes`** (Text, Nullable)
- **`created_at`** (DateTime, Default: UTC Now)

### 2.9 Table: `report_activities`
Immutable audit log recording lifecycle status changes for citizen reports.
- **`id`** (Integer, Primary Key, Auto-increment)
- **`report_id`** (Integer, Foreign Key: `waste_reports.id`, Not Null)
- **`performed_by_id`** (Integer, Foreign Key: `users.id`, Nullable)
- **`action`** (String(80), Not Null)
- **`from_status`** (String(50), Nullable)
- **`to_status`** (String(50), Nullable)
- **`comments`** (Text, Nullable)
- **`created_at`** (DateTime, Default: UTC Now)

### 2.10 Table: `assignments`
Connects sanitation workers and vehicles to collection tasks.
- **`id`** (Integer, Primary Key, Auto-increment)
- **`task_id`** (Integer, Foreign Key: `collection_tasks.id`, Not Null)
- **`worker_id`** (Integer, Foreign Key: `worker_profiles.id`, Not Null)
- **`vehicle_id`** (Integer, Foreign Key: `vehicles.id`, Nullable)
- **`assigned_by_id`** (Integer, Foreign Key: `users.id`, Not Null)
- **`status`** (Enum: `'active'`, `'completed'`, `'reassigned'`, Default: `'active'`, Not Null)
- **`assigned_at`** (DateTime, Default: UTC Now)
- **`completed_at`** (DateTime, Nullable)

### 2.11 Table: `collection_evidence`
Stores post-collection photographic evidence submitted by sanitation workers via mobile.
- **`id`** (Integer, Primary Key, Auto-increment)
- **`task_id`** (Integer, Foreign Key: `collection_tasks.id`, Not Null)
- **`worker_id`** (Integer, Foreign Key: `worker_profiles.id`, Not Null)
- **`evidence_type`** (Enum: `'after_photo'`, `'weighbridge_slip'`, `'disposal_receipt'`, Default: `'after_photo'`)
- **`file_path`** (String(255), Not Null)
- **`latitude`** (Float, Nullable)
- **`longitude`** (Float, Nullable)
- **`collected_weight_kg`** (Float, Default: 0.0)
- **`notes`** (Text, Nullable)
- **`submitted_at`** (DateTime, Default: UTC Now)

### 2.12 Table: `collection_activities`
Granular timeline of worker actions during collection (e.g. navigation started, arrived, verified).
- **`id`** (Integer, Primary Key, Auto-increment)
- **`task_id`** (Integer, Foreign Key: `collection_tasks.id`, Not Null)
- **`worker_id`** (Integer, Foreign Key: `worker_profiles.id`, Not Null)
- **`action`** (String(80), Not Null)
- **`latitude`** (Float, Nullable)
- **`longitude`** (Float, Nullable)
- **`details`** (Text, Nullable)
- **`created_at`** (DateTime, Default: UTC Now)

### 2.13 Table: `location_history`
High-frequency GPS breadcrumbs collected from Android devices for telematics and route replay.
- **`id`** (Integer, Primary Key, Auto-increment)
- **`worker_id`** (Integer, Foreign Key: `worker_profiles.id`, Not Null)
- **`vehicle_id`** (Integer, Foreign Key: `vehicles.id`, Nullable)
- **`latitude`** (Float, Not Null)
- **`longitude`** (Float, Not Null)
- **`speed_kmh`** (Float, Default: 0.0)
- **`bearing`** (Float, Default: 0.0)
- **`accuracy_meters`** (Float, Default: 0.0)
- **`recorded_at`** (DateTime, Default: UTC Now, Indexed)

### 2.14 Table: `optimized_routes`
Stores collection route header records generated by the TSP / 2-Opt optimization engine.
- **`id`** (Integer, Primary Key, Auto-increment)
- **`route_code`** (String(30), Unique, Not Null, Indexed)
- **`worker_id`** (Integer, Foreign Key: `worker_profiles.id`, Nullable)
- **`vehicle_id`** (Integer, Foreign Key: `vehicles.id`, Nullable)
- **`status`** (Enum: `'draft'`, `'dispatched'`, `'in_progress'`, `'completed'`, Default: `'draft'`, Not Null)
- **`total_distance_km`** (Float, Default: 0.0)
- **`total_duration_minutes`** (Float, Default: 0.0)
- **`algorithm_used`** (String(50), Default: `'nearest_neighbour_2opt'`)
- **`start_latitude`** (Float, Not Null)
- **`start_longitude`** (Float, Not Null)
- **`dispatched_at`** (DateTime, Nullable)
- **`completed_at`** (DateTime, Nullable)
- **`created_at`** (DateTime, Default: UTC Now)

### 2.15 Table: `optimized_route_stops`
Individual collection waypoints sequenced in optimal visiting order.
- **`id`** (Integer, Primary Key, Auto-increment)
- **`route_id`** (Integer, Foreign Key: `optimized_routes.id`, Not Null)
- **`task_id`** (Integer, Foreign Key: `collection_tasks.id`, Not Null)
- **`stop_sequence`** (Integer, Not Null)
- **`estimated_arrival`** (DateTime, Nullable)
- **`actual_arrival`** (DateTime, Nullable)
- **`status`** (Enum: `'pending'`, `'arrived'`, `'skipped'`, `'completed'`, Default: `'pending'`, Not Null)
- **`distance_from_previous_km`** (Float, Default: 0.0)

### 2.16 Table: `qr_codes`
Houses cryptographic HMAC payloads and status tokens generated for collection tasks.
- **`id`** (Integer, Primary Key, Auto-increment)
- **`task_id`** (Integer, Foreign Key: `collection_tasks.id`, Unique, Not Null)
- **`qr_code_token`** (String(255), Unique, Not Null, Indexed)
- **`secret_signature`** (String(128), Not Null)
- **`is_active`** (Boolean, Default: True)
- **`expires_at`** (DateTime, Nullable)
- **`created_at`** (DateTime, Default: UTC Now)

### 2.17 Table: `reward_accounts`
Maintains resident eco-point balances and gamified sustainability tiers.
- **`id`** (Integer, Primary Key, Auto-increment)
- **`resident_id`** (Integer, Foreign Key: `users.id`, Unique, Not Null)
- **`points_balance`** (Integer, Default: 0, Not Null)
- **`lifetime_earned_points`** (Integer, Default: 0, Not Null)
- **`tier_level`** (Enum: `'bronze'`, `'silver'`, `'gold'`, `'platinum'`, Default: `'bronze'`, Not Null)
- **`updated_at`** (DateTime, Default: UTC Now)

### 2.18 Table: `qr_verifications`
Audit trail of QR scan interactions, including GPS coordinates at scan time.
- **`id`** (Integer, Primary Key, Auto-increment)
- **`qr_code_id`** (Integer, Foreign Key: `qr_codes.id`, Not Null)
- **`worker_id`** (Integer, Foreign Key: `worker_profiles.id`, Not Null)
- **`verification_method`** (Enum: `'camera_scan'`, `'manual_code_entry'`, Default: `'camera_scan'`)
- **`scan_latitude`** (Float, Nullable)
- **`scan_longitude`** (Float, Nullable)
- **`verified_at`** (DateTime, Default: UTC Now)

### 2.19 Table: `reward_transactions`
Double-entry ledger of all resident reward credit and debit transactions.
- **`id`** (Integer, Primary Key, Auto-increment)
- **`account_id`** (Integer, Foreign Key: `reward_accounts.id`, Not Null)
- **`task_id`** (Integer, Foreign Key: `collection_tasks.id`, Nullable)
- **`transaction_type`** (Enum: `'credit'`, `'debit'`, Not Null)
- **`points`** (Integer, Not Null)
- **`reason`** (String(150), Not Null)
- **`created_at`** (DateTime, Default: UTC Now)

### 2.20 Table: `notifications`
Stores persistent in-app notifications for web and mobile clients.
- **`id`** (Integer, Primary Key, Auto-increment)
- **`recipient_id`** (Integer, Foreign Key: `users.id`, Not Null, Indexed)
- **`title`** (String(150), Not Null)
- **`message`** (Text, Not Null)
- **`notification_type`** (String(50), Default: `'general'`, Not Null)
- **`is_read`** (Boolean, Default: False, Not Null, Indexed)
- **`data_json`** (Text, Nullable)
- **`created_at`** (DateTime, Default: UTC Now)

### 2.21 Table: `alembic_version`
Standard Alembic migration tracking table.
- **`version_num`** (String(32), Primary Key)

---

## 3. Alembic Migration History & Schema Alignment

The database schema evolution has been tracked across 7 sequential migrations:

| Revision ID | Down Revision | Description / Applied Scope |
| :--- | :--- | :--- |
| `20261104_01` | *None* | Baseline schema: `users`, `waste_reports`, `vehicles`, `worker_profiles`, `waste_media`. |
| `20261109_02` | `20261104_01` | Added AI classification & duplicates: `ai_predictions`, `duplicate_report_matches`. |
| `20261109_03` | `20261109_02` | Added collection dispatch & tasks: `collection_tasks`, `assignments`, `report_activities`. |
| `20261109_04` | `20261109_03` | Added worker collection evidence: `collection_evidence`, `collection_activities`. |
| `20261109_05` | `20261109_04` | Added GPS fleet tracking & telematics: `location_history`. |
| `20261109_06` | `20261109_05` | Added intelligent route optimization: `optimized_routes`, `optimized_route_stops`. |
| `20261109_07` | `20261109_06` | Added QR verification, rewards, & notifications: `qr_codes`, `reward_accounts`, `qr_verifications`, `reward_transactions`, `notifications`. |

> **Audit Finding (Phase 11):** The active SQLite database (`ecotrace.db`) already contains all 21 tables and matching columns corresponding to `20261109_07`. The `alembic_version` pointer was established during early bootstrap. A safe `flask db stamp head` can synchronize the migration metadata pointer without data modification upon administrator confirmation.

---

## 4. Production Deployment Guidelines (MySQL 8.0+)

To deploy EcoTrace in a production environment backed by MySQL:

1. **Install MySQL Server & Driver:**
   ```bash
   pip install pymysql cryptography
   ```
2. **Configure Database Connection String in `.env`:**
   ```ini
   DATABASE_URL=mysql+pymysql://ecotrace_admin:Secr3tP@ss!@localhost:3306/ecotrace_db?charset=utf8mb4
   ```
3. **Execute Migrations Against Production MySQL:**
   ```bash
   flask db upgrade
   ```
4. **Seed Baseline Accounts:**
   ```bash
   python -m app.utils.seed_db
   ```

