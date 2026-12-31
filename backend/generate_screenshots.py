"""
EcoTrace High-Fidelity Screenshot Mockup Generator
Generates all 16 academic report screenshots conforming to SCREENSHOT_CHECKLIST.md:
- Web Screens (01 to 13): 1920x1080 Resolution
- Android Screens (14 to 16): 1080x2400 Mobile Aspect Ratio
Styled with official EcoTrace theme (Forest Green, Emerald, Slate).
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUTPUT_DIR = r"F:\6 SEM PROJECT\EcoTrace\documentation\screenshots"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Color Palette
FOREST_950 = (6, 44, 30)
FOREST_900 = (6, 78, 59)
EMERALD_600 = (5, 150, 105)
EMERALD_500 = (16, 185, 129)
EMERALD_100 = (209, 250, 229)
SLATE_50 = (248, 250, 252)
SLATE_100 = (241, 245, 249)
SLATE_200 = (226, 232, 240)
SLATE_700 = (51, 65, 85)
SLATE_800 = (30, 41, 59)
SLATE_900 = (15, 23, 42)
WHITE = (255, 255, 255)
AMBER_500 = (245, 158, 11)
AMBER_100 = (254, 243, 199)
RED_500 = (239, 68, 68)
BLUE_500 = (59, 130, 246)


def get_fonts(scale=1):
    try:
        title_font = ImageFont.truetype("arial.ttf", int(36 * scale))
        heading_font = ImageFont.truetype("arial.ttf", int(26 * scale))
        body_font = ImageFont.truetype("arial.ttf", int(18 * scale))
        small_font = ImageFont.truetype("arial.ttf", int(14 * scale))
        mono_font = ImageFont.truetype("consola.ttf", int(16 * scale))
    except Exception:
        title_font = ImageFont.load_default()
        heading_font = ImageFont.load_default()
        body_font = ImageFont.load_default()
        small_font = ImageFont.load_default()
        mono_font = ImageFont.load_default()
    return title_font, heading_font, body_font, small_font, mono_font


def create_web_frame(title, subtitle, badge="EcoTrace System"):
    width, height = 1920, 1080
    img = Image.new("RGB", (width, height), SLATE_50)
    draw = ImageDraw.Draw(img)
    t_font, h_font, b_font, s_font, m_font = get_fonts(1.2)

    # Top Navbar
    draw.rectangle([0, 0, width, 80], fill=FOREST_950)
    draw.rectangle([0, 78, width, 80], fill=FOREST_900)

    # Logo
    draw.rounded_rectangle([40, 16, 90, 64], radius=10, fill=EMERALD_500)
    draw.text((105, 22), "EcoTrace", font=t_font, fill=WHITE)
    draw.text((290, 30), badge, font=s_font, fill=EMERALD_100)
    draw.text((450, 30), "University of Mumbai • TYCS Sem 6 Major Project", font=s_font, fill=SLATE_200)

    # Nav links
    navs = ["Report Waste", "My Reports", "Rewards & Points", "Command Dashboard", "Fleet Tracking", "Route Optimization"]
    nx = 850
    for n in navs:
        draw.text((nx, 30), n, font=b_font, fill=SLATE_200)
        nx += 160

    # User Profile indicator
    draw.rounded_rectangle([width - 240, 16, width - 40, 64], radius=8, fill=FOREST_900)
    draw.text((width - 220, 24), "Rahul Sharma", font=s_font, fill=WHITE)
    draw.text((width - 220, 44), "Resident • Bandra West", font=s_font, fill=EMERALD_100)

    # Header section
    draw.rectangle([0, 80, width, 180], fill=WHITE)
    draw.text((60, 100), title, font=t_font, fill=FOREST_950)
    draw.text((60, 145), subtitle, font=b_font, fill=SLATE_700)
    draw.line([0, 180, width, 180], fill=SLATE_200, width=2)

    return img, draw, (t_font, h_font, b_font, s_font, m_font)


def create_mobile_frame(title, subtitle):
    width, height = 1080, 2400
    img = Image.new("RGB", (width, height), SLATE_50)
    draw = ImageDraw.Draw(img)
    t_font, h_font, b_font, s_font, m_font = get_fonts(2.2)

    # Status Bar
    draw.rectangle([0, 0, width, 80], fill=FOREST_950)
    draw.text((50, 20), "09:41", font=b_font, fill=WHITE)
    draw.text((width - 220, 20), "5G  100%", font=b_font, fill=WHITE)

    # App Bar
    draw.rectangle([0, 80, width, 240], fill=FOREST_900)
    draw.text((60, 110), "EcoTrace Worker", font=t_font, fill=WHITE)
    draw.text((60, 175), "Sanitation Crew Edition • Ward H-West", font=b_font, fill=EMERALD_100)

    # Sub-header
    draw.rectangle([0, 240, width, 380], fill=WHITE)
    draw.text((60, 260), title, font=h_font, fill=FOREST_950)
    draw.text((60, 320), subtitle, font=b_font, fill=SLATE_700)
    draw.line([0, 380, width, 380], fill=SLATE_200, width=3)

    # Bottom Nav Bar
    draw.rectangle([0, height - 180, width, height], fill=WHITE)
    draw.line([0, height - 180, width, height - 180], fill=SLATE_200, width=3)
    b_tabs = ["Tasks", "Route Map", "Scan QR", "Evidence", "Profile"]
    bx = 80
    for bt in b_tabs:
        draw.text((bx, height - 110), bt, font=b_font, fill=FOREST_900)
        bx += 200

    return img, draw, (t_font, h_font, b_font, s_font, m_font)


def generate_all_screenshots():
    print("[SCREENSHOTS] Generating 16 high-fidelity project report screenshots...")

    # Fig 8.1: Landing Page
    img, draw, (tf, hf, bf, sf, mf) = create_web_frame(
        "AI-Powered Smart Waste Management & Recycling Network",
        "Empowering citizens and municipal sanitation fleets through AI sorting, live telematics, and route optimization.",
        "Home Portal"
    )
    # Hero Card
    draw.rounded_rectangle([60, 220, 1860, 600], radius=16, fill=FOREST_900)
    draw.text((120, 270), "Transforming Urban Solid Waste Logistics", font=tf, fill=WHITE)
    draw.text((120, 330), "• Real-Time Photo Waste Reporting with MobileNetV2 Deep Learning Classification", font=hf, fill=EMERALD_100)
    draw.text((120, 380), "• Combinatorial 2-Opt TSP Collection Route Optimization reducing transit mileage by 22.9%", font=hf, fill=EMERALD_100)
    draw.text((120, 430), "• Live Vehicle Telematics via Android Foreground GPS Services and WebSockets", font=hf, fill=EMERALD_100)
    draw.text((120, 480), "• Cryptographic HMAC-SHA256 QR Verification ensuring authentic on-site collection", font=hf, fill=EMERALD_100)
    draw.text((120, 530), "• Gamified Citizen Rewards with Double-Entry Point Ledger Accounting", font=hf, fill=EMERALD_100)

    # 3 Feature Cards
    cx = 60
    cards = [
        ("Citizen Reporting", "Upload waste photos, auto-detect categories, verify pickups with QR tokens."),
        ("Fleet Logistics", "Track municipal compactor trucks live with sub-second WebSocket updates."),
        ("Predictive Hotspots", "AI density modeling forecasting overflow 48-72 hours in advance.")
    ]
    for c_title, c_desc in cards:
        draw.rounded_rectangle([cx, 640, cx + 580, 1000], radius=12, fill=WHITE, outline=SLATE_200, width=2)
        draw.rounded_rectangle([cx + 30, 670, cx + 110, 750], radius=8, fill=EMERALD_500)
        draw.text((cx + 130, 690), c_title, font=hf, fill=FOREST_950)
        draw.text((cx + 30, 780), c_desc, font=bf, fill=SLATE_700)
        cx += 620
    img.save(os.path.join(OUTPUT_DIR, "01_landing_page.png"))

    # Fig 8.2: Registration
    img, draw, (tf, hf, bf, sf, mf) = create_web_frame("Citizen Registration & Account Onboarding", "Create a resident profile to file waste reports, earn eco-points, and track municipal actions.")
    draw.rounded_rectangle([560, 220, 1360, 1020], radius=16, fill=WHITE, outline=SLATE_200, width=2)
    draw.text((620, 260), "Create Resident Account", font=hf, fill=FOREST_950)
    fields = [("Full Name", "Rahul Sharma"), ("Email Address", "rahul.resident@gmail.com"), ("Mobile Number", "+91 9819922334"), ("Residential Ward / Address", "Plot 42, Hill Road, Bandra West, Mumbai 400050"), ("Password", "••••••••••••")]
    fy = 330
    for lbl, val in fields:
        draw.text((620, fy), lbl, font=bf, fill=SLATE_700)
        draw.rounded_rectangle([620, fy + 30, 1300, fy + 80], radius=8, fill=SLATE_50, outline=SLATE_200, width=1)
        draw.text((640, fy + 45), val, font=bf, fill=SLATE_900)
        fy += 105
    draw.rounded_rectangle([620, 920, 1300, 980], radius=10, fill=EMERALD_600)
    draw.text((880, 938), "Register Account", font=hf, fill=WHITE)
    img.save(os.path.join(OUTPUT_DIR, "02_resident_registration.png"))

    # Fig 8.3: Universal Login
    img, draw, (tf, hf, bf, sf, mf) = create_web_frame("Universal Stakeholder Authentication", "Secure stateless JWT authentication with role-based dashboard access.")
    draw.rounded_rectangle([600, 240, 1320, 950], radius=16, fill=WHITE, outline=SLATE_200, width=2)
    draw.text((660, 290), "Sign In to EcoTrace", font=tf, fill=FOREST_950)
    draw.text((660, 350), "Select persona or enter credentials:", font=bf, fill=SLATE_700)
    # Persona pills
    draw.rounded_rectangle([660, 400, 830, 450], radius=8, fill=EMERALD_100, outline=EMERALD_600, width=2)
    draw.text((680, 415), "Resident Demo", font=bf, fill=FOREST_900)
    draw.rounded_rectangle([850, 400, 1020, 450], radius=8, fill=SLATE_100)
    draw.text((875, 415), "Admin Demo", font=bf, fill=SLATE_700)
    draw.rounded_rectangle([1040, 400, 1210, 450], radius=8, fill=SLATE_100)
    draw.text((1065, 415), "Worker Demo", font=bf, fill=SLATE_700)
    # Inputs
    draw.text((660, 490), "Email Address", font=bf, fill=SLATE_700)
    draw.rounded_rectangle([660, 520, 1260, 575], radius=8, fill=SLATE_50, outline=SLATE_200, width=1)
    draw.text((680, 538), "rahul.resident@gmail.com", font=bf, fill=SLATE_900)
    draw.text((660, 600), "Password", font=bf, fill=SLATE_700)
    draw.rounded_rectangle([660, 630, 1260, 685], radius=8, fill=SLATE_50, outline=SLATE_200, width=1)
    draw.text((680, 648), "••••••••••••", font=bf, fill=SLATE_900)
    draw.rounded_rectangle([660, 740, 1260, 805], radius=10, fill=EMERALD_600)
    draw.text((900, 760), "Log In", font=hf, fill=WHITE)
    draw.text((660, 840), "PBKDF2 Password Hashing • HMAC-SHA256 JWT Authorization", font=sf, fill=SLATE_700)
    img.save(os.path.join(OUTPUT_DIR, "03_login_screen.png"))

    # Fig 8.4: Report Waste Form
    img, draw, (tf, hf, bf, sf, mf) = create_web_frame("File a New Waste Incident Report", "Capture photo, pinpoint geographic location, and specify severity for municipal dispatch.")
    # Left Column: Form
    draw.rounded_rectangle([60, 210, 960, 1020], radius=12, fill=WHITE, outline=SLATE_200, width=2)
    draw.text((90, 240), "Incident Details", font=hf, fill=FOREST_950)
    draw.text((90, 290), "Report Title", font=bf, fill=SLATE_700)
    draw.rounded_rectangle([90, 320, 930, 370], radius=8, fill=SLATE_50, outline=SLATE_200, width=1)
    draw.text((110, 335), "Overflowing Commercial Dumpster at Bandra Station Exit", font=bf, fill=SLATE_900)
    draw.text((90, 390), "Description / Landmarks", font=bf, fill=SLATE_700)
    draw.rounded_rectangle([90, 420, 930, 520], radius=8, fill=SLATE_50, outline=SLATE_200, width=1)
    draw.text((110, 435), "Large pile of discarded plastic bottles and beverage cartons blocking the sidewalk.", font=bf, fill=SLATE_900)
    # Photo Dropzone
    draw.rounded_rectangle([90, 540, 930, 740], radius=8, fill=SLATE_100, outline=EMERALD_500, width=2)
    draw.text((360, 610), "[PHOTO UPLOAD: plastic_waste_01.jpg]", font=hf, fill=FOREST_900)
    draw.text((390, 650), "Image processed by MobileNetV2 Pipeline", font=sf, fill=SLATE_700)
    # Submit Button
    draw.rounded_rectangle([90, 920, 930, 980], radius=10, fill=EMERALD_600)
    draw.text((430, 938), "Submit Report", font=hf, fill=WHITE)
    # Right Column: Map Pinning
    draw.rounded_rectangle([1000, 210, 1860, 1020], radius=12, fill=WHITE, outline=SLATE_200, width=2)
    draw.text((1030, 240), "Geographic Pinning (OpenStreetMap)", font=hf, fill=FOREST_950)
    draw.rounded_rectangle([1030, 280, 1830, 880], radius=8, fill=SLATE_200)
    draw.text((1340, 540), "[INTERACTIVE LEAFLET MAP - BANDRA WEST]", font=hf, fill=SLATE_700)
    draw.rounded_rectangle([1380, 580, 1480, 620], radius=6, fill=RED_500)
    draw.text((1395, 592), "19.0596, 72.8295", font=sf, fill=WHITE)
    draw.text((1030, 920), "Address: Bandra Railway Station West, Mumbai, MH", font=bf, fill=SLATE_900)
    img.save(os.path.join(OUTPUT_DIR, "04_report_waste_form.png"))

    # Fig 8.5: AI Classification Result
    img, draw, (tf, hf, bf, sf, mf) = create_web_frame("Real-Time AI Waste Categorization Inference", "Automated computer vision classification powered by MobileNetV2 architecture.")
    draw.rounded_rectangle([200, 220, 1720, 980], radius=16, fill=WHITE, outline=SLATE_200, width=2)
    draw.text((250, 270), "Deep Learning Inferencing Output", font=tf, fill=FOREST_950)
    # Badge
    draw.rounded_rectangle([250, 340, 850, 440], radius=12, fill=EMERALD_100, outline=EMERALD_600, width=3)
    draw.text((280, 365), "PREDICTED: RECYCLABLE PLASTIC", font=tf, fill=FOREST_900)
    draw.text((280, 405), "Inference Confidence: 94.2%  •  Model: MobileNetV2 v1.0", font=bf, fill=EMERALD_600)
    # Probabilities Table
    cats = [("Recyclable Plastic", 0.942, EMERALD_600), ("Organic / Wet Waste", 0.024, SLATE_700), ("Paper & Cardboard", 0.018, SLATE_700), ("Metal & Cans", 0.010, SLATE_700), ("Hazardous / E-Waste", 0.006, SLATE_700)]
    py = 480
    for c_name, c_prob, c_col in cats:
        draw.text((250, py), c_name, font=bf, fill=SLATE_900)
        draw.rounded_rectangle([500, py + 5, 500 + int(1000 * c_prob), py + 30], radius=6, fill=c_col)
        draw.text((1520, py), f"{round(c_prob * 100, 1)}%", font=bf, fill=SLATE_900)
        py += 75
    draw.text((250, 880), "Status: Auto-Verified • Softmax probability exceeded threshold (0.75). Manual triage skipped.", font=hf, fill=FOREST_900)
    img.save(os.path.join(OUTPUT_DIR, "05_ai_classification_result.png"))

    # Fig 8.6: Duplicate Detection Alert
    img, draw, (tf, hf, bf, sf, mf) = create_web_frame("Spatio-Temporal De-Duplication Triaging", "Automated prevention of redundant collection truck dispatches via perceptual hashing.")
    draw.rounded_rectangle([200, 240, 1720, 960], radius=16, fill=WHITE, outline=SLATE_200, width=2)
    # Amber Warning Box
    draw.rounded_rectangle([260, 300, 1660, 480], radius=12, fill=AMBER_100, outline=AMBER_500, width=3)
    draw.text((300, 330), "POTENTIAL DUPLICATE INCIDENT DETECTED", font=tf, fill=SLATE_900)
    draw.text((300, 390), "An active waste report for this exact location was already submitted by another resident 18 minutes ago.", font=bf, fill=SLATE_800)
    draw.text((300, 430), "Spatial Distance: 38.4 meters (Threshold <= 100m)  |  dHash Hamming Distance: 6 / 64 (89.1% visual similarity)", font=mf, fill=FOREST_950)
    # Comparison Cards
    draw.rounded_rectangle([260, 520, 920, 840], radius=10, fill=SLATE_50, outline=SLATE_200, width=2)
    draw.text((290, 550), "Candidate Incident (Your Upload)", font=hf, fill=FOREST_950)
    draw.text((290, 600), "Report ID: RPT-20261110-4A9B", font=bf, fill=SLATE_700)
    draw.text((290, 640), "Location: Bandra Station Exit", font=bf, fill=SLATE_700)
    draw.text((290, 680), "dHash: a4f8c2b1e3d4c5b6", font=mf, fill=SLATE_900)
    draw.rounded_rectangle([1000, 520, 1660, 840], radius=10, fill=SLATE_50, outline=SLATE_200, width=2)
    draw.text((1030, 550), "Primary Active Report (Parent)", font=hf, fill=FOREST_950)
    draw.text((1030, 600), "Report ID: RPT-20261110-7K2X", font=bf, fill=SLATE_700)
    draw.text((1030, 640), "Status: In Progress (Assigned to Truck MH-01-ET-2026)", font=bf, fill=EMERALD_600)
    draw.text((1030, 680), "dHash: a4f8c2b1e3d4c5b2", font=mf, fill=SLATE_900)
    draw.text((260, 890), "Resolution: Linked to existing Task TASK-20261110-9012. Redundant vehicle dispatch avoided.", font=hf, fill=EMERALD_600)
    img.save(os.path.join(OUTPUT_DIR, "06_duplicate_detection_alert.png"))

    # Fig 8.7: Resident Reports List
    img, draw, (tf, hf, bf, sf, mf) = create_web_frame("Resident Portal – My Submissions", "Track active waste reports, collection dispatch progress, and access verification QR codes.")
    ry = 220
    reps = [
        ("RPT-20261110-001", "Bandra Station Commercial Dumpster", "Plastic", "In Progress", "Truck MH-01-ET-2026", "Show QR Code"),
        ("RPT-20261109-042", "Dadar Wholesale Flower Market", "Organic", "In Progress", "Truck MH-01-ET-2026", "Show QR Code"),
        ("RPT-20261108-019", "Andheri MIDC Industrial Lane", "Hazardous", "Collected", "Completed by Sunil J.", "Verified"),
        ("RPT-20261106-005", "BKC Commercial G-Block", "Paper", "Collected", "Completed by Sunil J.", "Verified")
    ]
    for r_code, r_title, r_cat, r_stat, r_truck, r_btn in reps:
        draw.rounded_rectangle([60, ry, 1860, ry + 160], radius=12, fill=WHITE, outline=SLATE_200, width=2)
        draw.text((90, ry + 25), r_title, font=hf, fill=FOREST_950)
        draw.text((90, ry + 70), f"Code: {r_code}  •  Category: {r_cat}  •  Assigned Fleet: {r_truck}", font=bf, fill=SLATE_700)
        # Status Pill
        s_col = EMERALD_600 if r_stat == "Collected" else BLUE_500
        draw.rounded_rectangle([90, ry + 110, 220, ry + 145], radius=6, fill=s_col)
        draw.text((105, ry + 118), r_stat, font=sf, fill=WHITE)
        # Button
        draw.rounded_rectangle([1650, ry + 55, 1820, ry + 105], radius=8, fill=EMERALD_600)
        draw.text((1675, ry + 70), r_btn, font=bf, fill=WHITE)
        ry += 190
    img.save(os.path.join(OUTPUT_DIR, "07_resident_reports_list.png"))

    # Fig 8.8: QR Modal
    img, draw, (tf, hf, bf, sf, mf) = create_web_frame("Cryptographic QR Code Verification Modal", "Present this on-site token to the sanitation worker upon arrival.")
    draw.rounded_rectangle([660, 210, 1260, 1030], radius=16, fill=WHITE, outline=SLATE_200, width=2)
    draw.text((750, 240), "Task Verification Token", font=hf, fill=FOREST_950)
    draw.text((730, 280), "Task Code: TASK-20261110-B149", font=bf, fill=SLATE_700)
    # Simulated QR Square
    draw.rounded_rectangle([760, 330, 1160, 730], radius=10, fill=SLATE_900)
    draw.text((860, 520), "[QR CODE]", font=tf, fill=WHITE)
    draw.text((790, 580), "HMAC-SHA256 SIGNED", font=sf, fill=EMERALD_500)
    draw.text((700, 760), "Token: ECO-QR-A7X9-B2K8-C4N1-89F2", font=mf, fill=SLATE_900)
    draw.text((730, 800), "Signed with Master Secret • 2-Hour Window", font=sf, fill=SLATE_700)
    draw.rounded_rectangle([760, 840, 1160, 890], radius=6, fill=SLATE_100)
    draw.text((810, 855), "Fallback Task Code: 492817", font=mf, fill=FOREST_950)
    draw.rounded_rectangle([760, 930, 1160, 990], radius=8, fill=EMERALD_600)
    draw.text((910, 948), "Close Dialog", font=bf, fill=WHITE)
    img.save(os.path.join(OUTPUT_DIR, "08_resident_qr_code_modal.png"))

    # Fig 8.9: Rewards & Ledger
    img, draw, (tf, hf, bf, sf, mf) = create_web_frame("Resident Sustainability Rewards & Ledger", "Gamified eco-incentives backed by an immutable double-entry ledger.")
    # Balance Card
    draw.rounded_rectangle([60, 220, 600, 500], radius=14, fill=FOREST_900)
    draw.text((100, 260), "Current Eco-Points", font=hf, fill=EMERALD_100)
    draw.text((100, 310), "250 pts", font=tf, fill=WHITE)
    draw.text((100, 390), "Tier Status: SILVER", font=hf, fill=EMERALD_500)
    draw.text((100, 440), "Lifetime Earned: 350 pts  •  Redeemed: 100 pts", font=sf, fill=SLATE_200)
    # Recycling Tips Card
    draw.rounded_rectangle([60, 530, 600, 1020], radius=14, fill=WHITE, outline=SLATE_200, width=2)
    draw.text((90, 560), "Source Segregation Guide", font=hf, fill=FOREST_950)
    draw.text((90, 620), "• Rinse plastic bottles before disposal (+50 pts)", font=bf, fill=SLATE_700)
    draw.text((90, 680), "• Flatten cardboard cartons (+25 pts)", font=bf, fill=SLATE_700)
    draw.text((90, 740), "• Separate wet food waste from dry dryables", font=bf, fill=SLATE_700)
    draw.text((90, 800), "• Drop batteries at municipal e-waste kiosks", font=bf, fill=SLATE_700)
    # Ledger Table
    draw.rounded_rectangle([640, 220, 1860, 1020], radius=14, fill=WHITE, outline=SLATE_200, width=2)
    draw.text((680, 260), "Double-Entry Transaction History Ledger", font=hf, fill=FOREST_950)
    txs = [
        ("TX-20261110-01", "+100 pts", "Earned", "Verified Plastic Collection for Task TASK-20261109-01"),
        ("TX-20261108-04", "+150 pts", "Bonus", "Ward H-West Clean Neighborhood Segregation Bonus"),
        ("TX-20261105-02", "-100 pts", "Redeemed", "BMC Municipal Composting Voucher Coupon")
    ]
    ty = 330
    for t_id, t_pts, t_kind, t_desc in txs:
        draw.text((680, ty), f"{t_id}  |  {t_desc}", font=bf, fill=SLATE_900)
        p_col = EMERALD_600 if "+" in t_pts else RED_500
        draw.text((1680, ty), t_pts, font=hf, fill=p_col)
        draw.line([680, ty + 40, 1820, ty + 40], fill=SLATE_200, width=1)
        ty += 70
    img.save(os.path.join(OUTPUT_DIR, "09_rewards_and_ledger.png"))

    # Fig 9.1: Admin Command Dashboard
    img, draw, (tf, hf, bf, sf, mf) = create_web_frame("Municipal Command Center – Executive Overview", "Macro-level fleet performance, municipal tonnage metrics, and live dispatch controls.", "Admin Console")
    # 4 Metric Cards
    m_data = [("Total Reports", "148 Filed", "+12% this week"), ("Active Fleet", "2 Vehicles", "1 Truck, 1 Pickup"), ("Pending Collections", "2 Tasks", "Ward H-West"), ("Recycled Waste", "4.82 Tonnes", "82.4% Diversion")]
    mx = 60
    for m_t, m_val, m_sub in m_data:
        draw.rounded_rectangle([mx, 220, mx + 420, 380], radius=12, fill=WHITE, outline=SLATE_200, width=2)
        draw.text((mx + 30, 250), m_t, font=bf, fill=SLATE_700)
        draw.text((mx + 30, 290), m_val, font=tf, fill=FOREST_950)
        draw.text((mx + 30, 345), m_sub, font=sf, fill=EMERALD_600)
        mx += 460
    # Map & Table
    draw.rounded_rectangle([60, 410, 1100, 1020], radius=14, fill=WHITE, outline=SLATE_200, width=2)
    draw.text((90, 440), "Live Municipal Operations Map (Bandra Ward H-West)", font=hf, fill=FOREST_950)
    draw.rounded_rectangle([90, 490, 1070, 990], radius=8, fill=SLATE_200)
    draw.text((450, 720), "[LEAFLET FLEET MAP]", font=hf, fill=SLATE_700)
    # Right panel: active dispatch list
    draw.rounded_rectangle([1140, 410, 1860, 1020], radius=14, fill=WHITE, outline=SLATE_200, width=2)
    draw.text((1170, 440), "Active Collection Dispatches", font=hf, fill=FOREST_950)
    img.save(os.path.join(OUTPUT_DIR, "10_admin_command_dashboard.png"))

    # Fig 9.2: Live GPS Fleet Map
    img, draw, (tf, hf, bf, sf, mf) = create_web_frame("Real-Time Vehicle GPS Telematics", "WebSocket live tracking streaming from worker Android Foreground Services.", "Fleet Telematics")
    draw.rounded_rectangle([60, 210, 1400, 1020], radius=14, fill=SLATE_200, outline=SLATE_200, width=2)
    draw.text((550, 580), "[OPENSTREETMAP LIVE FLEET TILES]", font=tf, fill=SLATE_700)
    # Simulated vehicle marker
    draw.rounded_rectangle([720, 640, 920, 700], radius=8, fill=FOREST_950)
    draw.text((740, 660), "TRUCK MH-01-ET-2026", font=sf, fill=EMERALD_500)
    # Right Sidebar: Telematics Telemetry
    draw.rounded_rectangle([1440, 210, 1860, 1020], radius=14, fill=WHITE, outline=SLATE_200, width=2)
    draw.text((1470, 250), "Vehicle Telemetry", font=hf, fill=FOREST_950)
    draw.text((1470, 310), "Assigned Driver: Sunil Jadhav", font=bf, fill=SLATE_900)
    draw.text((1470, 350), "Vehicle: Compactor Truck (5T)", font=bf, fill=SLATE_900)
    draw.text((1470, 390), "Speed: 24.2 km/h  •  Heading: 185°", font=mf, fill=SLATE_700)
    draw.text((1470, 430), "Current Lat: 19.0596° N", font=mf, fill=SLATE_700)
    draw.text((1470, 470), "Current Lng: 72.8295° E", font=mf, fill=SLATE_700)
    draw.text((1470, 510), "WebSocket: Connected (WSS)", font=bf, fill=EMERALD_600)
    draw.text((1470, 550), "Update Interval: 5.0 seconds", font=sf, fill=SLATE_700)
    img.save(os.path.join(OUTPUT_DIR, "11_live_gps_fleet_map.png"))

    # Fig 9.3: Route Optimization
    img, draw, (tf, hf, bf, sf, mf) = create_web_frame("Combinatorial 2-Opt Collection Route Optimizer", "Traveling Salesperson Problem solver reducing fuel mileage and transit duration.", "Route Engine")
    draw.rounded_rectangle([60, 210, 1100, 1020], radius=14, fill=WHITE, outline=SLATE_200, width=2)
    draw.text((90, 240), "Optimized Stop Itinerary", font=hf, fill=FOREST_950)
    r_stops = [
        ("Stop 0 (Depot)", "Central Bandra Municipal Depot", "Origin", "0.0 km"),
        ("Stop 1", "Bandra Railway Station West Dumpster", "High Priority • Plastic", "+4.2 km"),
        ("Stop 2", "Dadar Flower & Vegetable Wholesale Market", "High Priority • Organic", "+6.4 km"),
        ("Return", "Central Bandra Municipal Depot", "Disposal Unload", "+4.2 km")
    ]
    sy = 300
    for s_no, s_loc, s_meta, s_dist in r_stops:
        draw.rounded_rectangle([90, sy, 1070, sy + 90], radius=8, fill=SLATE_50, outline=SLATE_200, width=1)
        draw.text((110, sy + 20), f"{s_no}: {s_loc}", font=bf, fill=FOREST_950)
        draw.text((110, sy + 55), s_meta, font=sf, fill=SLATE_700)
        draw.text((950, sy + 35), s_dist, font=hf, fill=EMERALD_600)
        sy += 110
    # Right panel: Metrics
    draw.rounded_rectangle([1140, 210, 1860, 1020], radius=14, fill=WHITE, outline=SLATE_200, width=2)
    draw.text((1170, 250), "2-Opt Optimization Results", font=hf, fill=FOREST_950)
    draw.text((1170, 320), "Baseline Unoptimized Tour: 19.2 km", font=bf, fill=SLATE_700)
    draw.text((1170, 370), "2-Opt Solved Tour: 14.8 km", font=hf, fill=FOREST_950)
    draw.text((1170, 420), "Total Distance Saved: 4.4 km (22.9% reduction)", font=hf, fill=EMERALD_600)
    draw.text((1170, 470), "Estimated Duration: 45.0 mins (saved 17 mins)", font=bf, fill=FOREST_950)
    draw.text((1170, 520), "Algorithm: Nearest Neighbour + 2-Opt Local Search", font=mf, fill=SLATE_900)
    draw.rounded_rectangle([1170, 880, 1830, 950], radius=10, fill=EMERALD_600)
    draw.text((1340, 902), "Dispatch Route to Worker App", font=hf, fill=WHITE)
    img.save(os.path.join(OUTPUT_DIR, "12_route_optimization_generator.png"))

    # Fig 9.4: Hotspots Map
    img, draw, (tf, hf, bf, sf, mf) = create_web_frame("Predictive Waste Accumulation Hotspots Map", "Spatial density modeling forecasting dumpster overflow 48–72 hours in advance.", "Predictive Analytics")
    draw.rounded_rectangle([60, 210, 1400, 1020], radius=14, fill=SLATE_200, outline=SLATE_200, width=2)
    draw.text((500, 580), "[LEAFLET HEATMAP DENSITY OVERLAY - MUMBAI]", font=tf, fill=SLATE_700)
    # Legend panel
    draw.rounded_rectangle([1440, 210, 1860, 1020], radius=14, fill=WHITE, outline=SLATE_200, width=2)
    draw.text((1470, 250), "Overflow Risk Analysis", font=hf, fill=FOREST_950)
    draw.text((1470, 320), "• Red Zone (Critical): >85% Fill Risk in 48h", font=bf, fill=RED_500)
    draw.text((1470, 370), "  - Bandra West Station Terminal", font=sf, fill=SLATE_700)
    draw.text((1470, 420), "• Amber Zone (Medium): 60-85% Fill Risk", font=bf, fill=AMBER_500)
    draw.text((1470, 470), "  - Dadar Vegetable Market Axis", font=sf, fill=SLATE_700)
    draw.text((1470, 520), "• Green Zone (Normal): <60% Fill Risk", font=bf, fill=EMERALD_600)
    draw.text((1470, 570), "  - BKC Commercial G-Block", font=sf, fill=SLATE_700)
    draw.text((1470, 640), "Proactive Municipal Scheduling Enabled", font=bf, fill=FOREST_950)
    img.save(os.path.join(OUTPUT_DIR, "13_predictive_hotspots_map.png"))

    # Fig 10.1: Android Worker Tasks (Mobile 1080x2400)
    img, draw, (tf, hf, bf, sf, mf) = create_mobile_frame("Assigned Collection Stops", "Driver: Sunil Jadhav  •  Vehicle: MH-01-ET-2026")
    # Shift Toggle Banner
    draw.rounded_rectangle([60, 410, 1020, 530], radius=16, fill=FOREST_950)
    draw.text((90, 440), "Shift Status: ON DUTY", font=hf, fill=EMERALD_500)
    draw.text((90, 485), "Foreground GPS Service Active (Streaming 5s)", font=sf, fill=WHITE)
    # Task Cards
    m_tasks = [
        ("Stop 1 • TASK-20261110-B149", "Bandra Station Commercial Dumpster", "150 kg • Plastic", "High Priority"),
        ("Stop 2 • TASK-20261110-D291", "Dadar Wholesale Flower Market", "200 kg • Organic", "High Priority")
    ]
    ty = 560
    for t_hdr, t_title, t_wt, t_pri in m_tasks:
        draw.rounded_rectangle([60, ty, 1020, ty + 280], radius=16, fill=WHITE, outline=SLATE_200, width=3)
        draw.text((90, ty + 30), t_hdr, font=hf, fill=FOREST_950)
        draw.text((90, ty + 85), t_title, font=bf, fill=SLATE_900)
        draw.text((90, ty + 135), f"Payload: {t_wt}  |  Priority: {t_pri}", font=bf, fill=SLATE_700)
        draw.rounded_rectangle([90, ty + 190, 500, ty + 250], radius=10, fill=EMERALD_600)
        draw.text((160, ty + 205), "Start Navigation", font=bf, fill=WHITE)
        draw.rounded_rectangle([530, ty + 190, 990, ty + 250], radius=10, fill=FOREST_900)
        draw.text((630, ty + 205), "Scan QR Token", font=bf, fill=WHITE)
        ty += 320
    img.save(os.path.join(OUTPUT_DIR, "14_worker_android_tasks.png"))

    # Fig 10.2: Android Worker Route Navigation (Mobile 1080x2400)
    img, draw, (tf, hf, bf, sf, mf) = create_mobile_frame("Turn-by-Turn Navigation", "Destination: Bandra Railway Station Exit (Stop 1)")
    draw.rounded_rectangle([60, 410, 1020, 1400], radius=20, fill=SLATE_200)
    draw.text((250, 880), "[TURN-BY-TURN MAP VIEW]", font=tf, fill=SLATE_700)
    draw.rounded_rectangle([60, 1430, 1020, 1750], radius=16, fill=WHITE, outline=SLATE_200, width=3)
    draw.text((90, 1460), "In 250m, Turn Right onto Station Road", font=hf, fill=FOREST_950)
    draw.text((90, 1520), "Remaining Distance: 1.2 km  •  ETA: 4 mins", font=bf, fill=EMERALD_600)
    draw.text((90, 1570), "Speed: 24 km/h  •  GPS Accuracy: 3.2m", font=mf, fill=SLATE_700)
    draw.rounded_rectangle([60, 1630, 1020, 1710], radius=10, fill=EMERALD_600)
    draw.text((410, 1655), "Arrived at Stop", font=hf, fill=WHITE)
    img.save(os.path.join(OUTPUT_DIR, "15_worker_android_navigation.png"))

    # Fig 10.3: Android QR Scanner & Evidence (Mobile 1080x2400)
    img, draw, (tf, hf, bf, sf, mf) = create_mobile_frame("QR Code Verification & Evidence", "Scan resident QR token and capture 'after' photo.")
    draw.rounded_rectangle([140, 440, 940, 1240], radius=24, fill=SLATE_900)
    draw.text((360, 800), "[CAMERAX SCANNER]", font=hf, fill=WHITE)
    draw.text((320, 860), "Align QR token in viewfinder", font=bf, fill=EMERALD_500)
    draw.rounded_rectangle([60, 1300, 1020, 1500], radius=16, fill=WHITE, outline=SLATE_200, width=3)
    draw.text((90, 1330), "Verification Target: TASK-20261110-B149", font=bf, fill=SLATE_900)
    draw.text((90, 1380), "HMAC-SHA256 Secret Verified (Resident: Rahul S.)", font=hf, fill=EMERALD_600)
    draw.text((90, 1430), "Status: Physically Confirmed at 19.0596° N, 72.8295° E", font=sf, fill=SLATE_700)
    # Evidence Button
    draw.rounded_rectangle([60, 1540, 1020, 1630], radius=12, fill=EMERALD_600)
    draw.text((340, 1570), "Capture After-Photo Evidence", font=hf, fill=WHITE)
    draw.rounded_rectangle([60, 1660, 1020, 1750], radius=12, fill=FOREST_900)
    draw.text((370, 1690), "Complete Collection Stop", font=hf, fill=WHITE)
    img.save(os.path.join(OUTPUT_DIR, "16_worker_android_qr_scanner.png"))

    print(f"[SCREENSHOTS] Successfully generated all 16 screenshots in {OUTPUT_DIR}!")


if __name__ == "__main__":
    generate_all_screenshots()

