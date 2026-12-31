# EcoTrace – Detailed Module Specification

> **Course:** TYCS Semester 6 Major Project – University of Mumbai  
> **System:** EcoTrace (AI-Powered Smart Waste Management & Recycling Network)

---

## 1. Module 1: Authentication & Role-Based Access Control (RBAC)

- **Components:** `backend/app/routes/auth_routes.py`, `backend/app/models/user.py`, `backend/app/utils/auth_helpers.py`, `web/src/context/AuthContext.jsx`, `android/EcoTraceApp/.../AuthViewModel.kt`.
- **Functionality:** Provides secure registration, credential verification, cryptographic JWT issuance, and role enforcement.
- **Security Protocols:**
  - Password Hashing: PBKDF2 with HMAC-SHA256 and per-user salt.
  - Token Structure: HMAC-SHA256 signed JWTs containing subject identifier (`sub`), issued-at (`iat`), expiration (`exp`), and custom claim `role` (`'admin'`, `'worker'`, `'resident'`).
  - Endpoint Protection: `@jwt_required()` coupled with `@role_required(['admin'])` decorators rejecting unauthorized access with HTTP 403 Forbidden.

---

## 2. Module 2: Citizen Waste Reporting & Media Ingestion

- **Components:** `backend/app/routes/report_routes.py`, `backend/app/models/waste_report.py`, `backend/app/models/waste_media.py`, `web/src/pages/ReportWaste.jsx`.
- **Functionality:** Enables residents to file municipal waste complaints with geocoded coordinates, category hints, severity, and photo uploads.
- **Workflow:**
  1. Citizen captures a photo via browser or mobile camera.
  2. Frontend retrieves high-accuracy GPS coordinates via HTML5 Geolocation API.
  3. Payload submitted via `multipart/form-data` to `/api/reports`.
  4. Backend generates a unique RFC-4122 UUID, sanitizes the image filename, saves it to persistent storage, and dispatches the image to the AI classification pipeline.

---

## 3. Module 3: AI Classification & Duplicate Report Detection

- **Components:** `backend/app/services/ai_classifier.py`, `backend/app/services/duplicate_detector.py`, `backend/app/routes/ai_routes.py`.
- **Functionality:** Eliminates manual triaging and duplicate dispatches through automated computer vision inferencing.
- **AI Classification Engine:**
  - Employs MobileNetV2 architecture with soft-voting classification across 5 categories: Organic, Recyclable Plastics, Metal & Glass, Paper/Cardboard, and Hazardous/E-Waste.
  - Returns classification label with confidence score ($0.0 \le c \le 1.0$).
- **Duplicate Detection Algorithm:**
  - Step 1: Filters historical active reports within a 100-meter radius using the Haversine formula.
  - Step 2: Computes 64-bit Difference Hash (dHash) on candidate images.
  - Step 3: Flags report as duplicate if Hamming distance $\le 10$, auto-linking it to the parent report without scheduling duplicate collection tasks.

---

## 4. Module 4: Administrative Command Center & Telematics

- **Components:** `web/src/pages/AdminDashboard.jsx`, `backend/app/routes/admin_routes.py`, `web/src/components/MetricCard.jsx`.
- **Functionality:** Provides municipal supervisors with macro and micro visibility into city-wide waste operations.
- **Key Metrics Displayed:**
  - Active fleet count and driver status.
  - Pending vs. Collected waste tonnage.
  - Recycling diversion rate percentage.
  - Real-time interactive map showing vehicle locations, active routes, and unassigned collection tasks.

---

## 5. Module 5: Fleet & Worker Shift Management

- **Components:** `backend/app/routes/worker_routes.py`, `backend/app/routes/vehicle_routes.py`, `backend/app/models/vehicle.py`, `backend/app/models/worker_profile.py`.
- **Functionality:** Manages vehicle assets (capacity, fuel type, maintenance status) and worker shifts (`on_duty`, `off_duty`, `on_break`).
- **Safety Checks:** Prevents assigning trucks exceeding gross vehicle weight ratings (GVWR) or dispatching workers whose shifts are completed.

---

## 6. Module 6: Collection Task Dispatch & Photographic Evidence

- **Components:** `backend/app/routes/task_routes.py`, `backend/app/routes/evidence_routes.py`, `android/EcoTraceApp/.../EvidenceCaptureScreen.kt`.
- **Functionality:** Manages task lifecycle transitions (`pending` $\rightarrow$ `assigned` $\rightarrow$ `in_progress` $\rightarrow$ `completed`).
- **Collection Evidence:** Sanitation workers must upload post-collection "after" photographs and record disposal weights. CameraX ensures photos cannot be spoofed from device gallery storage.

