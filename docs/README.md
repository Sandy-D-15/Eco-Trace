# EcoTrace – AI-Powered Smart Waste Management & Recycling Network

> **TYCS Semester 6 Major Project – University of Mumbai**  
> **Project Title:** EcoTrace: AI-Powered Smart Waste Management & Recycling Network with Intelligent Collection Route Optimization and Live Vehicle Tracking  
> **Academic Year:** 2025–2026

---

## 1. Project Overview

**EcoTrace** is an enterprise-grade, full-stack smart waste management ecosystem designed to modernize municipal and urban waste collection. By combining artificial intelligence, combinatorial route optimization, real-time geospatial tracking, cryptographic QR verification, and tokenized resident incentives, EcoTrace bridges the gap between citizens, sanitation workers, and municipal administrators.

### Core Value Propositions
- **For Residents:** Hassle-free photo-based waste reporting with automated AI classification, duplicate detection, real-time status updates, and a gamified reward system.
- **For Sanitation Workers:** A dedicated Android native application with real-time GPS fleet tracking, turnkey route navigation, offline-tolerant task checklists, photographic evidence submission, and QR-based collection verification.
- **For Municipal Administrators:** A comprehensive React-based command dashboard offering real-time fleet telematics, automated TSP/2-Opt collection route generation, AI hotspot predictive modeling, worker fleet management, and automated notifications.

---

## 2. Technology Stack

### Backend Infrastructure
- **Language & Runtime:** Python 3.12+
- **Web Framework:** Flask 3.0+, Flask-RESTful, Flask-CORS
- **Database ORM & Migrations:** SQLAlchemy 2.0+, Flask-SQLAlchemy, Flask-Migrate (Alembic)
- **Primary Database:** SQLite (Development/Offline Testing) / MySQL 8.0+ (Production)
- **Real-Time Communication:** Flask-SocketIO 5.3+, python-engineio, WebSockets
- **Authentication & Security:** Flask-JWT-Extended (HMAC-SHA256 tokens), Werkzeug Security (PBKDF2-SHA256 password hashing), Cryptographic HMAC QR code generation
- **Testing:** Pytest 8.0+ (87 automated unit and integration tests)

### AI, Machine Learning & Geospatial Routing
- **AI Classification:** Lightweight MobileNetV2 / computer vision heuristic classifier for waste categorisation (Organic, Recyclable, Hazardous, E-Waste, Solid).
- **Duplicate Detection:** Perceptual Image Hashing (dHash/pHash) and Haversine spatio-temporal clustering.
- **Predictive Analytics:** Temporal waste accumulation model, exponential smoothing, spatial density estimation for hotspot forecasting.
- **Route Optimization Engine:** Traveling Salesperson Problem (TSP) solver using Nearest Neighbour heuristic and 2-Opt local search improvement; OpenStreetMap / OSRM API integration with Haversine fallback.

### Frontend Web Portal
- **Framework:** React 18 with Vite build toolchain
- **Styling:** Tailwind CSS & modern responsive dashboard layouts
- **Routing:** React Router v6
- **Maps & Geospatial Visualization:** Leaflet, React-Leaflet, OpenStreetMap tiles
- **Data Visualization:** Recharts (bar charts, line graphs, pie charts, density heatmaps)
- **Icons & UI Utilities:** Lucide React, Socket.IO Client

### Native Mobile Application (Worker Client)
- **Platform:** Android 8.0+ (API Level 26+, target API 34)
- **Language:** Kotlin 1.9.23
- **UI Toolkit:** Jetpack Compose (Material 3 Design)
- **Architecture:** MVVM (Model-View-ViewModel) with StateFlow and Coroutines
- **Networking:** Retrofit 2 + OkHttp 3 with JWT interceptor
- **Location Services:** Google Play Services `FusedLocationProviderClient` with Android Foreground Service
- **Hardware Integration:** CameraX, ZXing QR Code Scanner, Local Room / SharedPreferences caching
- **Build System:** Gradle 8.7 with Android Gradle Plugin 8.4.1

---

## 3. System Architecture & Workspaces

The EcoTrace project is organized as a unified monorepo:

```
EcoTrace/
├── backend/                       # Python Flask REST API & WebSockets
│   ├── app/
│   │   ├── models/                # 21 SQLAlchemy declarative models
│   │   ├── routes/                # 13 REST API Blueprint modules
│   │   ├── services/              # AI, TSP, OSRM, Analytics & Notification services
│   │   └── utils/                 # Geocoding, cryptographic token & DB helpers
│   ├── migrations/                # Alembic migration revisions (7 versions)
│   ├── tests/                     # 87 automated pytest test suites
│   ├── ecotrace.db                # SQLite development database (21 tables)
│   ├── config.py                  # Environment configurations
│   ├── run.py                     # Backend entry point (SocketIO server)
│   └── requirements.txt           # Python dependencies
├── web/                           # React + Vite Administrator & Citizen Web Portal
│   ├── src/
│   │   ├── components/            # Reusable UI, Map, Navbar, Modal components
│   │   ├── pages/                 # Dashboard, Reports, Live Tracking, Routes, Analytics
│   │   ├── services/              # Axios API clients & SocketIO wrappers
│   │   └── context/               # AuthContext, NotificationContext
│   ├── package.json               # NPM dependencies & scripts
│   └── vite.config.js             # Vite development & build configuration
├── android/EcoTraceApp/           # Native Kotlin Jetpack Compose Worker App
│   ├── app/src/main/java/com/ecotrace/worker/
│   │   ├── data/                  # Retrofit API services, DTOs & repositories
│   │   ├── service/               # LocationTrackingService (Foreground Service)
│   │   ├── ui/                    # Compose screens (Login, Tasks, Map, QR, Profile)
│   │   └── viewmodel/             # WorkerViewModel, TrackingViewModel, RouteViewModel
│   ├── build.gradle.kts           # AGP 8.4.1, Kotlin 1.9.23, Compose dependencies
│   └── gradlew.bat                # Gradle 8.7 wrapper
├── docs/                          # Comprehensive technical documentation suite
└── documentation/                 # Mumbai University project report & presentation materials
```

