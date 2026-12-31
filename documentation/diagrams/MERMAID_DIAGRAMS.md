# EcoTrace – System Diagrams Specification (Mermaid)

> **Course:** TYCS Semester 6 Major Project – University of Mumbai  
> **System:** EcoTrace (AI-Powered Smart Waste Management & Recycling Network)

---

## 1. Overall System Architecture Diagram

```mermaid
flowchart TD
    subgraph Presentation_Tier ["Presentation Tier"]
        CitizenWeb["Citizen Web Portal (React + Vite)"]
        AdminWeb["Admin Command Center (React + Vite)"]
        WorkerApp["Worker Android App (Kotlin + Compose)"]
    end

    subgraph Application_Tier ["Application Tier (Flask + Socket.IO)"]
        APIGateway["REST API Controllers & Blueprints"]
        AuthRBAC["JWT Auth & RBAC Security Engine"]
        RealtimeEngine["Flask-SocketIO Real-time Engine"]
        
        subgraph Domain_Services ["Domain Intelligence Services"]
            AIClassifier["AI Waste Classifier (MobileNetV2)"]
            DuplicateDetector["Duplicate Detection (dHash + Haversine)"]
            RouteOptimizer["Route Optimizer (TSP 2-Opt)"]
            QREngine["Cryptographic QR Signer (HMAC-SHA256)"]
            HotspotPredictor["Hotspot Predictor (Temporal Density)"]
            RewardLedger["Reward Transaction Engine"]
        end
    end

    subgraph Data_Tier ["Data Tier (Relational DB & Storage)"]
        Database[("SQLAlchemy Database (21 Normalized Tables)")]
        MediaStorage[("Media Storage (Photos & Signatures)")]
    end

    CitizenWeb -->|HTTPS / REST| APIGateway
    AdminWeb -->|HTTPS / REST| APIGateway
    WorkerApp -->|HTTPS / REST| APIGateway

    AdminWeb <-->|WebSockets| RealtimeEngine
    WorkerApp <-->|WebSockets| RealtimeEngine

    APIGateway --> AuthRBAC
    APIGateway --> Domain_Services
    RealtimeEngine --> APIGateway

    Domain_Services --> Database
    Domain_Services --> MediaStorage
```

---

## 2. System Use Case Diagram

```mermaid
flowchart LR
    subgraph Actors
        Resident["Resident (Citizen)"]
        Worker["Sanitation Worker"]
        Admin["Municipal Administrator"]
    end

    subgraph EcoTrace_System ["EcoTrace Core Use Cases"]
        UC1["Register / Login"]
        UC2["Submit Waste Report with Photo & GPS"]
        UC3["View Report Status & Live Updates"]
        UC4["Present Verification QR Code"]
        UC5["View Eco-Points & Rewards"]
        
        UC6["Toggle Shift On/Off Duty"]
        UC7["Stream Live GPS Telematics"]
        UC8["Navigate Optimized Collection Route"]
        UC9["Capture After-Collection Photo Evidence"]
        UC10["Scan & Verify Resident QR Code"]

        UC11["Monitor Fleet & Real-Time GPS Map"]
        UC12["Review AI Classifications & Duplicates"]
        UC13["Generate TSP Optimized Collection Routes"]
        UC14["Inspect Predictive Accumulation Hotspots"]
        UC15["Manage Vehicles, Workers & Municipal KPIs"]
    end

    Resident --> UC1
    Resident --> UC2
    Resident --> UC3
    Resident --> UC4
    Resident --> UC5

    Worker --> UC1
    Worker --> UC6
    Worker --> UC7
    Worker --> UC8
    Worker --> UC9
    Worker --> UC10

    Admin --> UC1
    Admin --> UC11
    Admin --> UC12
    Admin --> UC13
    Admin --> UC14
    Admin --> UC15
```

---

## 3. Data Flow Diagram: Level 0 (Context Diagram)

```mermaid
flowchart TD
    Resident["Resident (Citizen)"]
    Worker["Sanitation Worker"]
    Admin["Municipal Administrator"]
    System["EcoTrace Central Core System"]

    Resident -->|"Submit Waste Photo & Geolocation"| System
    System -->|"Status Updates, QR Code & Reward Points"| Resident

    Worker -->|"GPS Telematics, Evidence Photo & QR Scan"| System
    System -->|"Assigned Tasks & Turn-by-Turn Route Navigation"| Worker

    Admin -->|"Route Dispatch, Fleet Assignment & System Parameters"| System
    System -->|"Fleet Map, Analytical Heatmaps & Hotspot Forecasts"| Admin
```

---

## 4. Data Flow Diagram: Level 1 (Decomposition)

