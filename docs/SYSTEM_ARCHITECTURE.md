# EcoTrace – System Architecture Specification

> **Course:** TYCS Semester 6 Major Project – University of Mumbai  
> **System:** EcoTrace (AI-Powered Smart Waste Management & Recycling Network)

---

## 1. High-Level Architectural Overview

EcoTrace is designed around a modern, decoupled **3-Tier Client-Server Architecture** augmented with an asynchronous real-time event pipeline and a dedicated background AI/geospatial analytics subsystem.

```
+-----------------------------------------------------------------------------------+
|                                PRESENTATION TIER                                  |
|                                                                                   |
|  +-------------------------------------+   +------------------------------------+ |
|  |     Citizen & Admin Web Portal      |   |        Worker Mobile Client        | |
|  |           (React + Vite)            |   |     (Kotlin + Jetpack Compose)     | |
|  |  - Dashboard & Analytics            |   |  - Task Navigation                 | |
|  |  - Report Filing & Live Map         |   |  - GPS Foreground Service          | |
|  |  - Route Dispatch & Management      |   |  - CameraX & QR Scanner            | |
|  +------------------+------------------+   +-----------------+------------------+ |
+---------------------|----------------------------------------|--------------------+
                      | HTTPS / REST                           | HTTPS / REST
                      | WSS (WebSockets)                       | WSS (WebSockets)
+---------------------v----------------------------------------v--------------------+
|                                 APPLICATION TIER                                  |
|                                                                                   |
|  +------------------------------------------------------------------------------+ |
|  |                    Python Flask Application Server Engine                    | |
|  |                                                                              | |
|  |  [Flask Blueprints / RESTful Controllers]                                    | |
|  |   - Auth & RBAC          - Tasks & Evidence      - QR & Rewards              | |
|  |   - Waste Reports        - Live GPS Tracking     - Predictive Hotspots       | |
|  |   - Vehicles & Workers   - Route Optimization    - Notifications             | |
|  |                                                                              | |
|  |  [Real-Time Event Engine]                                                     | |
|  |   - Flask-SocketIO (Worker GPS Broadcast, Alert Rooms, Dispatches)           | |
|  |                                                                              | |
|  |  [Core Domain Engines & Services]                                            | |
|  |   - AI Waste Classifier (MobileNetV2 / Heuristic)                            | |
|  |   - Duplicate Detection Engine (dHash / pHash + Haversine Geo-Clustering)    | |
|  |   - Route Optimization Engine (TSP Nearest Neighbour + 2-Opt Local Search)    | |
|  |   - Cryptographic QR Signer (HMAC-SHA256 Token Verification)                 | |
|  |   - Predictive Accumulation Modeler (Temporal Waste Density Analysis)         | |
|  +--------------------------------------+---------------------------------------+ |
+-----------------------------------------|-----------------------------------------+
                                          | SQLAlchemy ORM 2.0
+-----------------------------------------v-----------------------------------------+
|                                    DATA TIER                                      |
|                                                                                   |
|  +------------------------------------------------------------------------------+ |
|  |                   Relational Database (SQLite / MySQL 8.0)                   | |
|  |                                                                              | |
|  |   - 21 Normalized Relational Tables (Users, Reports, Tasks, Routes, etc.)     | |
|  |   - Alembic Migration Management (Revisions 20261104_01 to 20261109_07)      | |
|  |   - Persistent File Storage (Waste Photos, Evidence Photos, QR Tokens)       | |
|  +------------------------------------------------------------------------------+ |
+-----------------------------------------------------------------------------------+
```

---

## 2. Backend Architecture (Python Flask REST + WebSockets)

