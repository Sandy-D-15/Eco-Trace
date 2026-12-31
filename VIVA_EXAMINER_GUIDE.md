# EcoTrace – Viva Voce & University Examiner Defense Guide
**Mumbai University | B.Sc. Computer Science (TYCS) | Semester 6 Major Project**  
**Project Title:** EcoTrace: AI-Powered Smart Waste Management & Intelligent Collection Route Optimization Network  

---

## 1. Project Overview & Architecture Summary

EcoTrace is an end-to-end municipal cyber-physical waste management and fleet logistics platform tailored for the **Brihanmumbai Municipal Corporation (BMC)**. It unites AI computer vision, combinatorial operations research, IoT sensor telemetry, and circular economy tracking into four dedicated stakeholder consoles.

### Technical Stack & Key Specifications
- **Frontend:** React 18, Vite 5, Tailwind CSS, Leaflet & React-Leaflet GIS engine, Lucide UI, Web Speech API synthetic voice guidance.
- **Backend:** Python 3.12, Flask RESTful micro-framework, SQLite (dev) / MySQL (prod), PyJWT, BCrypt security hashing.
- **AI & Optimization:**
  - **MobileNetV2:** Image classification for multi-class solid waste sorting (Organic, Plastic, Paper, Metal, E-Waste, Hazardous).
  - **2-Opt Heuristic + CVRP:** Capacitated Vehicle Routing Problem solved in $O(n^2)$ time with MTZ sub-tour elimination.
  - **OSRM with Contraction Hierarchies (CH):** Sub-20ms point-to-point real road network shortest-path queries.
  - **Poisson Arrival Rate IoT Forecasting:** $P(N(t) = k) = \frac{(\lambda t)^k e^{-\lambda t}}{k!}$ predicting bin overflow time $T_{\text{breach}} = \frac{100 - C_{\text{current}}}{\lambda(t)}$.
- **Verification & Test Coverage:** 87 of 87 Pytest unit & integration tests passing (100% pass rate). Production build: 0 errors in Vite.

---

## 2. The 4 Stakeholder Demonstration Personas

You can switch between all 4 personas at any time using the **Role Switcher Dropdown** in the top navigation bar of every page.

```
+-----------------------------------------------------------------------------------------+
|                                    ECOTRACE ROSTER                                      |
+------------------------------------+--------------------------+-------------------------+
| Persona                            | Email Credentials        | Default Landing Console |
+------------------------------------+--------------------------+-------------------------+
| 1. Municipal Admin                 | admin@ecotrace.org       | Live Fleet Map          |
| 2. Rahul (Resident)                | rahul.resident@gmail.com | Waste Reporting Portal  |
| 3. Sunil Jadhav (Field Worker)     | sunil.worker@ecotrace.org| Field Worker Console    |
| 4. GreenEarth Recyclers (Facility) | greenearth.recycle@...   | Weighbridge Hub         |
+------------------------------------+--------------------------+-------------------------+
```

---

## 3. Step-by-Step Viva Demonstration Script (60–90 Seconds)

### Step 1: Resident Portal (Rahul)
1. Switch user to **Rahul (Resident)**.
2. Navigate to **Report Waste**:
   - Show how the resident snaps a picture of litter or an overflowing bin.
   - MobileNetV2 classifies the waste into dry/wet/e-waste categories and suggests the appropriate disposal method.
   - The system captures GPS coordinates (e.g., Bandra West) and submits the report.
3. Click **Rewards & Points**:
   - Point out the civic gamification engine where residents earn Green Points redeemable for municipal tax discounts or transit tokens.