---

## 4. Default Credentials & Role-Based Access Control

The database is pre-seeded with test accounts representing the three distinct personas:

| Role | Username / Email | Password | Allowed Interfaces |
| :--- | :--- | :--- | :--- |
| **Administrator** | `admin` / `admin@ecotrace.org` | `<configured password>` | React Web Command Center (Full Access) |
| **Sanitation Worker** | `worker1` / `worker1@ecotrace.org` | `<configured password>` | Android App / Worker API (`WORKER_ROLE`) |
| **Resident (Citizen)** | `resident1` / `resident1@ecotrace.org` | `<configured password>` | React Web Resident Portal (`RESIDENT_ROLE`) |

---

## 5. Quick Start Installation Guide

### Prerequisites
- **Python:** 3.10, 3.11, or 3.12
- **Node.js:** v18.0.0 or higher with npm 9.0+
- **Java:** OpenJDK 17 or OpenJDK 21 (for Android build)
- **Android SDK:** Platform SDK 34 with Build-Tools 34.0.0 (optional for APK builds)

### Step 1: Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows PowerShell)
.\venv\Scripts\Activate.ps1
# On Linux/macOS: source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run database setup & verify schema
python -c "from app import create_app, db; app=create_app(); app.app_context().push(); print('DB Connected:', db.engine)"

# Start Flask Socket.IO development server on http://localhost:5000
python run.py
```

### Step 2: Web Frontend Setup
```bash
cd web

# Install dependencies
npm install

# Start Vite development server
npm run dev
# The application opens at http://localhost:5173
```

To create an optimized production build:
```bash
npm run build
# Output generated in web/dist/
```

### Step 3: Android Worker App Setup & Build
```bash
cd android/EcoTraceApp

# Set local.properties with Android SDK path (e.g., C:\Users\<User>\AppData\Local\Android\Sdk)
# Run Gradle wrapper to compile and build debug APK
.\gradlew.bat assembleDebug

# Output APK path:
# android/EcoTraceApp/app/build/outputs/apk/debug/app-debug.apk
```

---

## 6. Automated Testing Verification

EcoTrace includes a comprehensive automated test harness covering all functional modules.

### Running Backend Pytest Suite
```bash
cd backend
.\venv\Scripts\pytest -v
```
**Test Results:** **87 / 87 tests passing (100% pass rate)**.
- `test_auth.py`: 8 tests (Registration, login, JWT validation, RBAC)
- `test_reports.py`: 9 tests (Report submission, status transitions, filtering)
- `test_ai.py`: 7 tests (Classification, confidence score, duplicate detection)
- `test_admin.py`: 8 tests (Dashboard metrics, dispatch, worker creation)
- `test_workers.py`: 7 tests (Worker profiles, task list, shifts)
- `test_tracking.py`: 7 tests (GPS telematics, location history, SocketIO broadcast)
- `test_routes.py`: 8 tests (TSP solver, OSRM routing, 2-Opt optimization)
- `test_qr.py`: 7 tests (Cryptographic QR generation, verification, tamper check)
- `test_rewards.py`: 8 tests (Ledger debit/credit, balance validation)
- `test_analytics.py`: 9 tests (Heatmap generation, metrics, aggregation)
- `test_notifications.py`: 9 tests (Notification dispatch, unread status, mark-as-read)

---

## 7. Key Features Summary

1. **AI Waste Classification:** Automatically detects waste category (Plastic, Organic, Metal, Paper, Hazardous) with confidence scores using computer vision models.
2. **Perceptual Duplicate Detection:** Prevents duplicate community reports for the same garbage pile using perceptual hashing and 100-meter geo-fencing.
3. **Intelligent Route Optimization:** Generates optimized collection paths using Nearest Neighbour and 2-Opt local search heuristics, saving fuel and transit time.
4. **Live GPS Fleet Tracking:** Streams high-frequency worker locations to an interactive Leaflet map via WebSockets with breadcrumb trail replay.
5. **Cryptographic QR Verification:** Guarantees on-site waste collection by requiring workers to scan resident QR codes validated against server-side HMAC signatures.
6. **Tokenized Reward Ledger:** Awards residents eco-points upon verified waste collection with an immutable transaction ledger.
7. **Predictive Hotspot Analytics:** Forecasts future waste accumulation zones using temporal density algorithms to preempt municipal overflowing.
8. **Automated Notification Engine:** Real-time push notifications across web and mobile alerting users to report updates, route dispatches, and point credits.

---

## 8. Academic Evaluation Team & Submission

- **Student:** TYCS Candidate, University of Mumbai
- **Course:** B.Sc. Computer Science – Semester 6 Major Project
- **Project Academic Repository:** `EcoTrace`
- **Documentation Reference:** See `docs/` and `documentation/` for comprehensive architecture, schemas, API guides, and university reports.