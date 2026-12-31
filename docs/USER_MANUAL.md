# EcoTrace – User Manual & Operational Handbook

> **Course:** TYCS Semester 6 Major Project – University of Mumbai  
> **System:** EcoTrace (AI-Powered Smart Waste Management & Recycling Network)

---

## 1. Introduction & User Roles

EcoTrace serves three distinct operational stakeholders:
1. **Residents (Citizens):** Report local waste accumulations, monitor collection progress, verify pickups with cryptographic QR codes, and earn eco-rewards.
2. **Sanitation Workers (Drivers & Collectors):** Navigate optimized collection routes via the native Android mobile app, submit photographic proof of collection, stream live GPS telematics, and verify pickups.
3. **Municipal Administrators (City Supervisors):** Supervise urban sanitation operations through a web dashboard, monitor fleet vehicles in real time, generate TSP-optimized collection routes, inspect predictive hotspots, and manage reward policies.

---

## 2. Resident User Guide (Web Citizen Portal)

### 2.1 Account Creation & Login
1. Navigate to the web application URL (`http://localhost:5173/`).
2. Click **Register** on the top navigation bar. Fill in your username, email, full name, phone number, and password.
3. Once registered, log in with your credentials to access the citizen home screen.

### 2.2 Submitting a Waste Report
1. Click **Report Waste** from the main navigation menu.
2. **Upload Photo:** Click the image upload box or drag-and-drop a photograph of the waste accumulation. The integrated AI classifier will automatically analyze the image and suggest the most probable waste type (e.g. *Plastic*, *Organic*, *Metal*).
3. **Specify Location:** The app will attempt to auto-detect your location using your browser's GPS. Alternatively, click anywhere on the interactive map to place a pin accurately at the waste site.
4. **Provide Details:** Enter a descriptive title, additional notes (e.g. "Overflowing bin near bus stop"), and select the severity level (*Low*, *Medium*, *High*, or *Critical*).
5. Click **Submit Report**. If the AI duplicate detector identifies an existing report within 100 meters with similar visual features, it will inform you and link your report to avoid redundant dispatches.

### 2.3 Monitoring Report Status & Generating QR Code
1. Navigate to **My Reports** to see all submitted complaints.
2. Reports progress through four stages:
   - `Reported`: Successfully received and validated by AI.
   - `Assigned`: Municipal admin has dispatched a collection truck.
   - `In Progress`: Sanitation worker is currently en route.
   - `Collected`: Verified pickup completed.
3. When the collection vehicle arrives at your location, open your report details and click **Show QR Code**. Present this QR code on your phone screen to the sanitation worker.

### 2.4 Earning & Redeeming Rewards
1. Navigate to the **Rewards** tab.
2. View your current **Eco-Point Balance**, lifetime earnings, and tier status (*Bronze*, *Silver*, *Gold*, *Platinum*).
3. Review your **Transaction History** showing 50 points credited for each verified waste collection.
4. Explore the **Recycling Tips** section for best practices on waste segregation.

---

## 3. Sanitation Worker Guide (Android Mobile Application)

### 3.1 App Installation & Permissions
1. Sideload and install the generated APK file (`app-debug.apk`) onto your Android device (Android 8.0+).
2. Launch **EcoTrace Worker**. Grant the requested runtime permissions:
   - **Location:** Select *Allow all the time* (required for the background fleet tracking service).
   - **Camera:** Required for scanning resident QR codes and capturing collection evidence.

### 3.2 Login & Shift Management
1. Enter your assigned worker username and configured password.
2. Upon login, your **Shift Status** defaults to *Off Duty*. Toggle the switch to **On Duty** when starting your shift.
3. Toggling *On Duty* automatically starts the **EcoTrace Location Tracking Service** in the background, showing a persistent notification icon in your device status bar.

### 3.3 Viewing Assigned Tasks & Navigation
1. The **Tasks Screen** displays all collection stops assigned to you for the current shift, sorted by priority.
2. Tap on any task to view the location address, waste type, and resident notes.
3. Tap **View on Map** or **Start Navigation** to open the turn-by-turn map screen showing the optimized route from your current vehicle position to the collection stop.

### 3.4 Performing Collection & Verification
1. Upon arriving at the collection point:
   - Tap **Capture Evidence**: Take an "after" photograph showing the cleared area.
   - Enter estimated collected weight in kilograms.
2. Tap **Scan QR Code**:
   - Point your camera at the resident's displayed QR code on their phone screen.
   - The scanner instantly validates the cryptographic signature with the backend server.
   - *Fallback:* If the camera or resident screen is damaged, tap **Enter Code Manually** and input the 6-character task verification code.
3. Tap **Submit Collection**: The task will transition to `Completed`, the resident will receive reward points, and the map will automatically route you to the next waypoint.

---

## 4. Municipal Administrator Guide (Web Command Center)

### 4.1 Dashboard Overview
Log in with the administrator username and configured password to access the Municipal Command Center.
- **Top Metrics:** Active fleet count, total reports filed today, collection completion rate (%), and recycled tonnage.
- **Interactive Map:** Displays all pending waste reports (color-coded by severity) alongside real-time moving markers for all active collection trucks.

### 4.2 Waste Report Management
1. Click **Reports** in the side navigation.
2. Filter reports by status (`Reported`, `Assigned`, `Collected`), waste category, or date range.
3. Click on any report row to view full details:
   - High-resolution resident photo.
   - AI classification confidence score.
   - Duplicate detection analysis (distance and similarity metric).
4. Click **Approve / Dispatch** to convert the report into a collection task.

### 4.3 Live GPS Fleet Tracking
1. Navigate to **Live Tracking**.
2. The map updates automatically via WebSockets every time an active worker's Android device emits new GPS coordinates.
3. Click on any vehicle marker to inspect driver identity, current speed (km/h), heading, and last active timestamp.
4. Click **Historical Trail** and select a past date to replay a worker's route breadcrumb trail across their entire shift.

### 4.4 Intelligent Route Optimization
1. Navigate to **Route Optimization**.
2. Select an active worker and assigned vehicle.
3. Select the unassigned collection tasks you wish to service in this dispatch run.
4. Set the depot start location (defaults to Central Municipal Depot).
5. Click **Optimize Collection Route**:
   - The system executes the Nearest Neighbour algorithm followed by 2-Opt local search refinement.
   - The optimized route polyline, total mileage (km), and estimated duration (minutes) are previewed on the map.
6. Click **Dispatch Route to Worker**: The ordered stops are automatically pushed to the worker's Android device.

### 4.5 Predictive Hotspots & Analytics
1. Navigate to **Hotspots**:
   - View the predictive risk map highlighting geographic zones forecasted to experience waste overflow within the next 48 to 72 hours.
   - Red zones indicate high/critical overflow risk based on historical volume patterns.
2. Navigate to **Analytics**:
   - Inspect waste distribution pie charts, monthly collection trends, and ward-by-ward recycling performance metrics.

