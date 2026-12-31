# EcoTrace – Comprehensive 50 Viva Examination Questions & Answers Bank

> **Course:** TYCS Semester 6 Major Project – University of Mumbai  
> **Project:** EcoTrace – AI-Powered Smart Waste Management & Recycling Network  
> **Scope:** Full-Stack Architecture, Python Flask, React, Kotlin Compose, Database, AI/ML, Route Optimization, Security & System Design

---

## Section 1: Project Overview, Objectives & Architecture (Q1 – Q10)

### Q1: What is EcoTrace and what core problem does it solve?
**Answer:** EcoTrace is an enterprise-grade smart municipal waste management and recycling network. It addresses the systemic inefficiencies of urban waste collection in metropolises like Mumbai: static unoptimized collection routes that waste fuel, redundant citizen complaints for the same garbage dump, lack of physical pickup verification, and low civic engagement in waste segregation.

### Q2: What is the high-level architecture of EcoTrace?
**Answer:** EcoTrace implements a decoupled **3-Tier Client-Server Architecture**:
1. **Presentation Tier:** A React 18 + Vite web single-page application for citizens and municipal administrators, and a native Kotlin Jetpack Compose Android app for sanitation drivers.
2. **Application Tier:** Python Flask RESTful API server coupled with Flask-SocketIO for bi-directional real-time vehicle telematics and alerts.
3. **Data Tier:** A normalized relational database (SQLite for local development, MySQL 8.0+ for production) containing 21 tables managed via SQLAlchemy 2.0 and Alembic migrations.

### Q3: What are the three primary user personas in the system?
**Answer:**
- **Resident (Citizen):** Files photo waste reports with GPS coordinates, monitors collection progress, presents QR codes for pickup verification, and redeems eco-rewards.
- **Sanitation Worker:** Navigates 2-Opt optimized collection routes, streams live GPS telematics via an Android Foreground Service, submits photographic evidence, and scans QR codes.
- **Municipal Administrator:** Oversees city-wide operations via a command dashboard, monitors live fleet movements on OpenStreetMap, optimizes routes, and reviews predictive hotspots.

### Q4: Why did you choose Python Flask for the backend over Django or Node.js?
**Answer:** Flask is a lightweight micro-framework offering explicit blueprint modularization, low memory footprint, and seamless interoperability with Python scientific libraries (NumPy, Pillow, scikit-learn). Django is excessively monolithic for a decoupled SPA/mobile architecture, while Node.js lacks native mature Python AI/ML ecosystem bindings.

### Q5: Why did you choose React + Vite for the web frontend?
**Answer:** React's component-driven architecture and Virtual DOM enable fast, modular UI rendering. Vite utilizes native browser ES modules (ESM) during development, providing sub-second server startup and instant Hot Module Replacement (HMR), producing highly optimized Rollup bundles for production.

### Q6: Why did you build the worker app as a native Kotlin Android app instead of using Flutter or React Native?
**Answer:** Sanitation fleet tracking demands continuous background GPS tracking via an Android **Foreground Service**, hardware-level camera access (CameraX) for tamper-proof evidence, and low-latency barcode scanning (ZXing). Native Kotlin with Jetpack Compose guarantees direct OS API access, battery optimization, and freedom from cross-platform bridge bottlenecks.

### Q7: What databases are supported in EcoTrace?
**Answer:** EcoTrace supports **SQLite 3** for zero-configuration offline academic grading and testing, and **MySQL 8.0+ / PostgreSQL** for enterprise production deployments. Because all interactions use SQLAlchemy ORM, the underlying database engine is completely interchangeable via the `DATABASE_URL` environment variable.

### Q8: How many database tables exist in the system and why?
**Answer:** There are **21 normalized relational tables** in Third Normal Form (3NF). This granularity ensures strict data integrity, historical audit logging (activities, evidence, location breadcrumbs), idempotent double-entry financial/points ledger accounting, and clear entity boundaries between users, vehicles, tasks, and routes.