---

## 7. Module 7: Live GPS Telematics & Breadcrumb Tracking

- **Components:** `backend/app/routes/tracking_routes.py`, `backend/app/models/location_history.py`, `android/EcoTraceApp/.../LocationTrackingService.kt`, `web/src/pages/LiveTracking.jsx`.
- **Functionality:** Ingests live telemetry from worker Android phones at 5-second intervals and broadcasts positions via Flask-SocketIO.
- **Features:**
  - Android Foreground Service with continuous notification prevents Android OS task killer termination.
  - Admin web map dynamically renders moving truck icons with bearing orientation.
  - Historical breadcrumb trail player allows supervisors to review previous shifts.

---

## 8. Module 8: Intelligent Collection Route Optimization (TSP)

- **Components:** `backend/app/services/route_optimizer.py`, `backend/app/routes/route_routes.py`, `web/src/pages/RouteOptimization.jsx`, `android/EcoTraceApp/.../RouteNavigationScreen.kt`.
- **Functionality:** Computes the most fuel-efficient sequence for servicing pending waste collection points.
- **Algorithm Implementation:**
  - Computes symmetric distance matrix between the depot and all task coordinates using OSRM road network distances (or Haversine fallback).
  - Generates initial route via Nearest Neighbour heuristic.
  - Applies 2-Opt local search iterative edge-swapping until no further mileage reduction is obtained.
  - Dispatches ordered itinerary directly to worker's mobile device with turn-by-turn map polylines.

---

## 9. Module 9: Cryptographic QR Code Verification

- **Components:** `backend/app/routes/qr_routes.py`, `backend/app/models/qr_code.py`, `android/EcoTraceApp/.../QRScannerScreen.kt`.
- **Functionality:** Enforces physical presence at collection sites to prevent fraudulent completion logs.
- **Verification Mechanics:**
  - Task creation triggers generation of an HMAC-SHA256 signature combining Task ID, creation timestamp, and server master secret.
  - Android app scans resident's displayed QR code using ZXing mobile camera scanner.
  - Backend re-computes signature; on verification, marks task completed and triggers reward point release.

---

## 10. Module 10: Resident Reward & Eco-Point Ledger

- **Components:** `backend/app/routes/reward_routes.py`, `backend/app/models/reward_account.py`, `backend/app/models/reward_transaction.py`, `web/src/pages/Rewards.jsx`.
- **Functionality:** Gamified civic incentive system rewarding citizens for active waste segregation and verified pickups.
- **Double-Entry Ledger:**
  - Immutable transaction log records points credit (`+50 points` per verified collection) and debits (voucher redemption).
  - Automated tier evaluation: Bronze ($0-199$), Silver ($200-499$), Gold ($500-999$), Platinum ($1000+$).

---

## 11. Module 11: Municipal Analytics & Heatmaps

- **Components:** `backend/app/services/analytics_service.py`, `backend/app/routes/analytics_routes.py`, `web/src/pages/Analytics.jsx`.
- **Functionality:** Visualizes spatial density and temporal patterns of waste generation across urban wards.
- **Analytics Visuals:**
  - Leaflet Heatmap Layer rendering high-density waste clusters.
  - Recharts categorical volume breakdowns and worker collection efficiency metrics.

---

## 12. Module 12: Predictive Waste Hotspot Modeling

- **Components:** `backend/app/services/hotspot_predictor.py`, `backend/app/routes/hotspot_routes.py`.
- **Functionality:** Predicts future overflowing dumpsters 48 to 72 hours in advance using historical collection frequency and spatial density.
- **Classification Risk Bands:**
  - Low Risk ($< 30\%$ probability of overflow in 48h).
  - Medium Risk ($30-70\%$).
  - High / Critical Risk ($> 70\%$) triggering automated dispatch alerts to supervisors.

---

## 13. Module 13: Push & In-App Notification Engine

- **Components:** `backend/app/routes/notification_routes.py`, `backend/app/models/notification.py`, `web/src/context/NotificationContext.jsx`, `android/EcoTraceApp/.../NotificationScreen.kt`.
- **Functionality:** Multi-channel alerting keeping citizens, administrators, and sanitation workers updated on operational events.
- **Event Triggers:** Report status updates, route dispatches, QR collection verifications, reward credits, and critical hotspot alerts.