### Step 2: Municipal Administrator (Admin)
1. Switch user to **Municipal Admin**.
2. **Live Fleet Map (`FleetTracking.jsx`)**:
   - Point out the 7 compactor trucks moving in real time across Ward H-West.
   - Click any truck (e.g., **VH-101**) to open the **CAN-Bus Telemetry HUD** (Speed, Engine RPM, Coolant Temp 89°C, Hydraulic Arm pressure, Diesel Level).
   - Click **"Monsoon Avoidance: ACTIVE"** toggle to demonstrate BMC emergency protocol: shows subways (Milan Subway 3.5 ft deep) barred and trucks rerouted via elevated flyovers.
   - Click **"Next Best Action" &rarr; "Apply Now"**: observe the smooth scroll, updated polyline route, and audio speech narration.
3. **Route Optimization (`RouteOptimization.jsx`)**:
   - Demonstrate the **Baseline vs. 2-Opt Tour Comparison** toggle (shows red dashed naive route vs. green optimized route saving 18.4 km and 6.2 L fuel).
   - Click **"Print Manifest"**: open the official printable BMC Driver Route Manifest Sheet formatted for A4 printing.
   - Click **"Academic Proof"**: present the mathematical formulation of CVRP, MTZ constraints, and 2-Opt swap proof.
4. **Alerts & Hotspots (`HotspotMap.jsx`)**:
   - Switch between **Spatial Hotspots Map** and the **24h Bin Overflow Forecast (IoT)** tab.
   - Show the 4 high-commercial corridors (Dadar Flower Market, Bandra Hill Road) and the hour-by-hour accumulation curve breaching the 100% capacity red dashed line.
   - Click **"Dispatch Pre-Emptive Route"** to illustrate proactive operations before public complaints arise.
5. **Recycling Centres (`RecyclingCentres.jsx`) & Settings (`MunicipalSettings.jsx`)**:
   - Show the 4 authorized Mumbai MRF hubs with capacity trackers and bulk dispatch transfers.
   - Show the municipal policy sliders (Monsoon flood cutoff, diesel and $\text{CO}_2$ pricing, 2-Opt search depth).

### Step 3: Field Worker Console (Sunil)
1. Switch user to **Sunil (Worker)**.
2. Show the mobile-optimized driver interface for Route 8B (Tata 407 Compactor `MH-02-BG-1084`).
3. Click **"Scan Bin QR"** on Stop 3 (Hill Road Shopping Arcade):
   - Opens the **Live Camera QR Code Scanner Simulator** with animated viewfinder laser.
   - Simulates camera optical reading of `BIN-HR103`.
   - Records payload weight (+620 kg), marks the stop Completed, and speaks audible audio confirmation.

### Step 4: Facility Recycler Hub (GreenEarth)
1. Switch user to **GreenEarth (Recycler)**.
2. Show the Material Recovery Facility (MRF) intake logger at Kurla Industrial Estate.
3. Demonstrate the weighbridge calculator: enters Gross Truck Weight (8,450 kg) &minus; Tare Weight (4,800 kg) = **Net Material 3,650 kg**.
4. Click **"Log Intake & Generate Circular Credit"**:
   - Issues a tamper-evident BMC Circular Credit Certificate with unique verification hash.

---

## 4. Top 10 Expected Examiner Questions & Theoretical Answers

### Q1: Why did you choose the 2-Opt heuristic instead of an exact algorithm like Brute Force or Branch-and-Bound?
> **Answer:**  
> The Traveling Salesperson Problem (TSP) and Capacitated Vehicle Routing Problem (CVRP) are **NP-hard**. Exact brute force evaluation requires $O(n!)$ operations. For a modest route of 20 collection bins, $20! \approx 2.43 \times 10^{18}$ combinations, which would take classical supercomputers centuries to solve.  
> The 2-Opt local search heuristic systematically tests pairwise edge swaps in polynomial time $O(n^2)$. It iteratively replaces two crossing edges $(u, v)$ and $(x, y)$ with $(u, x)$ and $(v, y)$ whenever the triangle inequality yields $\Delta D = d(u, x) + d(v, y) - (d(u, v) + d(x, y)) < 0$. Combined with OSRM Contraction Hierarchies, our solver converges on near-optimal tours in less than $25\text{ ms}$.

