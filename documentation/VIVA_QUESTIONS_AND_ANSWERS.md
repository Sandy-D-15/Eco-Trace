# EcoTrace – Viva Examination Questions & Comprehensive Answers

> **Course:** TYCS Semester 6 Major Project – University of Mumbai  
> **System:** EcoTrace (AI-Powered Smart Waste Management & Recycling Network)  
> **Format:** 30 Beginner / Conceptual Q&As + 10 Advanced Technical Q&As

---

## Part 1: Beginner & Conceptual Viva Questions (1–30)

### Q1: What is the main objective of project EcoTrace?
**Answer:** EcoTrace is an AI-powered smart municipal waste management and recycling network. It streamlines urban solid waste collection by enabling citizens to report waste accumulations with AI classification and duplicate detection, optimizing collection truck routes via TSP algorithms, providing live GPS fleet tracking, and enforcing on-site pickup verification using cryptographic QR codes and citizen rewards.

### Q2: What is the high-level architecture of EcoTrace?
**Answer:** EcoTrace uses a decoupled 3-tier client-server architecture:
1. **Presentation Tier:** A React + Vite web application for residents and administrators, and a native Kotlin Jetpack Compose Android app for sanitation workers.
2. **Application Tier:** Python Flask RESTful API server coupled with Flask-SocketIO for real-time bi-directional events.
3. **Data Tier:** A normalized relational database (SQLite for development, MySQL for production) managed through SQLAlchemy ORM and Alembic migrations.

### Q3: Why did you choose Python Flask instead of Django or Node.js?
**Answer:** Flask is a lightweight micro-framework that provides granular control over blueprint modularization, asynchronous WebSocket integration (Flask-SocketIO), and seamless interoperability with Python scientific/AI libraries such as NumPy, Pillow, and scikit-learn without the heavy monolithic overhead of Django.

### Q4: Why did you choose React with Vite for the frontend?
**Answer:** React's component-based reactive model allows modular UI development with efficient DOM reconciliation. Vite provides lightning-fast Hot Module Replacement (HMR) using native ES modules during development and produces highly optimized, tree-shaken Rollup bundles for production.

### Q5: Why is the worker application developed as a native Android app in Kotlin rather than a hybrid app?
**Answer:** Sanitation fleet tracking demands persistent background execution, high-accuracy GPS access via `FusedLocationProviderClient`, hardware camera control (CameraX) for tamper-proof evidence capture, and native barcode scanning (ZXing). A native Kotlin app with Jetpack Compose ensures optimal performance, low battery consumption, and access to Android Foreground Services that hybrid frameworks struggle to maintain reliably.

### Q6: What database is used in EcoTrace?
**Answer:** The project supports SQLite for lightweight local development and zero-configuration offline grading, and MySQL 8.0+ / PostgreSQL for production enterprise deployment. The database layer is abstracted via SQLAlchemy ORM, making the underlying engine interchangeable via configuration.

### Q7: How many database tables are implemented in the system?
**Answer:** The system features **21 normalized relational tables**: `users`, `waste_reports`, `vehicles`, `worker_profiles`, `waste_media`, `ai_predictions`, `duplicate_report_matches`, `collection_tasks`, `report_activities`, `assignments`, `collection_evidence`, `collection_activities`, `location_history`, `optimized_routes`, `optimized_route_stops`, `qr_codes`, `reward_accounts`, `qr_verifications`, `reward_transactions`, `notifications`, and `alembic_version`.

### Q8: What is SQLAlchemy and why is it used?
**Answer:** SQLAlchemy is an enterprise-grade Object Relational Mapper (ORM) for Python. It maps Python classes to database tables and instances to rows, enforces foreign key constraints and type safety, prevents SQL injection attacks through automatic parameter binding, and provides a database-agnostic query syntax.

### Q9: What is Alembic and what is its role in EcoTrace?
**Answer:** Alembic is a database migration tool for SQLAlchemy. It tracks the chronological evolution of the database schema across 7 distinct migration revisions (`20261104_01` to `20261109_07`), allowing developers to upgrade or rollback database structures without losing existing records.

