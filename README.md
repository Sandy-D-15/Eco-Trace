# EcoTrace – AI-Powered Smart Waste Management & Intelligent Collection Route Optimization System

**Final Year Major Project (TYCS Semester 6) – University of Mumbai**

---

## 1. Project Overview

**EcoTrace** is an enterprise-grade, centralized smart waste-management platform that bridges the gap between **Residents**, **Waste Collection Workers**, **Municipal Administrators**, and **Recycling Centres**. 

The system digitizes the entire waste-management lifecycle:
```
REPORT (Citizen Photo + GPS) 
  ➜ AI CLASSIFY (MobileNetV2 / EfficientNet) 
  ➜ REVIEW & DEDUPLICATE (TF-IDF & Geo-Radius) 
  ➜ ASSIGN WORKER & VEHICLE 
  ➜ OPTIMIZE ROUTE (OSRM + 2-Opt TSP) 
  ➜ LIVE FLEET GPS TRACKING (Socket.IO) 
  ➜ COLLECT & SCAN QR CODE 
  ➜ VERIFY EVIDENCE (Before / After Photos) 
  ➜ RECYCLE & REWARD POINTS 
  ➜ ANALYZE (Real-Time Municipal KPI Dashboards)
```

---

## 2. Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend REST API** | Python 3.12+, Flask 3, Flask-SQLAlchemy, Flask-Migrate, Flask-JWT-Extended, Flask-SocketIO, PyMySQL, Cryptography, python-dotenv |
| **Web Frontend** | React 18, Vite 5, Tailwind CSS, React Router v6, Axios, Lucide React, Recharts, Leaflet & React-Leaflet, Socket.IO Client |
| **Android Application** | Kotlin, Jetpack Compose, Material 3, Retrofit 2, Coroutines, Google Play Services Location, CameraX |
| **Database** | MySQL 8.0+ / MariaDB (XAMPP compatible), with automatic fallback to SQLite for local development |
| **AI & ML Engine** | MobileNetV2 / EfficientNet Pretrained Classifier, Scikit-learn, NumPy, Pandas, TF-IDF duplicate report detector |
| **Routing & Mapping** | OpenStreetMap, Leaflet, OSRM (Open Source Routing Machine), Nearest Neighbor + 2-Opt TSP Algorithm |

---

## 3. Project Directory Structure

```
EcoTrace/
├── backend/                  # Flask REST API, Socket.IO server & DB ORM
│   ├── app/
│   │   ├── models/           # SQLAlchemy Data Models
│   │   ├── routes/           # REST API Route Blueprints
│   │   ├── services/         # Business Logic & Algorithms
│   │   ├── ai/               # AI Classification & Duplicate Detection
│   │   ├── sockets/          # Real-time GPS WebSocket Handlers
│   │   ├── utils/            # JWT, Auth Decorators, File Uploads
│   │   ├── config.py         # Application Configuration
│   │   ├── extensions.py     # SQLAlchemy, JWT, SocketIO instances
│   │   └── __init__.py       # Application Factory
│   ├── migrations/           # Database Migration Scripts
│   ├── tests/                # Pytest Unit & Integration Tests
│   ├── uploads/              # Citizen & Worker Upload Storage
│   ├── venv/                 # Python Virtual Environment
│   ├── requirements.txt      # Python Dependencies
│   ├── .env.example          # Sample Environment Configuration
│   ├── .env                  # Active Local Environment
│   └── run.py                # Server Entrypoint
│
├── web/                      # React 18 + Vite Web Application
│   ├── public/               # Static Web Assets
│   ├── src/
│   │   ├── assets/           # Icons and Illustrations
│   │   ├── components/       # Reusable UI Cards, Badges, Modals
│   │   ├── layouts/          # Admin & Resident Layout Shells
│   │   ├── pages/            # Dashboard, Map, Reports, Routes Pages
│   │   ├── services/         # Axios API Client & Socket.IO Helpers
│   │   ├── hooks/            # Custom React Hooks
│   │   ├── context/          # Auth & Socket Contexts
│   │   ├── styles/           # Tailwind CSS Base & Theme
│   │   ├── App.jsx           # Main React App Entry
│   │   └── main.jsx          # React DOM Mount
│   ├── package.json          # Node.js NPM Dependencies
│   └── vite.config.js        # Vite Build Configuration with API Proxy
│
├── android/                  # Native Android Application
│   └── EcoTraceApp/          # Kotlin + Jetpack Compose Mobile App
│       ├── app/src/main/     # Android Manifest, Res, and Kotlin Code
│       └── build.gradle.kts  # Gradle Android Configuration
│
├── ai_models/                # AI Pipelines & Classifier Storage
│   ├── classification/       # Waste Category Classifier
│   ├── duplicate_detection/  # Cosine Similarity Duplicate Checker
│   └── datasets/             # Metadata & Category Maps
│
├── database/                 # Database Schema & Seed Data
│   ├── schema.sql            # Normalized 21-Table MySQL DDL
│   ├── sample_data.sql       # Seed Demonstrator Data
│   └── init_db.py            # Automated Database Initializer
│
├── documentation/            # Academic Reports, Synopsis & Diagrams
│   ├── synopsis/             # University Project Synopsis
│   ├── diagrams/             # Architecture, ER & DFD Diagrams
│   └── test_cases/           # Test Case Matrices
│
├── .gitignore
└── README.md
```