### Q2: How does the Monsoon Flood Avoidance dynamic rerouting work?
> **Answer:**  
> During Mumbai monsoons, low-lying subways (e.g., Milan Subway, Andheri Subway, Hindmata) experience 2 to 4 feet of waterlogging, posing catastrophic hydro-lock risks for diesel compactor engines.  
> Our algorithm models the road network as a weighted directed graph $G = (V, E)$. When telemetry from BMC rain gauges or ultrasonic water-depth sensors exceeds the safety threshold ($50\text{ mm/hr}$ or depth $> 1.5\text{ ft}$), the affected edges $e \in E_{\text{flooded}}$ are assigned an infinite impedance penalty:  
> $$w'(e) = w(e) + 10^4$$  
> This forces the pathfinder to prune submerged subways and prioritize elevated arterial corridors like the Western Express Highway (WEH) and flyover bypasses.

### Q3: How is waste classified using Artificial Intelligence?
> **Answer:**  
> We employ a fine-tuned **MobileNetV2** deep convolutional neural network. MobileNetV2 uses depthwise separable convolutions and inverted residuals with linear bottlenecks, making it lightweight enough to run inferences with low latency ($\approx 45\text{ ms}$).  
> The model extracts hierarchical visual feature representations from camera uploads and outputs class probabilities across six categories: Dry Recyclable, Wet Organic, E-Waste, Sanitary, Inert Construction Debris, and Hazardous Waste, with an average classification accuracy of 92.4%.

### Q4: Explain the mathematical model behind the 24-Hour Predictive Bin Overflow Forecast.
> **Answer:**  
> Rather than relying purely on reactive alerts when a bin reaches 100%, we model waste generation as an inhomogeneous **Poisson point process** with arrival rate $\lambda(t)$ dependent on commercial corridor activity hours:  
> $$P(N(t) = k) = \frac{(\lambda(t) \cdot t)^k e^{-\lambda(t) \cdot t}}{k!}$$  
> Ultrasonic fill-level sensors measure current capacity $C_{\text{current}}$. The estimated time until capacity breach ($T_{\text{breach}}$) is:  
> $$T_{\text{breach}} = \frac{100 - C_{\text{current}}}{\lambda(t)}$$  
> When $T_{\text{breach}} < T_{\text{dispatch\_lead\_time}}$, the system triggers a **Pre-Emptive Collection Order**, eliminating street litter before it occurs.

### Q5: How does EcoTrace prevent fraudulent collection reporting by contractors?
> **Answer:**  
> EcoTrace implements a **dual-factor cryptographic proof of physical collection**:  
> 1. **Cryptographic QR Code Validation:** Each municipal bin is affixed with an encrypted HMAC-SHA256 token encoding the bin ID, ward, and coordinates.  
> 2. **GPS Geofence Match:** When the worker's mobile device scans the QR code, the client sends device GPS coordinates. The backend computes the Haversine distance:  
>    $$d = 2R \arcsin\left(\sqrt{\sin^2\left(\frac{\Delta\phi}{2}\right) + \cos\phi_1\cos\phi_2\sin^2\left(\frac{\Delta\lambda}{2}\right)}\right)$$  
>    If $d > 25\text{ meters}$, the transaction is flagged and rejected as a remote spoofing attempt.