### Q10: How does user authentication work in EcoTrace?
**Answer:** Authentication uses stateless JSON Web Tokens (JWT). When a user logs in with valid credentials, the server signs an HMAC-SHA256 JWT containing the user ID and role claim. Subsequent client requests include this token in the `Authorization: Bearer <token>` HTTP header. Passwords are saved using PBKDF2 hashing with salt.

### Q11: How is Role-Based Access Control (RBAC) enforced?
**Answer:** RBAC is enforced through custom Python decorators `@jwt_required()` and `@role_required(['admin', 'worker', 'resident'])`. Endpoints inspect the JWT claims; if a user attempts to access an endpoint outside their role, the server halts execution and returns HTTP 403 Forbidden.

### Q12: What are the three roles in EcoTrace and their responsibilities?
**Answer:**
1. **Resident (Citizen):** Reports waste, tracks complaint status, displays QR codes, and redeems eco-rewards.
2. **Sanitation Worker:** Toggles shifts, streams GPS telematics, follows optimized routes, captures photo evidence, and scans QR codes.
3. **Administrator:** Monitors fleet telematics in real time, generates TSP collection routes, inspects predictive hotspots, and manages municipal resources.

### Q13: How does a resident report waste in the application?
**Answer:** A resident logs in, navigates to "Report Waste", takes or uploads a photo, enters a title, severity level, and description, and pinpoints the location on an interactive Leaflet map. The browser's Geolocation API can automatically supply coordinates.

### Q14: What AI model is used for waste classification?
**Answer:** The system implements a lightweight MobileNetV2 convolutional neural network architecture tuned for fast inferencing, backed by an image processing heuristic fallback that analyzes color histograms and textures when deep weights are offline.

### Q15: What waste categories does the AI model detect?
**Answer:** Five standard municipal categories:
1. Organic / Wet Waste
2. Recyclable Plastics
3. Paper & Cardboard
4. Metal & Glass
5. Hazardous / Electronic Waste (E-Waste)

### Q16: How does duplicate report detection work?
**Answer:** When a report is filed, the system checks for existing active reports within a 100-meter radius using the Haversine formula. For candidates within range, it computes Difference Hashing (dHash) on the images. If the Hamming distance is $\le 10$, the report is flagged as a duplicate and linked to the primary report.

### Q17: What is the Haversine distance formula and why is it used?
**Answer:** The Haversine formula calculates the great-circle distance between two geographic coordinates on a sphere given their latitudes and longitudes. It is used in EcoTrace for spatial proximity checks in duplicate detection and as a fast fallback distance matrix calculator for route optimization.

### Q18: What is the Traveling Salesperson Problem (TSP) in municipal waste collection?
**Answer:** TSP seeks the shortest possible route that visits a set of collection points exactly once and returns to the municipal depot. In waste collection, solving this problem minimizes travel distance, fuel consumption, vehicle wear, and carbon emissions.

### Q19: What algorithms are used for route optimization in EcoTrace?
**Answer:** The system combines the **Nearest Neighbour** greedy heuristic to rapidly construct an initial feasible route, followed by **2-Opt local search refinement** to eliminate crossing paths and optimize total travel mileage.

### Q20: What is 2-Opt local search?
**Answer:** 2-Opt is an improvement heuristic that takes an initial route, removes two non-adjacent edges, reconnects the paths in the opposite direction, and checks if the new route is shorter. It repeats this swap iteratively until no further reduction in distance can be achieved.

### Q21: How does live vehicle tracking work?
**Answer:** The worker's Android device collects GPS coordinates every 5 seconds via `FusedLocationProviderClient` in a Foreground Service and sends them via HTTP or WebSocket. The Flask-SocketIO server broadcasts these coordinates to the `fleet_monitoring` room, updating the administrator's Leaflet map in real time.

### Q22: Why use WebSockets instead of HTTP polling?
**Answer:** HTTP polling involves continuous opening and closing of TCP connections and sending repeated HTTP headers, causing significant network overhead and server load. WebSockets provide a persistent, full-duplex TCP connection with minimal per-packet overhead, allowing sub-second telematics updates.

### Q23: What is an Android Foreground Service and why is it necessary?
**Answer:** A Foreground Service is an Android background task that displays an ongoing, persistent notification in the status bar. It tells the Android OS that the app is actively performing user-critical work (GPS telematics), preventing the OS from killing the process when the screen turns off or another app opens.