### Q9: What is the role of SQLAlchemy in the backend?
**Answer:** SQLAlchemy is an Object-Relational Mapper (ORM) that maps Python classes to database tables. It automates query generation, enforces foreign key relationships and cascade rules, manages connection pooling, and prevents SQL injection attacks through automatic query parameterization.

### Q10: What is Alembic and why are database migrations important?
**Answer:** Alembic is a database migration tool for SQLAlchemy. It tracks schema modifications chronologically across 7 distinct migration revisions (`20261104_01` to `20261109_07`), enabling repeatable schema updates and rollbacks across development and production environments without data loss.

---

## Section 2: Backend, Python, Flask & Database (Q11 – Q20)

### Q11: What is the Application Factory Pattern and how is it used in EcoTrace?
**Answer:** The Application Factory Pattern initializes the Flask app inside a `create_app()` function rather than as a global singleton. This decouples configuration (development vs testing), allows isolated test client instantiation, and prevents circular import dependencies across blueprints and database models.

### Q12: How are Flask Blueprints organized in EcoTrace?
**Answer:** The application is divided into 13 modular blueprints under `app/routes/`: `auth_bp`, `reports_bp`, `duplicates_bp`, `admin_bp`, `admin_operations_bp`, `worker_bp`, `tracking_bp`, `routes_bp`, `qr_bp`, `rewards_bp`, `analytics_bp`, `notifications_bp`, and `api_bp`. Each manages a discrete domain with its own URL prefix (`/api/v1/*`).

### Q13: How does authentication and token generation work in EcoTrace?
**Answer:** EcoTrace uses stateless JSON Web Tokens (JWT) via `Flask-JWT-Extended`. When a user submits valid credentials, the server verifies the password using Werkzeug's `check_password_hash()` (PBKDF2-SHA256) and generates a signed HMAC-SHA256 token containing the user ID in the subject claim (`sub`) and role (`role`) in additional claims.

### Q14: How is Role-Based Access Control (RBAC) enforced in the API?
**Answer:** RBAC is enforced through custom Python decorators: `@jwt_required()` verifies token signature and expiration, while `@admin_required` or `@role_required(['admin', 'worker'])` inspects the decoded JWT role claim. If an unauthorized role attempts access, the decorator halts execution and returns HTTP 403 Forbidden.

### Q15: What is CORS and how is it configured in EcoTrace?
**Answer:** Cross-Origin Resource Sharing (CORS) is a browser security mechanism that blocks web pages from making requests to a different domain or port. EcoTrace uses `flask_cors.CORS` configured with `supports_credentials=True` on `/api/*` to allow the React development server on port 5173 to communicate seamlessly with Flask on port 5000.

### Q16: Explain how passwords are protected in the database.
**Answer:** Passwords are never stored in plaintext. When a user registers or updates their password, `generate_password_hash(password)` computes a one-way cryptographic hash using PBKDF2 (Password-Based Key Derivation Function 2) combined with HMAC-SHA256 and a random per-user salt with thousands of iterations.

### Q17: What is the difference between SQLite and MySQL in this project?
**Answer:** SQLite is a serverless, single-file embedded database ideal for development, automated testing, and offline grading. MySQL is a client-server relational database providing concurrent connections, row-level locking, and user privilege management suited for multi-user municipal production deployments.

### Q18: What is database normalization and does your schema adhere to 3NF?
**Answer:** Database normalization organizes tables to minimize data redundancy and dependency. EcoTrace conforms to Third Normal Form (3NF):
- 1NF: Atomic columns with unique primary keys.
- 2NF: No partial dependencies on composite keys.
- 3NF: No transitive functional dependencies (e.g., worker details reside in `worker_profiles`, not duplicated inside `assignments` or `vehicles`).

### Q19: How does the backend prevent SQL injection?
**Answer:** All database operations utilize SQLAlchemy ORM queries (e.g. `User.query.filter_by(email=email).first()`). SQLAlchemy strictly parameterizes all SQL statements, treating input strings as literal values rather than executable SQL code, making SQL injection impossible.

