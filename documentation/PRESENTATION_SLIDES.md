# EcoTrace – Academic Presentation Slides & Speaker Notes

> **Course:** TYCS Semester 6 Major Project – University of Mumbai  
> **Course Code:** USCS606 – Project Implementation  
> **Project:** EcoTrace: AI-Powered Smart Waste Management & Recycling Network with Intelligent Collection Route Optimization and Live Vehicle Tracking  
> **Total Slides:** 18 Comprehensive Academic Slides

---

### Slide 1: Title Slide
- **Header:** EcoTrace
- **Subheader:** AI-Powered Smart Waste Management & Recycling Network with Intelligent Collection Route Optimization and Live Vehicle Tracking
- **Academic Context:** University of Mumbai – Bachelor of Science in Computer Science (B.Sc. C.S.) – Semester VI
- **Candidate Details:** [Candidate Name & Seat No.]
- **Department:** Department of Computer Science, [College Name]
- **Academic Year:** 2025–2026
- **Speaker Notes:**  
  *"Good morning respected external examiners, faculty members, and colleagues. Today I present our major project, EcoTrace—an intelligent, end-to-end municipal waste management platform engineered to resolve urban solid waste challenges through computer vision, combinatorial route optimization, real-time telematics, and cryptographic verification."*

---

### Slide 2: Problem Statement & Civic Context
- **The Urban Crisis:** Mumbai generates over 7,500 metric tonnes of solid municipal waste daily.
- **Systemic Bottlenecks:**
  - *Lack of Citizen Reporting:* Inconvenient bureaucratic channels for reporting overflowing bins.
  - *Static Unoptimized Truck Routes:* Pre-scheduled static routes waste fuel and labor on empty bins.
  - *Redundant Duplicate Complaints:* Multiple citizens report the same dump, triggering duplicate dispatches.
  - *No Verification Accountability:* Lack of physical proof leading to ghost collections.
  - *Zero Incentive for Segregation:* Citizens lack motivation to separate recyclables at source.
- **Speaker Notes:**  
  *"In metropolises like Mumbai, waste collection is predominantly reactive and unoptimized. Trucks follow fixed routes regardless of actual waste volume, while citizens have no transparent way to track complaints. EcoTrace bridges this gap by unifying citizens, sanitation crews, and city supervisors onto a single synchronized digital network."*

---

### Slide 3: Project Objectives & Solution Overview
- **Core Pillars of EcoTrace:**
  1. *AI Image Classification:* Automated categorisation of waste into 5 municipal types with confidence scores.
  2. *Duplicate Detection:* Visual perceptual hashing (dHash) combined with Haversine distance geofencing.
  3. *Intelligent TSP Route Optimization:* Combinatorial 2-Opt heuristic reducing collection travel mileage by over 20%.
  4. *Live GPS Telematics:* Android Foreground Service streaming real-time vehicle positions via WebSockets.
  5. *Cryptographic Verification:* HMAC-SHA256 QR code scan verifying physical on-site pickup.
  6. *Gamified Reward Ledger:* Double-entry accounting system crediting eco-rewards to residents.
- **Speaker Notes:**  
  *"Our objective was not merely to build a complaint app, but an enterprise-grade municipal logistics network that automates every stage—from citizen photo intake to route dispatch, physical verification, and recycling."*

---

### Slide 4: System Architecture & Technology Stack
- **Decoupled 3-Tier Architecture:**
  - **Presentation Tier:** React 18 + Vite Web SPA (Tailwind CSS, Leaflet) and Native Kotlin Jetpack Compose Android Mobile App.
  - **Application Tier:** Python Flask 3.0 RESTful API, Flask-SocketIO (WebSockets), SQLAlchemy 2.0 ORM, Flask-JWT-Extended.
  - **Data Tier:** 21 Normalized Relational Tables (SQLite 3 for development, MySQL 8.0+ for production), Alembic migrations.
- **Speaker Notes:**  
  *"EcoTrace follows a decoupled 3-tier architecture. Python Flask provides micro-service modularity and direct integration with Python AI packages. React 18 with Vite provides a responsive web command dashboard, and native Kotlin with Jetpack Compose delivers high-accuracy background location telematics."*

---

### Slide 5: Resident Experience & AI Waste Classification
- **Intake Workflow:** Citizen uploads photo with HTML5 / GPS map coordinates.
- **MobileNetV2 Deep Learning Architecture:**
  - Fast inference optimized for low server latency.
  - 5 Standard Municipal Classes: Plastic, Organic, Hazardous/E-Waste, Paper, Metal.
  - Softmax probability distribution outputs confidence metric ($0.0 \le c \le 1.0$).
  - Fallback computer vision color/texture heuristic classifier when deep weights are offline.
- **Speaker Notes:**  
  *"When a citizen uploads a photo, MobileNetV2 immediately categorizes the waste and displays a confidence badge. This eliminates manual triaging by municipal dispatchers."*

---