### Q24: How does cryptographic QR verification prevent fraud?
**Answer:** Instead of a static text code, the QR code contains an HMAC-SHA256 signature calculated from the Task ID, creation timestamp, and a server-side secret key. When the worker scans the code on-site, the server re-calculates the signature. If any character was altered or the code replayed after expiration, validation fails.

### Q25: What is HMAC-SHA256?
**Answer:** Hash-based Message Authentication Code using SHA-256 is a cryptographic construction that uses a shared secret key and a cryptographic hash function to verify both the data integrity and the authentic origin of a payload.

### Q26: What happens if a worker cannot scan a resident's QR code due to camera issues?
**Answer:** EcoTrace includes a manual fallback: the worker can tap "Enter Code Manually" in the Android app and input the 6-character task verification code, which is authenticated by the server against the task database.

### Q27: How does the resident reward system work?
**Answer:** Every verified collection automatically credits **50 Eco-Points** to the resident's reward account via an immutable double-entry ledger (`reward_transactions`). As points accumulate, residents advance through Bronze, Silver, Gold, and Platinum tiers.

### Q28: What are predictive hotspots in EcoTrace?
**Answer:** Predictive hotspots are geographic zones forecasted to experience waste accumulation or bin overflow within 48 to 72 hours. The engine uses historical reporting frequency, collection velocity, and spatial density clustering to alert administrators proactively.

### Q29: How many automated tests exist and what is the test pass rate?
**Answer:** EcoTrace features **87 automated backend tests** written using Pytest, covering all 11 core functional modules. The test pass rate is **100% (87 passed in ~31 seconds)**.

### Q30: What tools and commands are needed to run the project?
**Answer:**
- **Backend:** Python 3.12, `pip install -r requirements.txt`, `python run.py` (runs at `localhost:5000`).
- **Web:** Node.js v18+, `npm install`, `npm run dev` (runs at `localhost:5173`).
- **Android:** Android Studio / JDK 21, `.\gradlew.bat assembleDebug` generates `app-debug.apk`.

---

## Part 2: Advanced & Challenging Technical Questions (31–40)

### Q31: Explain the mathematical formulation and time complexity of your TSP Nearest Neighbour + 2-Opt route optimizer.
**Answer:**
- **Formulation:** Given a complete graph $G=(V, E)$ where vertices $V = \{v_0, v_1, \dots, v_n\}$ represent the municipal depot $v_0$ and $n$ collection stops, with cost matrix $C_{ij}$ representing road network travel distance. The objective is to find a permutation $\pi$ that minimizes total cost:
  $$\min \sum_{i=0}^{n-1} C_{\pi(i), \pi(i+1)} + C_{\pi(n), \pi(0)}$$
- **Nearest Neighbour:** Starts at depot $v_0$, greedily selects the unvisited node $v_j$ with $\min C_{current, j}$. This operates in $\mathcal{O}(n^2)$ time.
- **2-Opt Local Search:** Takes the initial tour and iteratively checks pairs of non-adjacent edges $(u_i, u_{i+1})$ and $(u_k, u_{k+1})$. The tour change $\Delta C$ is computed:
  $$\Delta C = (C_{u_i, u_k} + C_{u_{i+1}, u_{k+1}}) - (C_{u_i, u_{i+1}} + C_{u_k, u_{k+1}})$$
  If $\Delta C < 0$, the sub-path between $i+1$ and $k$ is reversed. Each 2-opt pass evaluates $\mathcal{O}(n^2)$ pairs. Over $k$ iterations, time complexity is $\mathcal{O}(k \cdot n^2)$. Because municipal dispatches typically range from $10$ to $50$ stops per shift, this runs in under 200 milliseconds while achieving within $5-8\%$ of global optimality.

