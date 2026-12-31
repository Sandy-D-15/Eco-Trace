# EcoTrace – 10–15 Minute Live Viva Demonstration Guide

> **Course:** TYCS Semester 6 Major Project – University of Mumbai  
> **Project:** EcoTrace – AI-Powered Smart Waste Management & Recycling Network  
> **Target Audience:** External University Examiners & Project Evaluation Committee

---

## 1. Quick Verification & Credentials Reference

The local database (`ecotrace.db`) is pre-seeded with realistic demonstration data for all stakeholders:

| Stakeholder Role | Email / Username | Password | Purpose in Demonstration |
| :--- | :--- | :--- | :--- |
| **Municipal Administrator** | `admin@ecotrace.org` | Value of `DEMO_USER_PASSWORD` | Reviews reports, runs TSP route optimization, monitors live GPS fleet map. |
| **Resident (Citizen)** | `rahul.resident@gmail.com` | Value of `DEMO_USER_PASSWORD` | Files photo waste report, demonstrates AI & duplicates, shows QR code, checks rewards. |
| **Sanitation Worker** | `sunil.worker@ecotrace.org` | Value of `DEMO_USER_PASSWORD` | Android app login, toggles On-Duty GPS tracking, navigates route, scans QR code. |
| **Recycling Hub** | `greenearth.recycle@ecotrace.org` | Value of `DEMO_USER_PASSWORD` | Material recovery facility view. |

---

## 2. Pre-Demonstration Startup Instructions

Open two terminal windows:

### Terminal 1: Backend Server (Port 5000)
```powershell
cd "F:\6 SEM PROJECT\EcoTrace\backend"
.\venv\Scripts\Activate.ps1
python run.py
```
*Expected Terminal Output:*
`[INFO] Starting EcoTrace SocketIO Server on http://0.0.0.0:5000`

### Terminal 2: Web Frontend (Port 5173)
```powershell
cd "F:\6 SEM PROJECT\EcoTrace\web"
npm run dev
```
*Expected Terminal Output:*
`VITE v5.2.11 ready in 250 ms -> Local: http://localhost:5173/`

### Mobile Client
Launch the Android Emulator or install the compiled APK:
- `F:\6 SEM PROJECT\EcoTrace\EcoTrace_Worker_v1.0.apk`

---

## 3. The 10–15 Minute Complete Workflow Walkthrough

### Part 1: Citizen Waste Reporting & AI Classification (0:00 – 4:00)
1. **Open Browser:** Navigate to `http://localhost:5173/`.
2. **Current User:** Notice Rahul Sharma (`rahul.resident@gmail.com`) is auto-loaded or selectable via the top-right demo switcher.
3. **Navigate to Report Waste:**
   - Click the **Report Waste** tab.
   - Upload a sample waste photo (e.g. plastic bottles).
   - *Key Talking Point:* Point out the instant **AI Classification Badge**:  
     `Predicted: Plastic (Confidence: 94.2%)`. Explain that MobileNetV2 depthwise separable convolutions classify images into 5 categories.
   - Click the interactive map to place a pin at Bandra Railway Station West (`19.0596, 72.8295`).
   - Enter Title: `Overflowing Plastic Dumpster at Station Exit`.
   - Priority: `High`.
   - Click **Submit Waste Report**.
4. **Duplicate Detection Demonstration:**
   - Attempt to file another report within 100 meters using a similar photo.
   - *Key Talking Point:* Point out the amber **Duplicate Detection Warning Banner** (`dHash Hamming distance <= 10`). Show how EcoTrace prevents duplicate collection trucks from being dispatched to the same corner.
5. **View My Reports & QR Code:**
   - Click **My Reports**.
   - Show the newly filed report with status `Pending` or `Assigned`.
   - Click **Show QR Code**: Display the cryptographic HMAC-SHA256 QR code that the resident will show to the worker upon arrival.

---

### Part 2: Municipal Admin Command Center & Route Optimization (4:00 – 8:00)
1. **Switch to Administrator:**
   - In the top-right dropdown, switch user to **Municipal Admin** (`admin@ecotrace.org`).
   - The page dynamically loads the **Municipal Command Center**.
