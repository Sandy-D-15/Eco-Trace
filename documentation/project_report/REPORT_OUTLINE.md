# University of Mumbai – Major Project Report Outline

> **Academic Program:** Bachelor of Science in Computer Science (B.Sc. C.S.)  
> **Course:** USCS606 – Project Implementation (Semester VI)  
> **Project Title:** EcoTrace: AI-Powered Smart Waste Management & Recycling Network with Intelligent Collection Route Optimization and Live Vehicle Tracking  
> **Academic Year:** 2025–2026

---

## Preliminary Pages (As per University Guidelines)
- Title Page / Cover Page
- Certificate of Authenticity (College / Department Letterhead)
- Declaration of Originality by Candidates
- Acknowledgements & Dedication
- Abstract / Executive Summary
- Table of Contents
- List of Figures
- List of Tables
- List of Abbreviations & Acronyms

---

## Chapter 1: Introduction & Problem Definition
- 1.1 Background of Urban Solid Waste Management in Indian Metropolises
- 1.2 Motivation: Municipal Challenges, Irregular Dispatches, and Unsegregated Waste
- 1.3 Problem Statement & Core Objectives of EcoTrace
- 1.4 Scope and Boundaries of the Proposed System
- 1.5 Organization of the Project Report

## Chapter 2: Literature Review & State-of-the-Art
- 2.1 Survey of Existing Municipal Waste Collection Systems (Swachh Bharat, BMC, Smart City initiatives)
- 2.2 Comparative Study of Contemporary Waste Tracking Solutions
- 2.3 Computer Vision & Deep Learning in Automated Waste Classification
- 2.4 Perceptual Image Hashing and Spatio-Temporal De-duplication Techniques
- 2.5 Combinatorial Route Optimization in Municipal Logistics (Vehicle Routing Problem & TSP)
- 2.6 Summary of Research Gaps Identified

## Chapter 3: Software Requirements Specification (SRS)
- 3.1 User Characteristics & Personas (Citizens, Sanitation Workers, Municipal Administrators)
- 3.2 Functional Requirements (FR-01 to FR-13 covering all 13 modules)
- 3.3 Non-Functional Requirements (Performance, Scalability, Security, Usability, Maintainability)
- 3.4 Hardware Requirements (Server, Client Web Browser, Mobile Android Device)
- 3.5 Software Requirements (Operating Systems, Python 3.12, Node.js, Android SDK, SQLite/MySQL)

## Chapter 4: Feasibility Study & Project Management
- 4.1 Technical Feasibility (Technology stack compatibility, open-source libraries, OSRM/OpenStreetMap)
- 4.2 Operational Feasibility (Civic adoption, user-friendly mobile UX for drivers)
- 4.3 Economic & Financial Feasibility (Cost-benefit analysis, open-source vs. commercial fleet software)
- 4.4 Schedule & Milestone Feasibility (Phased Agile engineering model from Phase 1 to Phase 11)

## Chapter 5: System Architecture & Structural Design
- 5.1 High-Level 3-Tier Client-Server Architecture
- 5.2 Application Factory Pattern & Flask REST API Blueprint Modularization
- 5.3 Web Frontend Architecture (React 18, Vite, React Router, Context API)
- 5.4 Native Android Mobile Architecture (Kotlin, Jetpack Compose, MVVM, Retrofit)
- 5.5 Asynchronous Real-Time Event Architecture (WebSockets via Flask-SocketIO)
- 5.6 Unified Data Flow Diagrams (Context Level 0, Level 1, and Level 2 DFDs)

## Chapter 6: Database Design & Entity Modeling
- 6.1 Conceptual Modeling & Entity-Relationship (ER) Diagram
- 6.2 Relational Schema Specifications (Detailed analysis of all 21 normalized tables)
- 6.3 Normalization Analysis (1NF, 2NF, and 3NF conformance)
- 6.4 Data Integrity, Foreign Key Constraints, and Indexing Strategies
- 6.5 Schema Versioning & Alembic Migration Management

## Chapter 7: Algorithm Design & Mathematical Modeling
- 7.1 Automated Waste Image Classification (MobileNetV2 feature extraction & probability thresholds)
- 7.2 Spatio-Temporal Duplicate Detection (Haversine distance formulation + 64-bit dHash Hamming distance)
- 7.3 Combinatorial Route Optimization (Traveling Salesperson Problem mathematical formulation)
  - 7.3.1 Distance Matrix Construction (OSRM API road geometry vs. Haversine distance)
  - 7.3.2 Nearest Neighbour Greedy Heuristic Initialization
  - 7.3.3 2-Opt Local Search Iterative Edge-Swap Refinement