### Q20: How are file uploads (waste photos) handled securely?
**Answer:** Uploaded photos are inspected for permitted extensions (JPEG, PNG), sanitized using `werkzeug.utils.secure_filename` to prevent directory traversal attacks (`../`), assigned unique UUID filenames, and saved into a dedicated `uploads/` directory with file paths recorded in `waste_media`.

---

## Section 3: Web Frontend, React & State Management (Q21 – Q27)

### Q21: What is the Virtual DOM and why is it beneficial in React?
**Answer:** The Virtual DOM is an in-memory lightweight representation of the real browser DOM. When component state changes, React updates the Virtual DOM, calculates the minimal diff using its reconciliation algorithm, and batches the update to the real DOM, ensuring high performance during frequent updates.

### Q22: What React Hooks are used in EcoTrace and for what purposes?
**Answer:**
- `useState`: Manages localized component state (e.g. form inputs, active tabs, filter values).
- `useEffect`: Manages side-effects (e.g. fetching API data on mount, subscribing to WebSockets).
- `useCallback` / `useMemo`: Memoizes functions and heavy calculations to prevent unnecessary re-renders.
- `useContext`: Consumes global application state (`AuthContext`, `NotificationContext`).

### Q23: How does the React app handle client-side routing and protected routes?
**Answer:** The application uses `react-router-dom` v6. Protected routes are wrapped in an authorization component that inspects the stored JWT token. If unauthenticated, it redirects the browser to `/login`; if the user's role does not match, it restricts access to authorized sections.

### Q24: How is geospatial mapping implemented on the web frontend?
**Answer:** The web application uses **Leaflet** via `react-leaflet`. It loads open-source raster map tiles from OpenStreetMap, renders interactive marker pins for waste complaints, draws animated vector polylines for collection routes, and updates vehicle positions in real time.

### Q25: How does the web client communicate with the backend?
**Answer:** For transactional CRUD operations, the web client uses **Axios** with an HTTP interceptor that automatically attaches `Authorization: Bearer <token>` to outbound request headers. For live vehicle coordinates and alerts, it uses **Socket.IO Client** over persistent WebSockets.

### Q26: What is Tailwind CSS and why was it chosen?
**Answer:** Tailwind CSS is a utility-first CSS framework. Rather than writing custom CSS files with naming conflicts, styling is applied directly inside JSX using atomic classes. This produces a consistent design system, ensures responsiveness, and generates a minimal production stylesheet through dead-code purging.

### Q27: How does the application handle offline or failed network requests?
**Answer:** Axios response interceptors catch HTTP 401 Unauthorized errors and automatically clear invalid local tokens to redirect to login. For network dropouts, retry logic and user-friendly error banners alert the user rather than crashing the interface.

---

## Section 4: Mobile Android Architecture & Kotlin (Q28 – Q34)

### Q28: What is MVVM architecture and how is it implemented in the Android app?
**Answer:** MVVM (Model-View-ViewModel) separates UI from business logic:
- **Model:** Data classes, Room database entities, and Retrofit network repositories (`com.ecotrace.app.data`).
- **View:** Declarative Jetpack Compose UI screens (`LoginScreen`, `TaskListScreen`, `RouteScreen`, `QRScannerScreen`).
- **ViewModel:** Exposes reactive UI state via Kotlin `StateFlow` and handles business logic, surviving device orientation changes.

### Q29: What is Jetpack Compose and how does it differ from legacy Android XML?
**Answer:** Jetpack Compose is Android's modern declarative UI toolkit. Instead of writing imperative XML layouts and binding them via `findViewById()`, UI is defined in pure Kotlin composable functions (`@Composable`) that automatically re-compose when their underlying observable state changes.

### Q30: How does the Android app stream GPS location in the background without being killed?
**Answer:** It launches `LocationTrackingService` as a started **Android Foreground Service** displaying an ongoing notification in the status bar. This tells Android OS that the app is performing critical user-facing work, preventing the OS from terminating the process under Doze mode or background memory pressure.

