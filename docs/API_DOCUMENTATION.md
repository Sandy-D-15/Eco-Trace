# EcoTrace – REST API Catalog & Integration Specification

> **Course:** TYCS Semester 6 Major Project – University of Mumbai  
> **System:** EcoTrace (AI-Powered Smart Waste Management & Recycling Network)  
> **Base URL:** `http://localhost:5000/api`  
> **Authorization Header:** `Authorization: Bearer <JWT_ACCESS_TOKEN>`

---

## 1. Authentication Endpoints (`/api/auth`)

### 1.1 Register New Resident
- **Method:** `POST`
- **URL:** `/api/auth/register`
- **Auth Required:** No
- **Request Body:**
  ```json
  {
    "username": "citizen_john",
    "email": "john@example.com",
    "password": "<password>",
    "first_name": "John",
    "last_name": "Doe",
    "phone": "+919876543210",
    "address": "Bandra West, Mumbai"
  }
  ```
- **Response (201 Created):**
  ```json
  {
    "success": true,
    "message": "User registered successfully",
    "user": {
      "id": 4,
      "username": "citizen_john",
      "email": "john@example.com",
      "role": "resident"
    }
  }
  ```

### 1.2 User Login
- **Method:** `POST`
- **URL:** `/api/auth/login`
- **Auth Required:** No
- **Request Body:**
  ```json
  {
    "username_or_email": "admin",
    "password": "<password>"
  }
  ```
- **Response (200 OK):**
  ```json
  {
    "success": true,
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "user": {
      "id": 1,
      "username": "admin",
      "email": "admin@ecotrace.org",
      "role": "admin"
    }
  }
  ```

### 1.3 Get Current User Profile
- **Method:** `GET`
- **URL:** `/api/auth/me`
- **Auth Required:** Yes (Any Role)
- **Response (200 OK):**
  ```json
  {
    "id": 1,
    "username": "admin",
    "email": "admin@ecotrace.org",
    "role": "admin",
    "first_name": "System",
    "last_name": "Administrator"
  }
  ```

---

## 2. Waste Report Endpoints (`/api/reports`)

### 2.1 Submit Waste Report
- **Method:** `POST`
- **URL:** `/api/reports`
- **Auth Required:** Yes (`resident`, `admin`)
- **Content-Type:** `multipart/form-data`
- **Form Fields:**
  - `title`: String (Required)
  - `description`: String (Optional)
  - `latitude`: Float (Required)
  - `longitude`: Float (Required)
  - `waste_type`: String (Optional, e.g. "plastic")
  - `severity`: String ("low", "medium", "high", "critical")
  - `address`: String (Optional)
  - `image`: Binary File (Optional JPEG/PNG)
- **Response (201 Created):**
  ```json
  {
    "success": true,
    "message": "Report submitted successfully",
    "report": {
      "id": 12,
      "report_uuid": "550e8400-e29b-41d4-a716-446655440000",
      "title": "Overflowing dumpster near station",
      "status": "reported",
      "latitude": 19.0596,
      "longitude": 72.8295,
      "ai_prediction": {
        "category": "plastic",
        "confidence": 0.92
      },
      "is_duplicate": false
    }
  }
  ```

### 2.2 List Waste Reports
- **Method:** `GET`
- **URL:** `/api/reports?status=reported&page=1&limit=20`
- **Auth Required:** Yes (Admin: all reports; Resident: own reports)
- **Response (200 OK):**
  ```json
  {
    "reports": [
      {
        "id": 12,
        "title": "Overflowing dumpster near station",
        "waste_type": "plastic",
        "status": "reported",
        "latitude": 19.0596,
        "longitude": 72.8295,
        "created_at": "2026-11-09T10:00:00Z"
      }
    ],
    "total": 1,
    "page": 1,
    "pages": 1
  }
  ```

### 2.3 Get Report Details
- **Method:** `GET`
- **URL:** `/api/reports/<int:id>`
- **Auth Required:** Yes

---

## 3. AI Classification & Duplicate Detection (`/api/ai`)

### 3.1 Classify Waste Image
- **Method:** `POST`
- **URL:** `/api/ai/classify`
- **Auth Required:** Yes
- **Content-Type:** `multipart/form-data`
- **Form Fields:** `image` (Binary)
- **Response (200 OK):**
  ```json
  {
    "success": true,
    "category": "recyclable_plastic",
    "confidence": 0.94,
    "model": "mobilenetv2_v1.0",
    "breakdown": {
      "organic": 0.02,
      "recyclable_plastic": 0.94,
      "metal": 0.01,
      "paper": 0.02,
      "hazardous": 0.01
    }
  }
  ```