### 2.1 Modular Blueprint Structure
The backend implements the Application Factory Pattern (`create_app()`) to facilitate testing, environment switching, and component decoupling:
- **`app/routes/auth_routes.py`**: Authentication, registration, JWT generation, and token refresh.
- **`app/routes/report_routes.py`**: Resident report intake, multi-part photo uploads, and lifecycle transitions.
- **`app/routes/ai_routes.py`**: Automated waste classification and duplicate report detection endpoints.
- **`app/routes/admin_routes.py`**: Fleet health, municipal KPIs, user management, and collection dispatches.
- **`app/routes/worker_routes.py`**: Worker profiles, shift status, and task rosters.
- **`app/routes/task_routes.py`**: Granular collection task states (`pending`, `in_progress`, `collected`, `cancelled`).
- **`app/routes/evidence_routes.py`**: Before/After photographic evidence ingestion and verification.
- **`app/routes/tracking_routes.py`**: Telematics ingestion, historical breadcrumbs, and live GPS positions.
- **`app/routes/route_routes.py`**: Automated TSP route generation, stop sequencing, and manual overrides.
- **`app/routes/qr_routes.py`**: Cryptographic QR code generation and scan verification.
- **`app/routes/reward_routes.py`**: Resident reward accounts, point redemption, and transaction history.
- **`app/routes/analytics_routes.py`**: Aggregated municipal metrics, waste distribution, and geospatial heatmaps.
- **`app/routes/notification_routes.py`**: Real-time and persistent notification delivery.

### 2.2 Asynchronous Real-Time Pipeline
Real-time capabilities are driven by **Flask-SocketIO**. The system uses a room-based multiplexing architecture:
- **`fleet_monitoring` Room:** Subscribed by admin web dashboards to receive streaming worker GPS coordinates (`location_update` events).
- **`worker_{id}` Rooms:** Direct push channel to individual Android worker devices for instant dispatch notices and route changes.
- **`user_{id}` Rooms:** Resident-specific notifications for collection confirmation and reward credits.

---

## 3. Web Frontend Architecture (React + Vite)

### 3.1 Technology Stack & State Architecture
- **Build Engine:** Vite 5.x for sub-second hot-module replacement and optimized tree-shaken production bundles.
- **UI Framework:** React 18 using functional components and hooks (`useState`, `useEffect`, `useCallback`, `useMemo`).
- **State Management:** Layered Context API (`AuthContext`, `NotificationContext`) combined with localized component state to maintain high rendering efficiency without Redux overhead.
- **Navigation:** React Router v6 with declarative `ProtectedRoute` components guarding admin and citizen paths based on JWT token roles.

### 3.2 Visual & Geospatial Components
- **Geospatial Mapping:** React-Leaflet with OpenStreetMap tile integration, custom vehicle SVG markers, animated polyline routes, and dynamic coordinate clustering.
- **Data Visualizations:** Recharts powering interactive Bar Charts (monthly waste volume), Doughnut Charts (waste classification ratios), and Line Charts (worker performance metrics).

---

## 4. Mobile Architecture (Kotlin + Jetpack Compose)

The native Android worker application (`EcoTraceApp`) is developed strictly adhering to **Google's Modern Android Architecture (MVVM)** guidelines.

### 4.1 Architecture Layers
1. **Presentation Layer (Jetpack Compose UI):** Declarative, reactive UI written entirely in Kotlin without legacy XML layouts. Screens include `LoginScreen`, `TaskListScreen`, `TaskDetailScreen`, `RouteNavigationScreen`, `QRScannerScreen`, `EvidenceCaptureScreen`, and `NotificationScreen`.
2. **ViewModel Layer:** Holds UI state in `StateFlow` and handles business logic, ensuring UI state survives configuration changes. ViewModels include `AuthViewModel`, `WorkerViewModel`, `TrackingViewModel`, and `RouteViewModel`.
3. **Domain & Repository Layer:** Mediates between local memory caches, SQLite/Room, and remote network endpoints.
4. **Data Layer (Retrofit + OkHttp):** Configured with custom interceptors that automatically append JWT `Bearer` headers to outbound HTTP calls and intercept 401 Unauthorized errors for re-authentication.