2. **Review Operational KPIs:**
   - Point out the metrics: Total Reports, Active Fleet (Truck `MH-01-ET-2026`, Pickup `MH-02-ET-2027`), Pending Collections, and Recycled Tonnage.
3. **Route Optimization Generator (TSP 2-Opt):**
   - Click **Route Optimization** in the side navigation.
   - Select Driver: `Sunil Jadhav` (Assigned Truck: `MH-01-ET-2026`).
   - Select pending collection tasks on the interactive map.
   - Set Central Depot as origin.
   - Click **Optimize Collection Route**.
   - *Key Talking Point:* Explain the **combinatorial TSP algorithm**: Nearest Neighbour constructs an initial greedy route, and 2-Opt local search iteratively reverses edge pairs until no further mileage reduction is obtained. Highlight the metrics:  
     `Total Distance: 14.8 km | Distance Saved: 4.4 km (22.9% reduction)`.
   - Click **Dispatch Route**: Pushes the ordered stops directly to Sunil Worker.
4. **Live Fleet Tracking Map:**
   - Click **Fleet Tracking**.
   - Show the live vehicle marker moving on OpenStreetMap tiles.
   - *Key Talking Point:* Explain that updates stream via **Flask-SocketIO WebSockets** in the `admin_fleet` room rather than HTTP polling.

---

### Part 3: Sanitation Worker Mobile Execution & QR Verification (8:00 – 12:00)
1. **Launch Worker App:** Open `EcoTraceApp` on mobile/emulator.
2. **Log In:** Log in as `sunil.worker@ecotrace.org` using the `DEMO_USER_PASSWORD` value from your `.env`.
3. **Shift Status & Foreground Service:**
   - Toggle **Shift Status** to **On Duty**.
   - *Key Talking Point:* An Android Foreground Service notification appears (`EcoTrace Location Service Active`). Point out that using a Foreground Service with `FusedLocationProviderClient` prevents Android 14 Doze mode from terminating telematics.
4. **View Dispatched Route & Navigate:**
   - Tap **Routes / Tasks**: Show the 2 ordered stops dispatched by the admin in Part 2.
   - Tap **Start Navigation**: View the turn-by-turn polyline path to Stop 1 (Bandra Station).
5. **On-Site Verification & Photographic Evidence:**
   - Upon arrival at Stop 1:
     - Tap **Capture Evidence**: Capture an "after" photo of the cleared site using CameraX.
     - Enter Collected Weight: `150 kg`.
     - Tap **Scan QR Code**: Scan Rahul Resident's QR code displayed in Part 1 (or tap **Manual Code Fallback** and input the task code).
     - *Key Talking Point:* Explain that the server re-computes the HMAC-SHA256 signature using the master secret. If valid, the task transitions to `Completed`.

---

### Part 4: Closed-Loop Verification, Rewards & Hotspots (12:00 – 14:00)
1. **Resident Reward Credit:**
   - Return to the browser and switch back to **Rahul (Resident)**.
   - Navigate to **Rewards & Points**.
   - Show that Rahul's balance has incremented (+50 / +100 Eco-Points) and the double-entry transaction ledger displays the verified collection reward.
2. **Predictive Hotspots Visualizer:**
   - Switch to **Municipal Admin** and navigate to **Predictive Hotspots**.
   - *Key Talking Point:* Show the spatial heatmap highlighting future accumulation zones forecasted 48–72 hours in advance, allowing city supervisors to dispatch trucks proactively before bins overflow.

---

## 4. Examiner Talking Points Summary
- **Full Stack Architecture:** Clean separation of concerns between Flask REST, React Vite SPA, and native Android MVVM.
- **Academic Rigor:** 21 normalized relational database tables (3NF), 87/87 automated backend unit/integration tests passing.
- **Algorithms:** MobileNetV2 image classification, Difference Hashing (dHash) duplicate detection, 2-Opt Traveling Salesperson route optimization, and HMAC-SHA256 cryptographic verification.
- **Efficiency:** 22.9% fuel/distance savings and sub-second WebSocket telematics updates.