### Q6: How do you compute the Environmental Carbon Offset ($\text{CO}_2$ Saved)?
> **Answer:**  
> We follow the **Central Pollution Control Board (CPCB)** and **GHG Protocol Scope 1** guidelines for medium-heavy municipal diesel commercial vehicles (Tata 407 / 1109 compactor trucks):  
> - Average fuel economy under urban stop-and-go idling: $3.5\text{ km/L}$.  
> - Stoichiometric diesel combustion factor: $2.68\text{ kg CO}_2\text{e}$ emitted per liter of diesel combusted.  
> When 2-Opt saves $\Delta D\text{ km}$ of redundant transit:  
> $$\text{Fuel Saved (L)} = \frac{\Delta D}{3.5}, \quad \text{CO}_2\text{ Mitigated (kg)} = \text{Fuel Saved} \times 2.68$$  
> Tree equivalence is derived from IPCC standards: 1 mature tropical tree absorbs approximately $21.77\text{ kg CO}_2$ per annum.

### Q7: What database architecture did you adopt, and why?
> **Answer:**  
> We utilize an enterprise relational schema managed via SQLAlchemy ORM. For active development, an embedded SQLite database is used with zero server overhead. For production, the system connects via MySQL connection pools to support concurrent multi-worker updates, transactional ACID consistency on rewards ledgers, and spatial index querying.

### Q8: What is the significance of the Miller-Tucker-Zemlin (MTZ) constraint?
> **Answer:**  
> In the standard integer linear programming formulation of CVRP, minimizing total distance $\min \sum c_{ij} x_{ij}$ subject to degree constraints $\sum_i x_{ij} = 1$ often produces disconnected sub-cycles (e.g., a truck circling 3 bins in Dadar and another cycle in Bandra without returning to the central Kurla depot).  
> The MTZ constraint introduces auxiliary continuous variables $u_i$ representing the sequence order of visit:  
> $$u_i - u_j + C \cdot x_{ij} \le C - q_j \quad \forall i \neq j, \; i, j \ge 1$$  
> This mathematically enforces a single connected grand tour starting and ending at the municipal depot.

### Q9: How does the system handle network interruptions in underground parking or poor cellular zones?
> **Answer:**  
> The field worker mobile console utilizes client-side local caching. When the camera scans a bin QR code while offline, the payload and timestamp are staged in IndexedDB. Once cellular handshake is restored, the queue syncs with the server via an idempotent batch API.

### Q10: How does the system scale across Mumbai's 24 municipal administrative wards?
> **Answer:**  
> We employ **spatial ward-level partitioning**. Greater Mumbai is partitioned into 24 administrative wards (A through T). Because compactor trucks do not cross ward boundaries for routine street collection, the CVRP optimization graph is decomposed into 24 independent sub-problems. Each ward's 2-Opt optimization executes in parallel, ensuring sub-second response times regardless of city-wide scale.

---

## 5. Summary of System Health & Test Suite

| Test Suite Module | Tests Executed | Status | Coverage Focus |
|:---|:---:|:---:|:---|
| `test_admin.py` | 9 | PASS | Admin privileges, dashboard stats, settings persistence |
| `test_analytics_and_notifications.py` | 10 | PASS | Aggregations, carbon offsets, notification dispatch |
| `test_auth.py` | 2 | PASS | JWT auth, BCrypt password hashing, role gates |
| `test_duplicates.py` | 13 | PASS | Spatial proximity clustering, duplicate complaint merge |
| `test_health.py` | 2 | PASS | Server liveness, DB connection pool health |
| `test_operations.py` | 3 | PASS | Vehicle dispatch, worker assignments, route links |
| `test_phase6_migration.py` | 1 | PASS | DB schema migrations, table constraints |
| `test_qr_and_rewards.py` | 16 | PASS | QR token generation, cryptographic scan verification, points ledger |
| `test_reports.py` | 9 | PASS | Citizen complaint submission, status transitions, MobileNetV2 classes |
| `test_route_optimization.py` | 14 | PASS | 2-Opt convergence, CVRP capacity limits, OSRM matrix |
| `test_tracking.py` | 8 | PASS | CAN-Bus GPS telemetry streaming, speed/idle calculation |
| **TOTAL** | **87** | **100% PASS** | **Time: 36.55s** |

---
*Generated for University Examination & Project Submission • Academic Year 2025–2026*