### Q31: How is Google Play Services FusedLocationProviderClient configured?
**Answer:** The service configures a `LocationRequest` with `Priority.PRIORITY_HIGH_ACCURACY`, an interval of 5000 milliseconds (5 seconds), and a fastest interval of 2500 milliseconds (2.5 seconds), balancing precise vehicle tracking with battery conservation.

### Q32: What libraries are used for Camera and QR scanning in Android?
**Answer:**
- **CameraX:** Android Jetpack camera library used to capture post-collection photographic evidence.
- **ZXing ("Zebra Crossing"):** Embedded barcode and QR image analysis library used to scan the resident's verification QR code directly from the camera viewfinder.

### Q33: How does Retrofit handle authentication in the Android application?
**Answer:** Retrofit is configured with an OkHttp `Interceptor` that injects the stored JWT token into the `Authorization: Bearer <token>` header for all HTTP requests, and a logging interceptor for inspecting network requests during development.

### Q34: What is Kotlin Coroutines and StateFlow?
**Answer:** Coroutines provide lightweight, asynchronous, non-blocking concurrency for network calls and database access without freezing the main UI thread. `StateFlow` is a state-holder observable flow that emits current and new state updates to Compose collectors.

---

## Section 5: AI, Machine Learning & Geospatial Analytics (Q35 – Q40)

### Q35: What machine learning architecture is used for waste image classification?
**Answer:** The system uses **MobileNetV2**, an efficient convolutional neural network architecture featuring inverted residuals and linear bottlenecks. It processes images resized to $224 \times 224 \times 3$ and classifies them across 5 municipal categories (Plastic, Organic, Hazardous, Paper, Metal) with a softmax probability distribution.

### Q36: How does the AI fallback heuristic work when deep learning weights are unavailable?
**Answer:** The system implements an image processing fallback that converts the image to HSV/RGB color spaces, extracts color histograms and edge density features, and calculates class likelihoods using established municipal waste visual thresholds.

### Q37: How does duplicate waste report detection work mathematically?
**Answer:** It applies a 2-stage filter:
1. **Spatial Proximity:** Calculates the great-circle distance $d$ using the Haversine formula. Candidates with $d > 100\text{ meters}$ are discarded.
2. **Visual Similarity:** Computes 64-bit Difference Hash (dHash) on images and calculates the Hamming distance $D_H = \text{popcount}(h_1 \oplus h_2)$. If $D_H \le 10$ ($> 84\%$ perceptual similarity), the report is flagged as a duplicate.

### Q38: What is Difference Hashing (dHash) and why is it preferred over cryptographic hashes like MD5/SHA256 for images?
**Answer:** Cryptographic hashes (MD5, SHA256) exhibit the avalanche effect: changing a single pixel completely alters the output hash. Difference Hashing (dHash) resizes the image to $9 \times 8$ grayscale and compares adjacent pixel brightness ($P[x, y] > P[x+1, y]$), producing a perceptual fingerprint invariant to minor lighting, camera angle, and compression variations.

### Q39: What is the Haversine distance formula?
**Answer:** The Haversine formula calculates the distance between two latitude/longitude points on a sphere of radius $R \approx 6371\text{ km}$:
$$d = 2R \arcsin\left(\sqrt{\sin^2\left(\frac{\Delta \phi}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\Delta \lambda}{2}\right)}\right)$$
It provides accurate geodesic distances across urban coordinates.

### Q40: What are predictive waste accumulation hotspots?
**Answer:** Predictive hotspots are geographic zones forecasted to experience waste overflow in 48–72 hours. The engine analyzes historical reporting frequency, collection latency, and spatial density to assign risk levels (Low, Medium, Critical), enabling proactive dispatching.

---

## Section 6: Route Optimization & Real-Time Telematics (Q41 – Q45)

### Q41: What is the Traveling Salesperson Problem (TSP) in municipal logistics?
**Answer:** Given a central municipal depot and a set of collection stops, TSP finds the shortest Hamiltonian path visiting every stop exactly once and returning to the depot, minimizing total distance, transit duration, vehicle wear, and carbon emissions.

