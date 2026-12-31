"""
EcoTrace Comprehensive Demonstration Seeder (Phase 12)
Pre-populates full demonstration records across all 13 modules:
- Demo Users (Admin, Resident, Worker, Recycler)
- Worker Profiles & Fleet Vehicles
- Realistic Waste Reports with AI Predictions
- Collection Tasks & Worker Assignments
- Optimized TSP Collection Route with Waypoints
- Cryptographic QR Codes
- Reward Accounts with Double-Entry Ledger Transactions
- System & Resident Notifications
"""
import sys
import os
from datetime import datetime, timezone, timedelta

# Ensure backend directory is in python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.worker_profile import WorkerProfile
from app.models.waste_report import WasteReport
from app.models.ai_prediction import AIPrediction
from app.models.collection_task import CollectionTask
from app.models.assignment import Assignment
from app.models.optimized_route import OptimizedRoute, OptimizedRouteStop
from app.models.qr_code import QRCode
from app.models.reward import RewardAccount, RewardTransaction
from app.models.notification import Notification


def seed_all_demo_data():
    demo_password = os.getenv("DEMO_USER_PASSWORD")
    if not demo_password:
        raise RuntimeError("DEMO_USER_PASSWORD must be set before seeding demo users")

    app = create_app()
    with app.app_context():
        print("[ECOTRACE] Starting Phase 12 comprehensive demo data initialization...")
        db.create_all()

        now = datetime.now(timezone.utc)

        # 1. Users
        users_config = [
            {
                "full_name": "Municipal Admin Officer",
                "email": "admin@ecotrace.org",
                "phone": "+91 9820011223",
                "role": "admin",
                "password": demo_password
            },
            {
                "full_name": "Rahul Sharma",
                "email": "rahul.resident@gmail.com",
                "phone": "+91 9819922334",
                "role": "resident",
                "password": demo_password
            },
            {
                "full_name": "Sunil Jadhav",
                "email": "sunil.worker@ecotrace.org",
                "phone": "+91 9876543210",
                "role": "worker",
                "password": demo_password
            },
            {
                "full_name": "GreenEarth Recycling Hub",
                "email": "greenearth.recycle@ecotrace.org",
                "phone": "+91 9765432109",
                "role": "recycler",
                "password": demo_password
            }
        ]

        users = {}
        for cfg in users_config:
            u = User.query.filter_by(email=cfg["email"]).first()
            if not u:
                u = User(
                    full_name=cfg["full_name"],
                    email=cfg["email"],
                    phone=cfg["phone"],
                    role=cfg["role"]
                )
                u.set_password(cfg["password"])
                db.session.add(u)
                db.session.flush()
            users[cfg["role"]] = u

        admin_user = users["admin"]
        resident_user = users["resident"]
        worker_user = users["worker"]

        # 2. Worker Profile for Sunil
        worker_prof = WorkerProfile.query.filter_by(user_id=worker_user.id).first()
        if not worker_prof:
            worker_prof = WorkerProfile(
                user_id=worker_user.id,
                employee_code="WRK-2026-001",
                department="Sanitation Ward H-West",
                designation="Senior Collection Fleet Driver",
                availability_status="Available"
            )
            db.session.add(worker_prof)
            db.session.flush()

        # 3. Vehicles
        v1 = Vehicle.query.filter_by(registration_number="MH-01-ET-2026").first()
        if not v1:
            v1 = Vehicle(
                registration_number="MH-01-ET-2026",
                vehicle_type="Truck",
                capacity_kg=5000.0,
                capacity_unit="kg",
                fuel_type="Diesel",
                status="Available",
                assigned_worker_id=worker_user.id,
                current_latitude=19.0596,
                current_longitude=72.8295,
                last_location_update=now,
                notes="Central Bandra municipal compactor truck."
            )
            db.session.add(v1)

        v2 = Vehicle.query.filter_by(registration_number="MH-02-ET-2027").first()
        if not v2:
            v2 = Vehicle(
                registration_number="MH-02-ET-2027",
                vehicle_type="Pickup",
                capacity_kg=2500.0,
                capacity_unit="kg",
                fuel_type="Electric",
                status="Available",
                current_latitude=19.0178,
                current_longitude=72.8478,
                last_location_update=now,
                notes="Electric quick-dispatch pickup vehicle."
            )
            db.session.add(v2)
        db.session.flush()

        # 4. Reward Account for Resident Rahul
        reward_acc = RewardAccount.query.filter_by(user_id=resident_user.id).first()
        if not reward_acc:
            reward_acc = RewardAccount(
                user_id=resident_user.id,
                points_balance=250,
                total_points_earned=350,
                total_points_redeemed=100,
                tier="Silver"
            )
            db.session.add(reward_acc)
            db.session.flush()

            tx1 = RewardTransaction(
                account_id=reward_acc.id,
                user_id=resident_user.id,
                points=100,
                transaction_type="Earned",
                reference_key="SEED-EARN-001",
                description="Verified plastic waste collection reward."
            )
            tx2 = RewardTransaction(
                account_id=reward_acc.id,
                user_id=resident_user.id,
                points=150,
                transaction_type="Bonus",
                reference_key="SEED-BONUS-001",
                description="Community clean drive contribution bonus."
            )
            db.session.add_all([tx1, tx2])

        # 5. Waste Reports with AI Predictions
        reports_data = [
            {
                "title": "Overflowing Commercial Dumpster at Bandra Station",
                "description": "High accumulation of plastic packaging bottles and beverage containers near West station exit.",
                "waste_category": "Plastic",
                "predicted_category": "Plastic",
                "confidence": 0.942,
                "lat": 19.0596,
                "lng": 72.8295,
                "address": "Bandra Railway Station West, Mumbai, MH",
                "priority": "high",
                "status": "In Progress"
            },
            {
                "title": "Organic Produce Waste at Dadar Flower Market",
                "description": "Large pile of discarded organic trimmings and decayed vegetable matter blocking pathway.",
                "waste_category": "Organic",
                "predicted_category": "Organic",
                "confidence": 0.915,
                "lat": 19.0178,
                "lng": 72.8478,
                "address": "Dadar Flower & Vegetable Wholesale Market, Mumbai, MH",
                "priority": "high",
                "status": "In Progress"
            },
            {
                "title": "Electronic Hardware & Scrap Metal Accumulation",
                "description": "Discarded consumer appliances, cables, and sheet metal scrap placed near lane junction.",
                "waste_category": "Hazardous",
                "predicted_category": "Hazardous",
                "confidence": 0.884,
                "lat": 19.1136,
                "lng": 72.8697,
                "address": "MIDC Industrial Estate, Andheri East, Mumbai, MH",
                "priority": "medium",
                "status": "Pending"
            },
            {
                "title": "Commercial Cardboard & Paper Waste",
                "description": "Flattened corrugated cartons and paper packaging stacked outside retail complex.",
                "waste_category": "Paper",
                "predicted_category": "Paper",
                "confidence": 0.927,
                "lat": 19.0760,
                "lng": 72.8777,
                "address": "BKC G-Block Commercial Avenue, Mumbai, MH",
                "priority": "normal",
                "status": "Pending"
            }
        ]

        created_reports = []
        for r_data in reports_data:
            existing_r = WasteReport.query.filter_by(title=r_data["title"]).first()
            if not existing_r:
                r = WasteReport(
                    resident_id=resident_user.id,
                    title=r_data["title"],
                    description=r_data["description"],
                    waste_category=r_data["waste_category"],
                    ai_predicted_category=r_data["predicted_category"],
                    ai_confidence=r_data["confidence"],
                    latitude=r_data["lat"],
                    longitude=r_data["lng"],
                    address=r_data["address"],
                    priority=r_data["priority"],
                    status=r_data["status"]
                )
                db.session.add(r)
                db.session.flush()

                # Add AI Prediction record
                pred = AIPrediction(
                    report_id=r.id,
                    predicted_category=r_data["predicted_category"],
                    confidence=r_data["confidence"],
                    model_name="MobileNetV2",
                    model_version="v1.0",
                    prediction_status="completed"
                )
                db.session.add(pred)
                created_reports.append(r)
            else:
                created_reports.append(existing_r)

        db.session.flush()

        # 6. Collection Tasks & Assignments for Reports 1 & 2
        tasks = []
        for rep in created_reports[:2]:
            t = CollectionTask.query.filter_by(report_id=rep.id).first()
            if not t:
                t = CollectionTask(
                    report_id=rep.id,
                    estimated_waste_quantity=150.0,
                    quantity_unit="kg",
                    priority="High",
                    assigned_by=admin_user.id
                )
                db.session.add(t)
                db.session.flush()

                # Add Assignment linking to Sunil Worker
                assign = Assignment(
                    collection_request_id=t.id,
                    worker_id=worker_prof.id,
                    vehicle_id=v1.id,
                    assigned_by=admin_user.id,
                    assignment_status="In Progress"
                )
                db.session.add(assign)
                tasks.append(t)
            else:
                tasks.append(t)

        db.session.flush()

        # 7. QR Codes for the tasks
        for t in tasks:
            qr = QRCode.query.filter_by(collection_task_id=t.id).first()
            if not qr:
                qr = QRCode(
                    label=f"Collection Point - Task {t.task_code}",
                    qr_type="Collection Point",
                    collection_task_id=t.id,
                    latitude=t.report.latitude,
                    longitude=t.report.longitude,
                    address=t.report.address,
                    is_active=True
                )
                db.session.add(qr)

        # 8. Optimized Route for demonstration
        opt_route = OptimizedRoute.query.filter_by(notes="Demo Ward H-West Collection Loop").first()
        if not opt_route:
            opt_route = OptimizedRoute(
                vehicle_id=v1.id,
                worker_id=worker_prof.id,
                created_by=admin_user.id,
                status="Assigned",
                start_latitude=19.0596,
                start_longitude=72.8295,
                total_distance_km=14.8,
                total_duration_minutes=45.0,
                original_distance_km=19.2,
                distance_saved_km=4.4,
                distance_saved_percent=22.9,
                total_waste_kg=300.0,
                optimization_algorithm="Nearest Neighbour + 2-Opt",
                routing_engine="OSRM Driving Engine",
                notes="Demo Ward H-West Collection Loop"
            )
            db.session.add(opt_route)
            db.session.flush()

            for seq, t in enumerate(tasks, start=1):
                stop = OptimizedRouteStop(
                    route_id=opt_route.id,
                    collection_task_id=t.id,
                    stop_order=seq,
                    latitude=t.report.latitude,
                    longitude=t.report.longitude,
                    address=t.report.address,
                    waste_category=t.report.waste_category,
                    priority=t.priority,
                    estimated_quantity=150.0,
                    quantity_unit="kg",
                    distance_from_prev_km=4.2 if seq > 1 else 0.0,
                    duration_from_prev_mins=12.0 if seq > 1 else 0.0,
                    status="Pending"
                )
                db.session.add(stop)

        # 9. Notifications for Resident & Admin
        notifs = [
            {
                "recipient_user_id": resident_user.id,
                "role": "resident",
                "title": "Report Scheduled for Pickup",
                "message": "Your report for Bandra Station dumpster has been assigned to Truck MH-01-ET-2026.",
                "notification_type": "report_status",
                "is_read": False
            },
            {
                "recipient_user_id": resident_user.id,
                "role": "resident",
                "title": "Eco-Points Credited!",
                "message": "You earned 100 Eco-Points for verified plastic waste collection. Current balance: 250 pts.",
                "notification_type": "reward_credited",
                "is_read": True
            },
            {
                "recipient_user_id": admin_user.id,
                "role": "admin",
                "title": "Optimized Route Dispatched",
                "message": "Route 'Demo Ward H-West Collection Loop' with 2 stops dispatched to Sunil Jadhav.",
                "notification_type": "assignment_dispatched",
                "is_read": False
            }
        ]

        for n_data in notifs:
            existing_n = Notification.query.filter_by(
                recipient_user_id=n_data["recipient_user_id"],
                title=n_data["title"]
            ).first()
            if not existing_n:
                n = Notification(
                    recipient_user_id=n_data["recipient_user_id"],
                    role=n_data["role"],
                    title=n_data["title"],
                    message=n_data["message"],
                    notification_type=n_data["notification_type"],
                    is_read=n_data["is_read"]
                )
                db.session.add(n)

        db.session.commit()
        print("[ECOTRACE] Demo data successfully verified and committed!")
        print(f"  - Users: {User.query.count()}")
        print(f"  - Vehicles: {Vehicle.query.count()}")
        print(f"  - Workers: {WorkerProfile.query.count()}")
        print(f"  - Reports: {WasteReport.query.count()}")
        print(f"  - Tasks: {CollectionTask.query.count()}")
        print(f"  - Routes: {OptimizedRoute.query.count()}")
        print(f"  - QR Codes: {QRCode.query.count()}")
        print(f"  - Reward Accounts: {RewardAccount.query.count()}")
        print(f"  - Notifications: {Notification.query.count()}")


if __name__ == "__main__":
    seed_all_demo_data()