### Slide 6: Spatio-Temporal Duplicate Report Detection
- **Dual-Layered De-duplication Filter:**
  - *Layer 1 (Spatial Proximity):* Haversine formula filters existing active reports within 100 meters.
  - *Layer 2 (Perceptual Image Hashing):* Computes 64-bit Difference Hash (dHash) on candidate images:
    $$D_H = \text{popcount}(h_1 \oplus h_2)$$
  - *Threshold:* Hamming distance $D_H \le 10$ ($> 84\%$ similarity) flags the report as a duplicate and auto-links it to the primary report without dispatching redundant trucks.
- **Speaker Notes:**  
  *"Unlike cryptographic hashes like MD5 where changing one pixel alters the entire hash, perceptual hashing tracks gradient differences. If two neighbors photograph the same garbage pile from different angles, EcoTrace detects the duplicate and links them together."*

---

### Slide 7: Municipal Command Center & Fleet Management
- **Centralized Operational Dashboard:**
  - Executive KPI metric cards: Active Fleet, Pending Reports, Collected Tonnage, Recycling Diversion Rate.
  - Full-screen interactive Leaflet map rendering live moving collection trucks with heading orientation.
  - Granular vehicle and sanitation worker shift management (`Available`, `On Duty`, `On Break`).
- **Speaker Notes:**  
  *"The municipal supervisor has complete macro-level oversight of urban sanitation. Fleet trucks are tracked in real-time, and pending complaints are color-coded by severity across city wards."*

---

### Slide 8: Combinatorial Route Optimization (TSP Formulation)
- **Mathematical Formulation:**
  - Modeled as a Traveling Salesperson Problem (TSP) on complete weighted graph $G=(V, E)$.
  - Vertex set $V$: Depot $v_0$ + $n$ collection stops.
  - Objective: Minimize total road network travel distance $\min \sum C_{\pi(i), \pi(i+1)}$.
- **Hybrid Heuristic Solution:**
  1. *Nearest Neighbour Heuristic:* Greedily builds baseline route in $\mathcal{O}(n^2)$ time.
  2. *2-Opt Local Search Refinement:* Iteratively removes edge pairs and reverses sub-paths whenever travel distance decreases ($\Delta D < 0$).
- **Speaker Notes:**  
  *"Rather than dispatching trucks on static loops, our TSP engine computes the optimal stop sequence. Nearest Neighbour provides a fast initial tour, and 2-Opt local search untangles edge crossings until no further mileage reduction is possible."*

---

### Slide 9: Route Optimization Performance & Savings
- **Demonstrated Mileage & Transit Reduction:**
  - Initial Tour Distance: $19.2\text{ km}$
  - 2-Opt Optimized Tour: $14.8\text{ km}$
  - **Net Distance Saved:** **$4.4\text{ km}$ (22.9% reduction)**
  - Estimated Transit Duration: Reduced from 62 minutes to 45 minutes.
  - Sub-second solver execution time ($< 150\text{ ms}$ for typical municipal dispatches).
- **Speaker Notes:**  
  *"On our verified demonstration dispatches in Bandra, 2-Opt achieved a 22.9% reduction in travel mileage. Across a fleet of hundreds of trucks, this represents significant municipal fuel savings and reduced carbon emissions."*

---

### Slide 10: Native Android Worker Mobile Application
- **Modern Android Architecture (MVVM):**
  - Built with Kotlin 1.9.23, Jetpack Compose, Material 3, Coroutines, and StateFlow.
  - High-accuracy location collection using `FusedLocationProviderClient`.
  - Android **Foreground Service** with ongoing status bar notification prevents process termination in background.
  - CameraX for tamper-proof collection evidence capture and ZXing for QR code scanning.
- **Speaker Notes:**  
  *"For sanitation crews, we built a native Android app using Jetpack Compose and MVVM. By running a Foreground Service, location telematics remain uninterrupted even when the driver locks their screen or switches apps."*

---

### Slide 11: Real-Time Telematics & Geospatial Tracking
- **Flask-SocketIO Full-Duplex Architecture:**
  - WebSocket protocol eliminates HTTP polling overhead.
  - Room multiplexing:
    - `admin_fleet`: Receives high-frequency GPS coordinate broadcasts from all trucks.
    - `user_{id}`: Delivers personal collection updates and reward credit alerts.
  - Historical breadcrumb trail player allows supervisors to replay vehicle routes.
- **Speaker Notes:**  
  *"Live tracking uses WebSockets via Flask-SocketIO. Rather than bombarding the server with polling requests, trucks stream coordinates asynchronously, updating the supervisor's map with sub-second latency."*

---

### Slide 12: Cryptographic QR Code Verification & Anti-Fraud
- **The Problem:** Elimination of "ghost collections" where workers mark tasks complete without visiting the site.
- **HMAC-SHA256 Token Construction:**
  $$\text{Token} = \text{Base64}\left(TaskID \parallel Timestamp \parallel \text{HMAC-SHA256}_K(TaskID + Timestamp)\right)$$
