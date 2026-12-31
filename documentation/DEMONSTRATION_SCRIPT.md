# EcoTrace – Live Viva Demonstration Script (10–15 Minutes)

> **Course:** TYCS Semester 6 Major Project – University of Mumbai  
> **System:** EcoTrace (AI-Powered Smart Waste Management & Recycling Network)  
> **Target Audience:** External University Examiners & Project Evaluation Committee

---

## Demonstration Overview & Schedule

| Time Slot | Phase / Scene | Stakeholder Persona | Key Features Demonstrated |
| :---: | :--- | :--- | :--- |
| **00:00 – 02:00** | Introduction & Architecture | Presenter | Monorepo structure, 3-tier architecture, tech stack |
| **02:00 – 05:00** | Act I: Citizen Waste Reporting | Resident (`resident1`) | Photo upload, AI classification, duplicate detection |
| **05:00 – 09:00** | Act II: Admin Fleet & Route Optimization | Municipal Admin (`admin`) | Dashboard KPIs, TSP 2-Opt route dispatch, live GPS map |
| **09:00 – 12:00** | Act III: Worker Mobile Collection | Sanitation Worker (`worker1`) | Shift toggle, GPS tracking, evidence photo, QR scan |
| **12:00 – 14:00** | Act IV: Verification, Rewards & Hotspots | Resident & Admin | Instant reward credit (+50 pts), predictive hotspot map |
| **14:00 – 15:00** | Conclusion & Examiner Q&A | Presenter | Summary of metrics, test pass rates (87/87), defense |

---

## Detailed Step-by-Step Viva Script

### 00:00 – 02:00: Introduction & Architectural Overview
- **Action:** Open terminal and browser displaying project structure.
- **Presenter Pitch:**  
  *"Good morning respected external examiners and faculty members. Today we present EcoTrace, an AI-powered smart municipal waste management and recycling network. EcoTrace addresses urban solid waste inefficiencies by connecting citizens, collection fleets, and city administrators through three tightly integrated platforms: a Python Flask REST and WebSockets backend, a React web command portal, and a native Kotlin Jetpack Compose Android application."*
- **Key Highlight:** Show the 21 relational database tables and 87 automated pytest test suites (100% pass rate).

---

### 02:00 – 05:00: Act I – Resident Reporting & AI Analysis
- **Actor:** Resident (Browser at `http://localhost:5173/login`)
- **Step 1:** Log in with `resident1` and the configured resident password.
- **Step 2:** Click **Report Waste** (`/report`).
- **Step 3 (Image Upload & AI Inference):**  
  Select a waste photo (e.g. plastic bottles).  
  *Expected Result:* The AI inference badge immediately appears displaying:  
  `Predicted: Recyclable Plastic (Confidence: 94%)`.
- **Step 4 (Duplicate Detection Demonstration):**  
  Pin the location within 50 meters of an existing report.  
  *Expected Result:* A warning banner flags:  
  `Potential duplicate detected (Distance: 38m, Image Similarity: 88%).`  
  Proceed with submission to view automatic parent-report linking.
- **Step 5 (Report Status & QR Display):**  
  Navigate to **My Reports**. Show the generated report with status `Reported` and click **Show QR Code** to display the cryptographic verification token.
- **Examiner Talking Point:**  
  *"Notice that our duplicate detection combines perceptual hashing (dHash) with Haversine distance geofencing, preventing duplicate trucks from being dispatched to the same street corner."*
- **Fallback Note:** If browser location permission is disabled, use the interactive map pin-drop to set coordinates manually.

---

### 05:00 – 09:00: Act II – Admin Command Center & TSP Route Optimization
- **Actor:** Municipal Administrator (Browser at `http://localhost:5173/login`)
- **Step 1:** Log in with `admin` and the configured administrator password.
- **Step 2 (KPI Dashboard):**  
  Highlight top metrics: Total Reports, Active Fleet (1 vehicle), Pending Collection Tasks, and Diverted Tonnage.