### Q32: How do you prevent Android 14 Doze mode and background execution limits from killing your location tracking service?
**Answer:** In Android 8.0+ (API 26) and tightened in Android 14 (API 34), background execution limits restrict apps from requesting location without an active window. We resolve this by:
1. Declaring `FOREGROUND_SERVICE` and `FOREGROUND_SERVICE_LOCATION` permissions in `AndroidManifest.xml`.
2. Launching `LocationTrackingService` as a started Foreground Service with `startForeground(NOTIFICATION_ID, notification)`.
3. Specifying `android:foregroundServiceType="location"` in the manifest.
4. Using Google Play Services `FusedLocationProviderClient` with `LocationRequest.Builder(Priority.PRIORITY_HIGH_ACCURACY, 5000L).setMinUpdateIntervalMillis(2500L)`.
5. Holding a partial wake lock (`PowerManager.PARTIAL_WAKE_LOCK`) only during active network transmissions to ensure battery efficiency while preventing deep Doze CPU suspension.

### Q33: How do you prevent replay attacks and token forgery in your QR verification mechanism?
**Answer:**
- **Payload Composition:** The QR code string is generated as:
  $$\text{Payload} = \text{Base64}\left(TaskID \parallel Timestamp \parallel \text{HMAC-SHA256}_{K}(TaskID + Timestamp)\right)$$
  where $K$ is a cryptographically random 256-bit server master secret stored in environment variables.
- **Forgery Prevention:** A malicious party cannot forge a valid signature for an arbitrary $TaskID$ because HMAC-SHA256 is computationally infeasible to break without knowing secret key $K$.
- **Replay Attack Prevention:** When scanned, the server checks:
  1. Current time versus the token timestamp; if $(T_{now} - T_{token}) > \text{EXPIRY\_WINDOW}$ (e.g. 2 hours), the token is rejected.
  2. The database checks if $TaskID$ has already transitioned to `completed`.
  3. The `qr_verifications` table records every scan attempt; once a valid scan succeeds, the QR token record is permanently deactivated (`is_active = False`).

### Q34: Explain the difference between Difference Hash (dHash) and Perceptual Hash (pHash) for image de-duplication and why Hamming distance is computed.
**Answer:**
- **dHash (Difference Hash):** Converts the image to grayscale, resizes it to $9 \times 8$ pixels ($72$ pixels total), and compares adjacent pixels horizontally ($P[x, y] > P[x+1, y]$). This generates $8 \times 8 = 64$ boolean values, packed into a 64-bit integer. It is extremely fast ($\mathcal{O}(1)$ bitwise operations) and tracks relative gradients.
- **pHash (Perceptual Hash):** Resizes to $32 \times 32$, computes the 2D Discrete Cosine Transform (DCT) to extract low-frequency spatial patterns, and compares the top $8 \times 8$ DCT coefficients against their median value to generate a 64-bit hash. It is resilient to minor rotations and contrast adjustments.
- **Hamming Distance:** Defined as the number of bit positions in which two binary strings differ:
  $$D_H(h_1, h_2) = \text{popcount}(h_1 \oplus h_2)$$
  Using XOR ($\oplus$) followed by bitwise popcount executes in a single CPU instruction cycle. A Hamming distance of $\le 10$ out of 64 bits represents $> 84\%$ perceptual similarity, reliably identifying identical waste piles taken from slightly different smartphone angles.

### Q35: How does your backend handle concurrent telematics streams from multiple fleet vehicles without blocking the WSGI event loop?
**Answer:** A standard synchronous WSGI server (like default Flask or Gunicorn with sync workers) would block a worker process while handling a persistent WebSocket connection, causing rapid socket exhaustion. EcoTrace resolves this by deploying **Flask-SocketIO with an asynchronous networking core** (such as `gevent` or `eventlet` greenlets in production, or standard threading during development). Greenlets provide cooperative multitasking: when a WebSocket connection is idle or waiting for I/O, execution yields to other greenlets. Telematics packets are parsed, appended to an in-memory queue, and committed to SQLite/MySQL via SQLAlchemy in batched transactions, keeping request-response latency under 15ms.

### Q36: Explain the mathematical model behind the waste accumulation and hotspot prediction engine.
**Answer:** Hotspot risk modeling uses spatio-temporal kernel density and historical accumulation velocity. For any geographical region $R$:
1. **Spatial Clustering:** Historical report coordinates are clustered using DBSCAN with a spatial threshold $\epsilon = 250\text{ meters}$ and minimum samples $MinPts = 3$.
2. **Accumulation Velocity ($V_{acc}$):** Calculated as the rate of verified waste tonnage generated per unit time over the past $W$ days:
   $$V_{acc} = \frac{\sum_{i=1}^{M} w_i}{\Delta t}$$
