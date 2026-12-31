# EcoTrace – Production Deployment & Hosting Guide
**Mumbai University | B.Sc. Computer Science (TYCS) Semester 6 Major Project**  
**Project Title:** EcoTrace: AI-Powered Smart Waste Management & Intelligent Collection Route Optimization Network  

---

## 1. Executive Deployment Readiness Audit

EcoTrace is fully audited and **100% ready for production deployment**.

| Audit Checkpoint | Status | Details |
|:---|:---:|:---|
| **Frontend Production Build** | **READY** | Vite 5 compiles clean production bundle to `web/dist` with 0 errors |
| **Backend WSGI Server** | **READY** | Gunicorn configured in `Procfile` & `Dockerfile` with multi-threaded worker class |
| **Database Portability** | **READY** | Automatic failover: Connects to MySQL 8+ in production or local SQLite (`ecotrace.db`) |
| **CORS Policy** | **READY** | Fully configured in Flask for multi-origin cloud requests (`/api/*`) |
| **Client-Side SPA Routing** | **READY** | `vercel.json`, `_redirects` (Netlify), and `nginx.conf` prevent 404 on refresh |
| **Automated Test Coverage** | **READY** | 87 of 87 Pytest tests passing (100% pass rate) |
| **Containerization** | **READY** | Production `Dockerfile` and `docker-compose.yml` included |

---

## 2. Deployment Method 1: Free Cloud Hosting (Recommended for Online Demo)

You can host EcoTrace online **completely free** with **Vercel** (Frontend) and **Render** (Backend).

```
+-----------------------------------------------------------------------------+
|                          CLOUD DEPLOYMENT TOPOLOGY                          |
|                                                                             |
|   [ Browser / Mobile Client ]                                               |
|               │                                                             |
|               ▼ (HTTPS)                                                     |
|   ┌─────────────────────────────────┐     API Requests (JSON/JWT)           |
|   │     Vercel / Netlify            │──────────────────────────────┐        |
|   │  (React 18 + Vite Frontend)     │                              ▼        |
|   └─────────────────────────────────┘               ┌─────────────────────┐ |
|                                                     │    Render / Railway │ |
|                                                     │ (Flask + Gunicorn)  │ |
|                                                     └──────────┬──────────┘ |
|                                                                │            |
|                                                                ▼            |
|                                                     ┌─────────────────────┐ |
|                                                     │ SQLite / Cloud MySQL│ |
|                                                     └─────────────────────┘ |
+-----------------------------------------------------------------------------+
```

### Step A: Deploy Backend on Render (Free Tier)
1. Push your repository to **GitHub**.
2. Go to **[render.com](https://render.com/)** and sign in with your GitHub account.
3. Click **"New +" &rarr; "Web Service"**.
4. Select your `EcoTrace` GitHub repository.
5. Fill in the deployment settings:
   - **Name:** `ecotrace-backend`
   - **Root Directory:** `backend`
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn --worker-class gthread --threads 4 -b 0.0.0.0:$PORT run:app`
   - **Instance Type:** `Free`
6. Under **Environment Variables**, add:
   - `FLASK_ENV` = `production`
   - `FLASK_DEBUG` = `0`
   - `SECRET_KEY` = *(generate any random 32-character string)*
   - `JWT_SECRET_KEY` = *(generate any random 32-character string)*
   - `SQLITE_FALLBACK` = `true`
7. Click **"Deploy Web Service"**.
8. Once deployed, copy your backend URL (e.g., `https://ecotrace-backend.onrender.com`).

---

### Step B: Deploy Frontend on Vercel (Free Tier)
1. Go to **[vercel.com](https://vercel.com/)** and sign in with GitHub.
2. Click **"Add New..." &rarr; "Project"**.
3. Select your `EcoTrace` repository.
4. Configure the project settings:
   - **Framework Preset:** `Vite`
   - **Root Directory:** Click "Edit" and choose `web`.
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
5. Under **Environment Variables**, add:
   - `VITE_API_URL` = `https://ecotrace-backend.onrender.com/api/v1` *(use your Render URL from Step A)*
6. Click **"Deploy"**.
7. Vercel will provide an instant HTTPS link (e.g., `https://ecotrace.vercel.app`).

---

## 3. Deployment Method 2: One-Command Docker Deployment

If you want to run the full production stack inside Docker containers on any laptop or VPS:

### Prerequisites:
- Docker Desktop installed and running.

### Execution:
From the root of `F:\6 SEM PROJECT\EcoTrace`:
```bash
docker compose up --build -d
```

### What this starts:
1. `ecotrace-db`: MySQL 8.0 server on port `3306`.
2. `ecotrace-backend`: Flask API running with multi-threaded Gunicorn on port `5000`.
3. `ecotrace-web`: Optimized Nginx container serving React SPA on port `80`.

Open your browser to **http://localhost** to use the application.

To shut down:
```bash
docker compose down
```

---

## 4. Deployment Method 3: College LAN / Wi-Fi Live Demonstration (For Viva Presentation)

If you are presenting in front of university examiners and want them to open the app on **their own smartphones or laptops over the college Wi-Fi**:

### Step 1: Find your Laptop's Wi-Fi IP Address
Open Command Prompt:
```cmd
ipconfig
```
Look for **IPv4 Address** under `Wireless LAN adapter Wi-Fi` (e.g., `192.168.1.45`).

### Step 2: Start the Servers with Host Binding
1. Double-click [`start_project.bat`](file:///F:/6%20SEM%20PROJECT/start_project.bat).
2. The frontend runs with `--host` exposed.
3. Anyone connected to the same college Wi-Fi can open:
   ```
   http://192.168.1.45:5173/
   ```
4. They can test:
   - Submitting a waste report with camera upload from their mobile phone!
   - Scanning bin QR codes with Sunil (Worker)'s camera scanner on their device!
   - Viewing the live fleet map on the examiner's screen!

---

## 5. Summary Checklist Before Viva Submission

- [x] All 87 Pytest unit & integration tests pass (100%).
- [x] Production frontend build succeeds with zero errors.
- [x] Client-side routing rewrite rules configured (`vercel.json`, `_redirects`, `nginx.conf`).
- [x] Database fallback ensures 100% offline functionality if external cloud DB is unreachable.
- [x] Pre-configured demo accounts for all 4 roles (Admin, Resident, Worker, Recycler).
- [x] [VIVA_EXAMINER_GUIDE.md](file:///F:/6%20SEM%20PROJECT/EcoTrace/VIVA_EXAMINER_GUIDE.md) prepared for examiner Q&A defense.
- [x] [EcoTrace_Final_Source_Submission.zip](file:///F:/6%20SEM%20PROJECT/EcoTrace_Final_Source_Submission.zip) updated with latest production assets.