---

## 4. Entity-Relationship (ER) Architecture

The application currently uses eight existing application tables plus Alembic's
`alembic_version` table. Phase 6 extends the existing schema with four tables and
additive columns; the older 21-table draft below is not the runtime schema.
`collection_tasks` remains the canonical collection request table.

```mermaid
erDiagram
    users ||--o| worker_profiles : "has"
    users ||--o{ waste_reports : "submits"
    users ||--o{ report_activities : "acts on"
    users ||--o{ collection_tasks : "creates or dispatches"
    users ||--o{ vehicles : "legacy assigned worker"
    users ||--o{ assignments : "assigns"
    users ||--o{ collection_activities : "acts on"
    users ||--o{ collection_evidence : "verifies"

    waste_reports ||--o{ waste_media : "contains"
    waste_reports ||--o| ai_predictions : "classified by"
    waste_reports ||--o{ duplicate_report_matches : "source or match"
    waste_reports ||--o{ collection_tasks : "scheduled for"
    waste_reports ||--o{ report_activities : "has history"

    vehicles ||--o{ collection_tasks : "dispatched for"
    collection_tasks ||--o{ assignments : "has assignment history"
    worker_profiles ||--o{ assignments : "works on"
    vehicles ||--o{ assignments : "assigned to"
    assignments ||--o| collection_evidence : "has evidence"
    collection_tasks ||--o{ collection_activities : "has history"
```

---

## 5. Quick Start Instructions (Beginner-Friendly)

### Step 1: Backend Setup & Execution

1. Open PowerShell and navigate to the backend directory:
   ```powershell
   cd "F:\6 SEM PROJECT\EcoTrace\backend"
   ```

2. Activate the Python virtual environment:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

3. Configure MySQL in XAMPP or use the local SQLite fallback. Do not run the
   database initializer against an existing database; it is not the Phase 6
   additive migration path.
4. For an existing installation, take and verify a full database backup before
   applying any migration. The Phase 6 revision is
   `backend/migrations/versions/20261104_03_phase6_operations.py`; it has not
   been applied by this implementation. Apply it only after the migration plan,
   backup, and live-database change have been explicitly approved.
5. Run the Flask backend server:
   ```powershell
   python run.py
   ```
   The backend API will start on `http://127.0.0.1:5000`. Test it in your browser at `http://127.0.0.1:5000/api/v1/health`.

6. Run automated backend tests:
   ```powershell
   $env:PYTHONPATH = "."
   pytest tests
   ```

---

### Step 2: Web Application Setup & Execution

1. Open a new PowerShell terminal and navigate to the web directory:
   ```powershell
   cd "F:\6 SEM PROJECT\EcoTrace\web"
   ```

2. Start the Vite React development server:
   ```powershell
   npm run dev
   ```

3. Open your browser and navigate to:
   ```
   http://localhost:5173
   ```
   The React application connects directly to the Flask backend via the built-in Vite API proxy!
    
---    
    
### Step 3: Android Studio Mobile App

1. Launch **Android Studio**.
2. Select **Open** and select the folder:
   ```
   F:\6 SEM PROJECT\EcoTrace\android\EcoTraceApp
   ```
3. Allow Gradle to sync.
4. Run on the Android Emulator or connect your Android phone with USB Debugging enabled.
   *Note: In the Android app interface, `http://10.0.2.2:5000/` automatically routes to your computer's Flask backend when running inside the Android Emulator.*

---

## 6. Phase 6 Operations

The admin console includes worker, vehicle, collection-request, assignment-history,
and evidence-review screens. Worker accounts use the existing JWT authentication
flow and are authorized against the live user role and worker profile. Existing
`role=worker` accounts without a Phase 6 profile can be provisioned from the
Worker Management screen without creating a duplicate user account.

The Android worker app supports JWT sign-in, assigned-task retrieval, accept/start
transitions, before/after photo evidence submission, and completion. Evidence
images are stored under the configured upload directory and served only through
authenticated worker/admin routes.

Key API routes:

- Admin: `/api/v1/admin/workers`, `/vehicles`, `/collections`, `/assignments`
- Worker: `/api/v1/worker/me`, `/assignments`

## 7. Seed Credentials for Live Evaluation

| Role | Email | Password | Access Rights |
| :--- | :--- | :--- | :--- |
| **Municipal Admin** | `admin@ecotrace.org` | `DEMO_USER_PASSWORD` | Full system control, fleet monitoring, route optimization, approval |
| **Resident** | `rahul.resident@gmail.com` | `DEMO_USER_PASSWORD` | Submit reports, upload photos, earn points, track collections |
| **Collection Worker**| `sunil.worker@ecotrace.org` | `DEMO_USER_PASSWORD` | View route, scan bin QR, stream GPS, upload completion photo |
| **Recycling Manager**| `greenearth.recycle@ecotrace.org`| `DEMO_USER_PASSWORD` | Record deliveries, weight intake, manage accepted materials |

---

## 8. Current Milestone

- **Phases 1–5:** Complete; the existing backend, browser, and frontend baseline is retained.
- **Phase 6 implementation:** Worker/fleet/collection backend APIs, admin screens, and Android worker workflow are implemented.
- **Phase 6 database rollout:** Pending a separately approved and verified backup-backed migration of the existing database.
