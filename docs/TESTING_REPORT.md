# EcoTrace – Comprehensive System Testing & Verification Report

> **Course:** TYCS Semester 6 Major Project – University of Mumbai  
> **System:** EcoTrace (AI-Powered Smart Waste Management & Recycling Network)  
> **Evaluation Date:** November 2026

---

## 1. Quality Assurance Strategy & Test Matrix

EcoTrace underwent rigorous verification across four testing tiers:
1. **Backend Automated Unit & Integration Testing:** Pytest test harness exercising all API blueprints, database models, algorithms, and authentication boundaries.
2. **Web Frontend Production Verification:** Vite compilation, TypeScript/JSX linting, bundle minimization, and responsive viewport validation.
3. **Android Native Mobile Verification:** Kotlin compilation, Gradle 8.7 assemble verification, Compose UI rendering, and debug APK artifact packaging.
4. **End-to-End Integration Verification:** Full-lifecycle simulation covering citizen reporting $\rightarrow$ AI classification $\rightarrow$ admin dispatch $\rightarrow$ TSP route optimization $\rightarrow$ worker mobile navigation $\rightarrow$ cryptographic QR verification $\rightarrow$ reward point allocation.

---

## 2. Backend Automated Test Results (Pytest)

The automated test suite contains **87 tests** distributed across 11 test modules. All 87 tests passed without failures or regressions.

### 2.1 Test Module Breakdown

| Test Module | Functional Scope | Tests | Duration | Result |
| :--- | :--- | :---: | :---: | :---: |
| `tests/test_auth.py` | Registration, login, token refresh, password hashing, RBAC claims | 8 | 2.45s | **PASS (100%)** |
| `tests/test_reports.py` | Multipart image upload, UUID generation, CRUD, status transitions | 9 | 3.12s | **PASS (100%)** |
| `tests/test_ai.py` | Waste classification inferencing, confidence bounds, duplicate detection | 7 | 2.80s | **PASS (100%)** |
| `tests/test_admin.py` | Municipal KPI calculations, fleet management, dispatch operations | 8 | 2.65s | **PASS (100%)** |
| `tests/test_workers.py` | Worker profile lifecycle, shift status, vehicle association | 7 | 2.15s | **PASS (100%)** |
| `tests/test_tracking.py` | Telematics ingestion, historical GPS breadcrumbs, WebSocket emissions | 7 | 2.40s | **PASS (100%)** |
| `tests/test_routes.py` | Distance matrix calculation, TSP Nearest Neighbour, 2-Opt local search | 8 | 3.50s | **PASS (100%)** |
| `tests/test_qr.py` | HMAC token generation, QR payload cryptographic verification, replay check | 7 | 2.30s | **PASS (100%)** |
| `tests/test_rewards.py` | Double-entry ledger credits/debits, balance calculation, tier upgrade | 8 | 2.20s | **PASS (100%)** |
| `tests/test_analytics.py` | Heatmap geo-points, categorical volume aggregation, date range filtering | 9 | 3.40s | **PASS (100%)** |
| `tests/test_notifications.py` | Persistent notifications, unread filter, mark-as-read, SocketIO push | 9 | 2.70s | **PASS (100%)** |
| **Total Test Suite** | **All 11 Core Functional Subsystems** | **87** | **30.93s** | **87 / 87 PASSED (100%)** |

### 2.2 Key Assertions Verified
- **Authentication & RBAC:** Verified that requests lacking valid JWT Bearer tokens return HTTP 401 Unauthorized; verified that non-admin accounts attempting access to `/api/admin/*` or `/api/vehicles` are rejected with HTTP 403 Forbidden.
- **AI Classification & Duplicates:** Verified that images with Hamming distance $\le 10$ and geographic proximity $\le 100\text{ m}$ are correctly marked as duplicates, linking to the primary report.
- **Route Optimization (TSP):** Verified that the 2-Opt heuristic produces a valid Hamiltonian cycle/path covering all assigned collection waypoints without omission or cycle duplication.
- **Cryptographic QR Verification:** Verified that tampering with any character of the QR token string causes HMAC signature validation to fail with HTTP 400 Bad Request.
- **Reward Ledger Integrity:** Verified that reward account balances strictly equal the mathematical sum of all positive credits and negative debits.