```mermaid
flowchart TD
    Resident["Resident"]
    Worker["Worker"]
    Admin["Admin"]

    P1["1.0 Authentication & User Profile Management"]
    P2["2.0 Waste Reporting & AI Classification"]
    P3["3.0 Task Management & Route Optimization"]
    P4["4.0 Telematics & Live Fleet Tracking"]
    P5["5.0 Collection Verification & Evidence"]
    P6["6.0 Reward Ledger & Notifications"]

    D1[("Users Store")]
    D2[("Reports & Media Store")]
    D3[("Tasks & Routes Store")]
    D4[("Location History Store")]
    D5[("QR & Evidence Store")]
    D6[("Rewards & Notifications Store")]

    Resident --> P1
    Worker --> P1
    Admin --> P1
    P1 <--> D1

    Resident --> P2
    P2 <--> D2

    Admin --> P3
    P3 <--> D3
    P3 --> Worker

    Worker --> P4
    P4 <--> D4
    P4 --> Admin

    Worker --> P5
    P5 <--> D5

    P5 --> P6
    P6 <--> D6
    P6 --> Resident
```

---

## 5. Flowchart: Citizen Waste Reporting & AI Analysis

```mermaid
flowchart TD
    Start(["Start: Citizen Reports Waste"]) --> CapturePhoto["Capture or Select Waste Photo"]
    CapturePhoto --> GetLocation["Retrieve Geolocation (GPS / Map Pin)"]
    GetLocation --> EnterDetails["Enter Title, Severity & Category Hint"]
    EnterDetails --> SubmitReport["Submit Multipart Form to API"]
    
    SubmitReport --> AIClassification["AI Inference: MobileNetV2 Classifier"]
    AIClassification --> ComputeHash["Compute Perceptual Image Hash (dHash)"]
    ComputeHash --> QueryNearby["Query Existing Reports within 100m Radius"]
    
    QueryNearby --> CheckDuplicate{"Hamming Distance <= 10 ?"}
    CheckDuplicate -- "Yes" --> MarkDuplicate["Flag as Duplicate & Link to Parent Report"]
    CheckDuplicate -- "No" --> CreateTask["Create Primary Waste Report Record"]
    
    MarkDuplicate --> NotifyResident["Notify Resident: Linked to Existing Report"]
    CreateTask --> GenerateTask["Generate Pending Collection Task & QR Secret"]
    GenerateTask --> PushNotification["Notify Municipal Admin Dashboard"]
    
    NotifyResident --> End(["End"])
    PushNotification --> End
```

---

## 6. Flowchart: Worker Route Navigation & QR Verification

```mermaid
flowchart TD
    Start(["Start: Worker On Duty"]) --> ViewRoute["View Dispatched Optimized Route"]
    ViewRoute --> StartNav["Start Turn-by-Turn Navigation to Stop i"]
    StartNav --> ForegroundGPS["Foreground Service Streams Live GPS"]
    ForegroundGPS --> ArriveAtStop["Worker Arrives at Collection Site"]
    
    ArriveAtStop --> CaptureEvidence["Capture Post-Collection 'After' Photo"]
    CaptureEvidence --> WeighWaste["Input Collected Waste Weight (kg)"]
    WeighWaste --> ScanQR["Scan Resident QR Code via Camera"]
    
    ScanQR --> CheckSignature{"Valid HMAC-SHA256 Signature?"}
    CheckSignature -- "No" --> ManualFallback{"Enter Task Code Manually?"}
    ManualFallback -- "No" --> RejectCollection["Alert Worker: Invalid QR Signature"]
    ManualFallback -- "Yes" --> ServerVerify["Verify Task Code with Server"]
    
    ServerVerify --> VerificationSuccess["Mark Collection Verified"]
    CheckSignature -- "Yes" --> VerificationSuccess
    
    VerificationSuccess --> UploadEvidence["Upload Evidence & Complete Stop"]
    UploadEvidence --> CreditReward["Credit 50 Eco-Points to Resident Account"]
    CreditReward --> NextStop{"More Stops in Route?"}
    
    NextStop -- "Yes" --> NextWaypoint["Advance to Stop i + 1"]
    NextWaypoint --> StartNav
    NextStop -- "No" --> CompleteRoute["Mark Route Completed & Return to Depot"]
    RejectCollection --> ArriveAtStop
    CompleteRoute --> End(["End"])
```

---

## 7. Sequence Diagram: Report Submission to Reward Allocation