- **Step 3 (Intelligent Route Optimization):**  
  Navigate to **Route Optimization** (`/routes`).
  - Select Worker: `worker1` (Vehicle: `MH-01-ET-2026`).
  - Select 3 or 4 pending collection tasks on the interactive map.
  - Set Depot Start: *Central Municipal Garage*.
  - Click **Optimize Collection Route**.
  - *Expected Result:* The TSP engine computes the optimal stop sequence using Nearest Neighbour + 2-Opt local search refinement. Total distance (e.g. `12.4 km`) and duration (`38 min`) are displayed alongside the road network polyline.
- **Step 4 (Route Dispatch):**  
  Click **Dispatch Route**. The route is committed to the database and pushed via WebSocket to `worker1`.
- **Step 5 (Live Fleet Monitoring):**  
  Switch to **Live Tracking** (`/tracking`). Show the active vehicle marker rendered on the Leaflet map.
- **Examiner Talking Point:**  
  *"The route solver implements 2-Opt edge swapping. By iteratively eliminating path crossings, it reduces fuel consumption and municipal carbon emissions by an estimated 18 to 24 percent."*

---

### 09:00 – 12:00: Act III – Worker Mobile Experience & QR Verification
- **Actor:** Sanitation Worker (Android Emulator / Screen Share of `EcoTraceApp`)
- **Step 1:** Launch the Android app and log in as `worker1` with the configured worker password.
- **Step 2 (Shift Status & GPS Service):**  
  Toggle shift status to **On Duty**.  
  *Expected Result:* An Android system notification appears: `EcoTrace Location Service Active`. The app begins streaming GPS coordinates every 5 seconds.
- **Step 3 (Viewing Dispatched Route):**  
  Navigate to the **Route** tab. Show the sequenced stops received from the admin dispatch in Act II.
- **Step 4 (Turn-by-Turn Navigation):**  
  Tap **Navigate to Stop 1**. The app displays the route path and directions to the resident's reported coordinates.
- **Step 5 (Evidence & QR Verification):**  
  Arrive at the destination:
  - Tap **Capture Evidence**: Capture an "after" photo of the cleared area.
  - Tap **Scan QR Code**: Point camera at the resident's QR code displayed in Act I.
  - *Expected Result:* The ZXing scanner reads the payload, validates the HMAC-SHA256 signature with the server, and displays:  
    `Collection Verified! Reward points awarded to resident.`
- **Examiner Talking Point:**  
  *"The QR verification prevents false reporting by requiring the physical presence of both the resident's one-time token and the worker's device at the exact collection coordinates."*
- **Fallback Note:** If camera permissions are restricted, tap **Manual Code Fallback** and enter the 6-character task code directly.

---

### 12:00 – 14:00: Act IV – Closed-Loop Rewards & Hotspot Analytics
- **Step 1 (Resident Reward Credit):**  
  Return to the citizen web portal (`resident1`).  
  Open **Rewards** tab.  
  *Expected Result:* Point balance has increased by `+50 Eco-Points`. Transaction ledger shows:  
  `+50 pts – Verified Collection for Task TSK-2026-0005`.
- **Step 2 (Admin Hotspot Forecasting):**  
  Return to Admin Command Center and navigate to **Predictive Hotspots** (`/hotspots`).  
  *Expected Result:* Visualizes spatial clusters forecasted to overflow in 48–72 hours based on temporal accumulation velocity.
- **Examiner Talking Point:**  
  *"EcoTrace is not just reactive; it is proactive. The hotspot predictor analyzes historical collection rhythms to alert supervisors before bins overflow onto public roadways."*

---

### 14:00 – 15:00: Conclusion & Examiner Defense
- **Summary Points:**
  - 13 fully functional, integrated modules.
  - 21 normalized relational database tables.
  - 87 out of 87 automated pytest test suites passing.
  - Production-ready React Vite build & compiled Android debug APK (`app-debug.apk`).
- **Concluding Pitch:**  
  *"Thank you for your time. We are now open to any technical or architectural questions regarding EcoTrace."*