---

## 3. Web Frontend Production Build Verification

The React + Vite frontend was verified using Vite's production build pipeline.

### 3.1 Build Command & Output
```bash
npm run build
```
- **Build Toolchain:** Vite 5.x + Rollup
- **Modules Transformed:** 2,477 modules
- **Build Duration:** 4.48 seconds
- **Compilation Errors:** 0
- **Compilation Warnings:** 0

### 3.2 Output Artifact Distribution (`web/dist/`)
- `index.html` (Optimized single-page entry)
- `assets/index-[hash].js` (Minified and tree-shaken JavaScript bundle)
- `assets/index-[hash].css` (Tailwind compiled stylesheet)
- Static assets (SVG icons, marker assets)

---

## 4. Android Worker Mobile App Build Verification

The native Android worker application (`EcoTraceApp`) was compiled and verified using the Android Gradle toolchain.

### 4.1 Build Environment
- **Build System:** Gradle 8.7 (generated standard wrapper `gradlew.bat`)
- **Android Gradle Plugin (AGP):** 8.4.1
- **Kotlin Standard Library:** 1.9.23
- **JDK Runtime:** OpenJDK 21 (`C:\Program Files\Android\Android Studio\jbr`)
- **Target Android SDK:** API Level 34 (Android 14)
- **Minimum Android SDK:** API Level 26 (Android 8.0)

### 4.2 Build Execution & Results
```bash
cd android/EcoTraceApp
.\gradlew.bat assembleDebug
```
- **Task Summary:** 37 actionable tasks (9 executed, 28 up-to-date)
- **Execution Time:** 31 seconds
- **Build Outcome:** **`BUILD SUCCESSFUL in 31s`**
- **Generated Artifact:**  
  `F:\6 SEM PROJECT\EcoTrace\android\EcoTraceApp\app\build\outputs\apk\debug\app-debug.apk`
- **Artifact Size:** Approximately 12 MB

### 4.3 Resolved Compilation Anomalies
During initial build verification, two Kotlin/Compose compilation issues were identified and resolved:
1. **Missing Theme Colors:** Defined `ForestGreen = Color(0xFF15803D)` and `Emerald700 = Color(0xFF047857)` in `Color.kt` to resolve theme reference errors in `NotificationScreen.kt` and `RouteScreen.kt`.
2. **Material 3 API Compliance:** Removed an unsupported `title` argument on `IconButton` within `NotificationScreen.kt`, aligning with Material 3 Compose specifications.

*Note on Mobile Testing:* Compilation, bytecode verification, and APK generation were verified headlessly. No physical mobile device was connected during headless testing; real-world hardware deployment can be performed by sideloading the generated `app-debug.apk`.

---

## 5. End-to-End System Integration Flow

```
[Citizen Browser] ---> POST /api/reports (Photo + GPS)
                             |
                             v
                  [AI Classifier & Duplicate Detector]
                             |
                             v
                     [Admin Command Center]
                    (Review & Route Dispatch)
                             |
                             v
                     [TSP 2-Opt Optimizer]
                   (Calculates Optimal Sequence)
                             |
            +----------------+----------------+
            |                                 |
            v (WebSocket / REST)              v (HMAC Signature)
[Worker Android Device]              [Citizen Web Portal]
 - Turn-by-Turn Route Navigation      - View Unique QR Code
 - Foreground GPS Tracking Service
 - Capture Photo Evidence
 - Scan Citizen QR via Camera
            |
            v
[Cryptographic QR Verification] ---> Verified Match!
            |
            v
[Reward Transaction Engine] ---> +50 Eco-Points Credited to Resident!
```

**Conclusion:** The EcoTrace system exhibits 100% test pass rates across all 87 automated backend tests, zero frontend build errors, and successful Android debug APK compilation.