### 3.2 Check Duplicate Reports
- **Method:** `POST`
- **URL:** `/api/ai/check-duplicate`
- **Auth Required:** Yes
- **Request Body:**
  ```json
  {
    "latitude": 19.0596,
    "longitude": 72.8295,
    "image_hash": "a4f8c2b1e3d4c5b6",
    "radius_meters": 100
  }
  ```
- **Response (200 OK):**
  ```json
  {
    "is_duplicate": true,
    "matched_report_id": 10,
    "distance_meters": 42.5,
    "similarity_score": 0.89
  }
  ```

---

## 4. Fleet & Vehicle Endpoints (`/api/vehicles`)

### 4.1 List All Vehicles
- **Method:** `GET`
- **URL:** `/api/vehicles`
- **Auth Required:** Yes (`admin`)
- **Response (200 OK):**
  ```json
  [
    {
      "id": 1,
      "vehicle_number": "MH-01-ET-2026",
      "vehicle_type": "Compactor Truck",
      "capacity_kg": 5000.0,
      "status": "active",
      "current_latitude": 19.0760,
      "current_longitude": 72.8777
    }
  ]
  ```

### 4.2 Register Vehicle
- **Method:** `POST`
- **URL:** `/api/vehicles`
- **Auth Required:** Yes (`admin`)

---

## 5. Worker & Assignment Endpoints (`/api/workers`, `/api/assignments`)

### 5.1 List Workers
- **Method:** `GET`
- **URL:** `/api/workers`
- **Auth Required:** Yes (`admin`)

### 5.2 Get Worker Profile & Shift Status
- **Method:** `GET`
- **URL:** `/api/workers/me`
- **Auth Required:** Yes (`worker`)
- **Response (200 OK):**
  ```json
  {
    "worker_id": 1,
    "worker_code": "WRK-001",
    "shift_status": "on_duty",
    "assigned_vehicle": {
      "id": 1,
      "vehicle_number": "MH-01-ET-2026"
    }
  }
  ```

### 5.3 Dispatch Collection Assignment
- **Method:** `POST`
- **URL:** `/api/assignments`
- **Auth Required:** Yes (`admin`)
- **Request Body:**
  ```json
  {
    "task_id": 5,
    "worker_id": 1,
    "vehicle_id": 1
  }
  ```

---

## 6. Collection Tasks & Evidence Endpoints (`/api/tasks`, `/api/evidence`)

### 6.1 List Assigned Tasks for Current Worker
- **Method:** `GET`
- **URL:** `/api/tasks/my-tasks`
- **Auth Required:** Yes (`worker`)
- **Response (200 OK):**
  ```json
  [
    {
      "task_id": 5,
      "task_code": "TSK-2026-0005",
      "status": "assigned",
      "priority": "high",
      "report": {
        "title": "Dumpster overflow",
        "latitude": 19.0596,
        "longitude": 72.8295,
        "address": "Bandra Station East"
      }
    }
  ]
  ```

### 6.2 Submit Collection Evidence Photo
- **Method:** `POST`
- **URL:** `/api/evidence/upload`
- **Auth Required:** Yes (`worker`)
- **Content-Type:** `multipart/form-data`
- **Form Fields:** `task_id`, `evidence_type` ("after_photo"), `latitude`, `longitude`, `weight_kg`, `image` (Binary)

---

## 7. GPS Tracking & Telematics (`/api/tracking`)

### 7.1 Record Worker GPS Breadcrumb
- **Method:** `POST`
- **URL:** `/api/tracking/location`
- **Auth Required:** Yes (`worker`)
- **Request Body:**
  ```json
  {
    "latitude": 19.0601,
    "longitude": 72.8310,
    "speed_kmh": 22.4,
    "bearing": 185.0,
    "accuracy_meters": 4.5
  }
  ```
- **Response (200 OK):**
  ```json
  {
    "success": true,
    "message": "Location updated"
  }
  ```

### 7.2 Get Live Fleet Positions
- **Method:** `GET`
- **URL:** `/api/tracking/fleet`
- **Auth Required:** Yes (`admin`)

### 7.3 Get Historical Breadcrumb Trail
- **Method:** `GET`
- **URL:** `/api/tracking/history/<int:worker_id>?start=2026-11-09T00:00:00Z`
- **Auth Required:** Yes (`admin`)

---

## 8. Route Optimization Endpoints (`/api/routes`)