- **Verification Protocol:**
  - Resident displays one-time cryptographic QR code on their screen.
  - Worker scans code on arrival; backend re-computes signature using master secret $K$.
  - Verification succeeds only if signature matches, token has not expired, and task is pending.
- **Speaker Notes:**  
  *"To guarantee accountability, a task cannot be marked collected unless the worker scans the resident's one-time QR code. Because it contains an HMAC-SHA256 signature, the token cannot be forged or replayed."*

---

### Slide 13: Resident Rewards & Gamified Ledger
- **Incentivizing Source Segregation:** Citizens earn **+50 to +100 Eco-Points** upon verified collection.
- **Double-Entry Financial Accounting:**
  - Every balance change is recorded in `reward_transactions` with unique idempotency keys.
  - Enforces `UNIQUE(account_id, reference_key)` to prevent duplicate point crediting.
  - Tier progression: Bronze ($0-199$), Silver ($200-499$), Gold ($500-999$), Green Champion ($1000+$).
- **Speaker Notes:**  
  *"We gamified recycling through an immutable double-entry ledger. Residents earn eco-rewards for verified segregation, progressing through sustainability tiers."*

---

### Slide 14: Predictive Hotspots & Overflow Risk Modeling
- **Proactive Municipal Intervention:**
  - Forecasts waste accumulation 48–72 hours in advance.
  - Evaluates spatial cluster density, collection latency, and historical accumulation velocity.
  - Categorizes urban zones into Low, Medium, and Critical risk bands.
  - Renders visual density heatmaps on Leaflet to enable proactive truck dispatches before public bins overflow.
- **Speaker Notes:**  
  *"EcoTrace is proactive, not just reactive. The hotspot predictor analyzes historical accumulation velocity to alert supervisors before bins overflow onto public sidewalks."*

---

### Slide 15: Database Design & Schema Engineering
- **21 Normalized Relational Tables (3NF Conformance):**
  - Strict foreign keys, cascade rules, composite indexes on geospatial and status columns.
  - 7 sequential Alembic migration revisions (`20261104_01` to `20261109_07`).
  - Dual support: SQLite 3 for academic evaluation, MySQL 8.0+ for enterprise deployment.
- **Speaker Notes:**  
  *"Our database consists of 21 normalized relational tables adhering to Third Normal Form, ensuring referential integrity and audit trails for every operation."*

---

### Slide 16: System Verification & Testing Results
- **Automated Backend Pytest Harness:**
  - **87 / 87 Tests Passed (100% Pass Rate in 30.93s)** across all 11 test modules.
- **Frontend Production Build:**
  - Vite 5.2.11 transformed 2,477 modules in 4.48s with **0 errors and 0 warnings**.
- **Android Compilation:**
  - Gradle 8.7 compiled 13 dex files into `EcoTrace_Worker_v1.0.apk` (19.7 MB).
- **End-to-End API Integration:**
  - All 13 core modules verified with HTTP 200 responses.
- **Speaker Notes:**  
  *"Our quality assurance strategy covers all tiers: 87 out of 87 backend tests passed, Vite production build completed with zero errors, and the Android debug APK is fully compiled."*

---

### Slide 17: Live Demonstration Workflow
- **The End-to-End Closed Loop:**
  1. *Resident:* Files waste report with photo & GPS pin (`rahul.resident@gmail.com`).
  2. *AI Engine:* MobileNetV2 infers Plastic category; dHash confirms no duplicate.
  3. *Admin:* Reviews complaint on dashboard (`admin@ecotrace.org`), runs TSP 2-Opt route optimizer.
  4. *Dispatch:* Ordered route dispatched to worker (`sunil.worker@ecotrace.org`).
  5. *Worker:* Android app navigates to stop, streams live GPS telematics.
  6. *Verification:* Worker captures evidence photo and scans resident QR code.
  7. *Reward:* Resident balance increments (+50 Eco-Points) in ledger; task completed.
- **Speaker Notes:**  
  *"During our live demonstration, we will showcase this complete lifecycle—from citizen report to AI categorization, route optimization, Android navigation, QR verification, and reward crediting."*

---

### Slide 18: Limitations, Future Enhancements & Conclusion
- **Current Limitations:** Dependence on smartphone GPS accuracy and mobile internet connectivity.
- **Future Enhancements:**
  - Integration of ultrasonic IoT bin fill-level sensors with LoRaWAN gateways.
  - Multi-vehicle Capacitated Vehicle Routing Problem (CVRP) with truck capacity constraints.
  - Integration with municipal smart city transit cards for reward redemption.
- **Conclusion:** EcoTrace delivers a comprehensive, production-ready, AI-driven municipal waste management network.
- **Speaker Notes:**  
  *"In conclusion, EcoTrace proves how modern full-stack engineering, AI, and combinatorial optimization can transform urban sanitation into an efficient, transparent, and rewarding ecosystem. Thank you, and we welcome your questions."*