### Q42: What algorithm does EcoTrace use to solve the TSP?
**Answer:** It uses a hybrid combinatorial heuristic:
1. **Nearest Neighbour:** Greedily visits the closest unvisited stop at each step to construct an initial tour in $\mathcal{O}(n^2)$ time.
2. **2-Opt Local Search:** Iteratively untangles crossing edges by reversing sub-routes $(i+1, k)$ whenever $\Delta D < 0$, converging on a locally optimal route that saves 18–24% mileage.

### Q43: How does the 2-Opt edge swap work mathematically?
**Answer:** Given an edge pair $(u_i, u_{i+1})$ and $(u_k, u_{k+1})$, the difference in travel distance is:
$$\Delta D = (d(u_i, u_k) + d(u_{i+1}, u_{k+1})) - (d(u_i, u_{i+1}) + d(u_k, u_{k+1}))$$
If $\Delta D < 0$, replacing the edges reduces the overall route length, and the order of vertices between $i+1$ and $k$ is reversed.

### Q44: Why use WebSockets instead of HTTP polling for live vehicle tracking?
**Answer:** HTTP polling requires continuously establishing new TCP connections and sending redundant HTTP headers, resulting in high latency and server load. WebSockets maintain a single persistent, full-duplex TCP connection, allowing sub-second telematics streaming with minimal bandwidth overhead.

### Q45: How does room multiplexing work in Flask-SocketIO?
**Answer:** Flask-SocketIO partitions connected clients into logical "rooms":
- `admin_fleet`: Receives real-time GPS coordinate broadcasts from all active trucks.
- `user_{id}`: Receives personal status updates, collection alerts, and reward notifications.
This ensures clients only receive data relevant to their role and context.

---

## Section 7: Security, Cryptography & Scalability (Q46 – Q50)

### Q46: How does cryptographic QR verification prevent collection fraud?
**Answer:** Instead of static numbers, the QR token contains an HMAC-SHA256 signature calculated from the Task ID, creation timestamp, and a server master secret:
$$\text{Token} = \text{Base64}\left(TaskID \parallel Timestamp \parallel \text{HMAC-SHA256}_K(TaskID + Timestamp)\right)$$
When scanned, the server recomputes the signature. Verification fails if the token was tampered with, expired, or already completed.

### Q47: What is an HMAC-SHA256 and why is it secure?
**Answer:** A Hash-based Message Authentication Code combining a secret cryptographic key with the SHA-256 hash function. It guarantees data integrity and authenticity: an attacker cannot forge a valid token for an unvisited task without knowing the server secret key $K$.

### Q48: How does the double-entry reward ledger prevent duplicate point claims?
**Answer:** Rather than directly incrementing a balance column, every point credit creates an immutable row in `reward_transactions` with a unique constraint `UNIQUE(account_id, reference_key)`. If an attempt is made to award points twice for the same report or task, the database raises an integrity violation and aborts the transaction.

### Q49: How was the system tested and what were the verified results?
**Answer:** EcoTrace underwent testing across all four layers:
1. **Backend Tests:** 87 automated pytest unit and integration tests passing with 100% success rate in ~31 seconds.
2. **Frontend Build:** Vite production build compiling 2,477 modules with 0 errors.
3. **Android Build:** Gradle 8.7 compiling 13 dex files into `app-debug.apk` (19.7 MB).
4. **End-to-End API:** All 13 core modules verified with HTTP 200 responses.

### Q50: How would you scale this architecture to a city of 10 million residents with 5,000 garbage trucks?
**Answer:**
1. **Database Tier:** Migrate from single SQLite/MySQL to a distributed PostgreSQL cluster with PostGIS for spatial indexing, read replicas, and sharding by municipal ward.
2. **Message Broker:** Ingest 5,000 truck telematics streams (1,000 updates/sec) via Apache Kafka or Redis Pub/Sub to decouple ingestion from database writes.
3. **Microservices:** Decompose Flask blueprints into containerized Docker services running on Kubernetes (EKS/GKE).
4. **Caching & CDN:** Cache road network matrices in Redis and offload images to S3 with Cloudflare CDN caching.