### 8.1 Generate Optimized Route
- **Method:** `POST`
- **URL:** `/api/routes/optimize`
- **Auth Required:** Yes (`admin`)
- **Request Body:**
  ```json
  {
    "worker_id": 1,
    "vehicle_id": 1,
    "start_lat": 19.0760,
    "start_lng": 72.8777,
    "task_ids": [5, 6, 7, 8]
  }
  ```
- **Response (200 OK):**
  ```json
  {
    "success": true,
    "route_code": "RT-2026-001",
    "total_distance_km": 14.8,
    "total_duration_minutes": 48.0,
    "algorithm": "nearest_neighbour_2opt",
    "stops": [
      { "sequence": 1, "task_id": 6, "distance_km": 3.2 },
      { "sequence": 2, "task_id": 5, "distance_km": 4.1 },
      { "sequence": 3, "task_id": 8, "distance_km": 2.9 },
      { "sequence": 4, "task_id": 7, "distance_km": 4.6 }
    ]
  }
  ```

---

## 9. QR Verification & Cryptographic Tokens (`/api/qr`)

### 9.1 Generate Resident QR Token
- **Method:** `GET`
- **URL:** `/api/qr/generate/<int:task_id>`
- **Auth Required:** Yes (`resident`, `admin`)
- **Response (200 OK):**
  ```json
  {
    "task_id": 5,
    "qr_token": "ETQR-5-1731174000-8f92a1...",
    "qr_image_url": "/api/qr/image/ETQR-5-1731174000-8f92a1..."
  }
  ```

### 9.2 Verify Scanned QR Code
- **Method:** `POST`
- **URL:** `/api/qr/verify`
- **Auth Required:** Yes (`worker`)
- **Request Body:**
  ```json
  {
    "task_id": 5,
    "qr_token": "ETQR-5-1731174000-8f92a1...",
    "scan_lat": 19.0596,
    "scan_lng": 72.8295,
    "method": "camera_scan"
  }
  ```
- **Response (200 OK):**
  ```json
  {
    "verified": true,
    "message": "QR verification successful. Task marked collected.",
    "reward_points_awarded": 50
  }
  ```

---

## 10. Reward & Transaction Endpoints (`/api/rewards`)

### 10.1 Get Resident Reward Account
- **Method:** `GET`
- **URL:** `/api/rewards/account`
- **Auth Required:** Yes (`resident`)
- **Response (200 OK):**
  ```json
  {
    "points_balance": 350,
    "lifetime_earned": 500,
    "tier_level": "silver",
    "recent_transactions": [
      {
        "id": 1,
        "points": 50,
        "type": "credit",
        "reason": "Waste collection verification for TSK-2026-0005",
        "created_at": "2026-11-09T11:00:00Z"
      }
    ]
  }
  ```

---

## 11. Predictive Hotspots & Analytics (`/api/analytics`, `/api/hotspots`)

### 11.1 Municipal Summary Analytics
- **Method:** `GET`
- **URL:** `/api/analytics/summary`
- **Auth Required:** Yes (`admin`)
- **Response (200 OK):**
  ```json
  {
    "total_reports": 142,
    "pending_reports": 18,
    "collected_reports": 124,
    "total_weight_kg": 4820.5,
    "active_workers": 6,
    "active_vehicles": 4,
    "recycling_efficiency_pct": 82.4
  }
  ```

### 11.2 Waste Accumulation Hotspots
- **Method:** `GET`
- **URL:** `/api/hotspots/predict?days_ahead=3`
- **Auth Required:** Yes (`admin`)
- **Response (200 OK):**
  ```json
  {
    "hotspots": [
      {
        "cluster_id": 1,
        "center_lat": 19.0596,
        "center_lng": 72.8295,
        "predicted_overflow_risk": "critical",
        "estimated_weight_kg": 850.0,
        "recommended_pickup_window": "2026-11-10 08:00 - 11:00"
      }
    ]
  }
  ```

---

## 12. In-App Notifications (`/api/notifications`)

### 12.1 List User Notifications
- **Method:** `GET`
- **URL:** `/api/notifications?unread_only=false`
- **Auth Required:** Yes (Any Role)
- **Response (200 OK):**
  ```json
  [
    {
      "id": 1,
      "title": "Reward Credited!",
      "message": "You earned 50 Eco-Points for verified collection.",
      "is_read": false,
      "created_at": "2026-11-09T11:05:00Z"
    }
  ]
  ```

### 12.2 Mark Notification as Read
- **Method:** `PUT`
- **URL:** `/api/notifications/<int:id>/read`
- **Auth Required:** Yes
- **Response (200 OK):**
  ```json
  {
    "success": true,
    "message": "Notification marked as read"
  }
  ```