3. **Turnaround Latency ($T_{serv}$):** Mean elapsed duration between report creation and verified worker collection.
4. **Projected Fill Metric ($F_{proj}$):** For a projection window $\tau = 48\text{ hours}$:
   $$F_{proj} = C_{current} + (V_{acc} \times \tau)$$
   If $F_{proj} \ge 0.85 \times \text{Capacity}_{threshold}$, the cluster is classified as **Critical Risk**, prompting automated route scheduling before physical overflow occurs.

### Q37: How did you handle schema evolution across 7 Alembic revisions and ensure zero downtime / no data loss?
**Answer:** Schema modifications followed an incremental, additive migration philosophy:
1. Revisions `20261104_01` through `20261109_07` introduced new tables and non-breaking nullable columns with defaults (e.g. `is_duplicate = Column(Boolean, default=False)`).
2. Existing columns were never renamed or dropped in-place, which prevents breaking active backend queries.
3. Foreign key constraints were established with explicit `ON DELETE CASCADE` or `ON DELETE SET NULL` semantics.
4. During testing, before running any schema migration, `ecotrace.db` was backed up. Schema state was verified by querying `sqlite_master` and Alembic's `alembic_version` table.

### Q38: How does double-entry bookkeeping in your `reward_transactions` table prevent double-spending or race condition exploits?
**Answer:** Rather than simply incrementing an integer column in `users` or `reward_accounts`, every balance modification creates an immutable row in `reward_transactions` with fields: `account_id`, `task_id`, `transaction_type` (`credit`/`debit`), `points`, and `timestamp`.
- The database enforces a `UNIQUE(account_id, task_id)` constraint for credit operations, guaranteeing that no collection task can ever award points twice.
- Account balance calculations are verified inside a database transaction:
  $$\text{Balance} = \sum \text{Credits} - \sum \text{Debits}$$
- If a redemption request exceeds the confirmed ledger sum, the transaction aborts with an integrity rollback.

### Q39: What is the difference between client-side rendering (React) and server-side rendering, and why is Vite preferred over Create React App?
**Answer:**
- **CSR vs. SSR:** Server-Side Rendering (SSR) compiles HTML on each HTTP request on the server. Client-Side Rendering (CSR with React SPA) downloads a lightweight HTML skeleton and JavaScript bundle once; all subsequent UI transitions, map panning, and data fetching occur asynchronously via REST/WebSockets without full-page reloads. For a real-time fleet dashboard with constant live updates, CSR minimizes server CPU utilization.
- **Vite vs. Create React App (CRA):** CRA relies on Webpack, which bundles the entire codebase before starting the development server, leading to slow startup times (often 30–60s on large apps). Vite leverages native browser ES Modules (ESM) during development, compiling only the files currently requested by the browser, achieving sub-second server startup and instant hot module replacement.

### Q40: If this system were scaled to a city of 10 million residents with 5,000 garbage trucks, how would you re-architect the data and real-time tiers?
**Answer:**
1. **Database Sharding & Read Replicas:** Migrate from SQLite/single-instance MySQL to a distributed PostgreSQL cluster with PostGIS extension for spatial queries. Implement database sharding partitioned by municipal wards and read-replicas for analytics and reporting queries.
2. **Distributed Message Broker (Kafka / Redis Streams):** Ingest 5,000 trucks emitting telemetry every 5 seconds (1,000 packets/sec) through an Apache Kafka or Redis Pub/Sub cluster to decouple telematics ingestion from database writes.
3. **Microservices Decomposition:** Split the Flask monolithic blueprints into independent microservices: Auth Service, Ingestion/Reporting Service, Telematics Ingestion Service, and Routing Optimization Engine running as containerized workloads on Kubernetes (EKS/GKE).
4. **Distributed Route Optimization:** Replace in-process 2-Opt with a distributed VRP cluster running VROOM or Google OR-Tools with road matrix caching in Redis.
5. **CDN & Object Storage:** Offload photos and static assets to Amazon S3 / Google Cloud Storage fronted by Cloudflare CDN.