### 4.2 Foreground GPS Tracking Service
- **Service Name:** `LocationTrackingService`
- **Mechanism:** Implemented as an Android **Foreground Service** with a persistent notification channel to prevent OS-level background throttling.
- **Location Provider:** Google Play Services `FusedLocationProviderClient` configured with `PRIORITY_HIGH_ACCURACY`, a 5-second polling interval, and a 2.5-second fastest interval.
- **Battery Optimization:** Dynamically reduces polling frequency when vehicle speed drops below 1 km/h for more than 3 minutes.

---

## 5. AI, Machine Learning & Geospatial Routing Pipeline

### 5.1 Waste Image Classification Subsystem
- **Model Architecture:** Lightweight Convolutional Neural Network / MobileNetV2 feature extractor tuned for mobile and low-latency server inferencing.
- **Classes:** 5 standard municipal categories:
  1. *Organic / Wet Waste* (Food scraps, yard trimmings)
  2. *Recyclable Plastics* (Bottles, containers, packaging)
  3. *Paper & Cardboard* (Cartons, newspapers)
  4. *Metal & Glass* (Tins, beverage cans, glassware)
  5. *Hazardous / E-Waste* (Batteries, electronics, chemicals)
- **Fallback Heuristics:** In environments where deep learning weights are unmounted, a computer vision color/texture heuristic classifier generates probabilistic class labels and confidence metrics (`0.0` - `1.0`).

### 5.2 Duplicate Report Detection Engine
To eliminate redundant municipal dispatching, submitted reports are evaluated across two dimensions:
1. **Geospatial Proximity:** Haversine distance formula:
   $$d = 2R \arcsin\left(\sqrt{\sin^2\left(\frac{\Delta \phi}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\Delta \lambda}{2}\right)}\right)$$
   Reports within a 100-meter threshold ($d \le 0.1\text{ km}$) are flagged for visual comparison.
2. **Perceptual Image Hashing:** Difference Hash (dHash) and Perceptual Hash (pHash) algorithms compute 64-bit image fingerprints. A Hamming distance $\le 10$ between uploaded images confirms a visual duplicate.

### 5.3 Combinatorial Route Optimization (TSP Solver)
Collection route sequencing is modeled as an asymmetric Traveling Salesperson Problem:
1. **Distance Matrix Formulation:** Inter-stop distance and transit duration matrices are calculated via OSRM (Open Source Routing Machine) API or computed via Haversine distance matrices when offline.
2. **Nearest Neighbour Initialization:** Constructs a greedy baseline path connecting all pending collection stops starting from the municipal depot.
3. **2-Opt Local Search Improvement:** Iteratively untangles crossing edges by reversing route segments $(i, k)$ whenever the total travel distance is reduced:
   $$\Delta D = (d(v_i, v_k) + d(v_{i+1}, v_{k+1})) - (d(v_i, v_{i+1}) + d(v_k, v_{k+1})) < 0$$
   The iteration terminates when no 2-opt swap achieves further reduction, yielding an optimal collection itinerary.

---

## 6. Cryptographic Security & RBAC Model

### 6.1 Authentication & Token Mechanics
- **Password Protection:** PBKDF2 with SHA-256 password hashing (Werkzeug security).
- **Session Tokens:** Stateless JSON Web Tokens (JWT) signed with HMAC-SHA256 containing user ID, role claim, and timestamp.
- **RBAC Decorators:** Python decorators `@jwt_required()` and `@role_required(['admin', 'worker', 'resident'])` enforce strict endpoint isolation.

### 6.2 Cryptographic QR Code Verification
To eliminate fraud in waste collection:
- Each collection task possesses an encrypted QR payload:
  $$\text{Payload} = \text{Base64}\left(\text{TaskID} \parallel \text{Timestamp} \parallel \text{HMAC-SHA256}(\text{Secret}, \text{TaskID} + \text{Timestamp})\right)$$
- When the worker scans the QR code at the resident's premises, the server recalculates the signature using the server-side secret key.
- A match confirms physical presence, transitions the task to `verified`, and automatically releases points to the resident's reward ledger.