```mermaid
sequenceDiagram
    autonumber
    actor Resident as Resident
    participant Web as Web Citizen Portal
    participant API as Flask REST API
    participant AI as AI & Duplicate Engine
    participant DB as Relational Database
    participant Admin as Municipal Admin Web
    actor Worker as Sanitation Worker
    participant Mobile as Android Worker App
    participant Socket as Flask-SocketIO

    Resident->>Web: Uploads Waste Photo & Lat/Lng
    Web->>API: POST /api/reports (Multipart)
    API->>AI: Classify Image & Calculate dHash
    AI-->>API: Predicted Category: Plastic (0.92), Unique
    API->>DB: INSERT into waste_reports, collection_tasks, qr_codes
    DB-->>API: Task Created (ID: 5)
    API->>Socket: Emit 'new_report' event
    Socket-->>Admin: Real-time Notification on Dashboard

    Admin->>API: POST /api/routes/optimize (Task: 5)
    API->>DB: INSERT into optimized_routes, optimized_route_stops
    API->>Socket: Emit 'route_dispatched' to worker_1
    Socket-->>Mobile: Route Available Push Notification

    Worker->>Mobile: Selects Route & Starts Navigation
    Mobile->>API: POST /api/tracking/location (Stream GPS)
    API->>Socket: Broadcast 'location_update' to fleet_monitoring
    Socket-->>Admin: Truck Icon Moves on Map

    Worker->>Mobile: Arrives at site, captures after-photo
    Resident->>Web: Opens report & shows QR Code
    Worker->>Mobile: Scans Resident QR Code
    Mobile->>API: POST /api/qr/verify (Token + GPS + Evidence Photo)
    API->>DB: Validate HMAC, Update task status = 'completed'
    API->>DB: INSERT into reward_transactions (+50 points)
    API->>Socket: Emit 'reward_credited' to user
    Socket-->>Web: Toast Notification: +50 Points Added!
    API-->>Mobile: Verification Confirmed (200 OK)
```

---

## 8. Entity Relationship Diagram (ERD - 21 Relational Tables)

```mermaid
erDiagram
    users ||--o{ waste_reports : "submits"
    users ||--o| worker_profiles : "has"
    users ||--o| reward_accounts : "owns"
    users ||--o{ notifications : "receives"
    users ||--o{ assignments : "assigns"
    
    waste_reports ||--o{ waste_media : "contains"
    waste_reports ||--o{ ai_predictions : "evaluated_by"
    waste_reports ||--o{ duplicate_report_matches : "matched_in"
    waste_reports ||--o{ collection_tasks : "spawns"
    waste_reports ||--o{ report_activities : "logs"

    vehicles ||--o{ worker_profiles : "assigned_to"
    vehicles ||--o{ assignments : "utilized_in"
    vehicles ||--o{ location_history : "tracks"
    vehicles ||--o{ optimized_routes : "executes"

    worker_profiles ||--o{ assignments : "works_on"
    worker_profiles ||--o{ collection_evidence : "submits"
    worker_profiles ||--o{ collection_activities : "performs"
    worker_profiles ||--o{ location_history : "generates"
    worker_profiles ||--o{ optimized_routes : "navigates"
    worker_profiles ||--o{ qr_verifications : "verifies"

    collection_tasks ||--o{ assignments : "assigned_via"
    collection_tasks ||--o{ collection_evidence : "proven_by"
    collection_tasks ||--o{ collection_activities : "tracked_by"
    collection_tasks ||--o{ optimized_route_stops : "scheduled_in"
    collection_tasks ||--o| qr_codes : "secured_by"
    collection_tasks ||--o{ reward_transactions : "triggers"

    optimized_routes ||--o{ optimized_route_stops : "sequences"
    qr_codes ||--o{ qr_verifications : "validated_in"
    reward_accounts ||--o{ reward_transactions : "records"
```

---

## 9. Live GPS Tracking & Socket.IO Notification Architecture

```mermaid
flowchart LR
    subgraph Mobile_Client ["Mobile Client (Android)"]
        GPSDriver["FusedLocationProviderClient"]
        ForegroundService["LocationTrackingService"]
        RetrofitClient["Retrofit / SocketIO Client"]
        GPSDriver --> ForegroundService --> RetrofitClient
    end

    subgraph Server_Cluster ["Central Flask Server"]
        SocketServer["Flask-SocketIO Server"]
        RoomManager["Room Multiplexer (fleet_monitoring)"]
        DBWriter["Async Telematics Ingestion & DB Commit"]
        SocketServer --> RoomManager
        SocketServer --> DBWriter
    end

    subgraph Web_Supervisor ["Admin Web Supervisor"]
        LeafletMap["Interactive Leaflet Map"]
        VehicleMarker["Dynamic Animated Vehicle Marker"]
        BreadcrumbPolyline["Historical Trail Polyline"]
        LeafletMap --> VehicleMarker
        LeafletMap --> BreadcrumbPolyline
    end

    RetrofitClient -->|Emit: location_update| SocketServer
    RoomManager -->|Broadcast: location_update| LeafletMap
    DBWriter -->|Commit| LocationHistoryTable[("location_history Table")]
```