- 7.4 Cryptographic Verification Protocol (HMAC-SHA256 signature generation and validation)
- 7.5 Predictive Waste Hotspot Modeling (Time-series accumulation & spatial density estimation)

## Chapter 8: Citizen Web Portal Implementation
- 8.1 UI/UX Design Philosophy & Responsive Design using Tailwind CSS
- 8.2 Interactive Waste Reporting Interface with Map Pinning & Media Ingestion
- 8.3 Real-Time Report Lifecycle Tracking
- 8.4 Cryptographic QR Code Display for Physical Pickup Verification
- 8.5 Gamified Resident Rewards Dashboard & Eco-Point Ledger

## Chapter 9: Municipal Command Center Implementation
- 9.1 Executive KPI Metrics Dashboard (Tonnage, fleet status, collection rate)
- 9.2 Real-Time Fleet Telematics Map (Moving markers with live orientation)
- 9.3 Interactive Route Optimization & Dispatch Generator
- 9.4 Predictive Overflow Hotspot Risk Visualizer
- 9.5 Worker Fleet and Municipal Asset Administration

## Chapter 10: Android Native Worker Application Implementation
- 10.1 Jetpack Compose Declarative UI Screens (Tasks, Navigation, Evidence, QR Scanner)
- 10.2 State Management using Kotlin Coroutines and StateFlow in MVVM
- 10.3 Background Location Tracking using Android Foreground Service & FusedLocationProviderClient
- 10.4 CameraX Integration for Post-Collection Photographic Evidence
- 10.5 ZXing QR Scanner & Fallback Manual Verification Interface

## Chapter 11: Real-Time Telematics & Geospatial Tracking Subsystem
- 11.1 Client-Server Socket.IO Protocol & Room Architecture
- 11.2 High-Frequency GPS Telematics Ingestion & Throttle Mechanics
- 11.3 Historical Breadcrumb Trail Replay Engine
- 11.4 Handling Offline Network Lulls and Out-of-Order Packet Delivery

## Chapter 12: Security Engineering & Access Control
- 12.1 Authentication & Stateless JSON Web Tokens (JWT)
- 12.2 Role-Based Access Control (RBAC) Decorators & Authorization Matrices
- 12.3 Password Security with PBKDF2 Hashing
- 12.4 Cryptographic QR Replay Prevention & Tamper Resistance
- 12.5 Protection Against SQL Injection, XSS, and CSRF

## Chapter 13: System Verification & Testing Methodology
- 13.1 Quality Assurance Strategy (Unit, Integration, Regression, and Acceptance Testing)
- 13.2 Automated Test Execution Results (87 / 87 Pytest tests passing)
- 13.3 Test Case Specifications and Coverage Analysis
- 13.4 Frontend Production Build Verification (Vite 5 bundle analysis)
- 13.5 Android APK Compilation & Build Verification (Gradle 8.7)

## Chapter 14: Results, Performance Evaluation & Discussion
- 14.1 Route Optimization Performance: Travel Distance and Time Reductions
- 14.2 AI Classification Accuracy and Latency Metrics
- 14.3 Duplicate Detection Precision and False Positive Analysis
- 14.4 System Responsiveness under Real-Time Telematics Load
- 14.5 Environmental & Municipal Cost-Benefit Analysis

## Chapter 15: Challenges Faced & Technical Solutions
- 15.1 Resolving Combinatorial Route Explosion for Multi-Stop Dispatches
- 15.2 Mitigating Android Background Location Throttling in Android 14
- 15.3 Timezone Normalization in Time-Series Hotspot Forecasting
- 15.4 Alembic Migration Dependency Graph Alignment

## Chapter 16: Limitations & Future Enhancements
- 16.1 System Limitations (Dependence on smartphone hardware, mobile data coverage)
- 16.2 IoT Smart Bin Sensor Integration (Ultrasonic fill-level sensors)
- 16.3 Dynamic Multi-Vehicle Capacity-Constrained Routing (CVRP)
- 16.4 Public Transit & Municipal Smart City API Integration

## Chapter 17: Conclusion
- 17.1 Fulfillment of Project Objectives
- 17.2 Academic Contributions & Practical Impact
- 17.3 Concluding Remarks

## Chapter 18: References & Bibliography
- 18.1 Academic Papers (IEEE, ACM, Springer journals on Smart Cities & Logistics)
- 18.2 Official Technical Documentation (Flask, React, Android Jetpack, SQLAlchemy, OSRM)
- 18.3 Municipal & Environmental Standards (Solid Waste Management Rules, Swachh Bharat Mission)

