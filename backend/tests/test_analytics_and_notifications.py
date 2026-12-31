import pytest
from datetime import datetime, timedelta, timezone
from flask_jwt_extended import create_access_token

from app import create_app
from app.extensions import db
from app.models.assignment import Assignment
from app.models.collection_evidence import CollectionEvidence
from app.models.collection_task import CollectionTask
from app.models.notification import Notification
from app.models.optimized_route import OptimizedRoute
from app.models.reward import RewardAccount, RewardTransaction
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.waste_report import WasteReport
from app.models.worker_profile import WorkerProfile
from app.services.analytics_service import AnalyticsService
from app.services.hotspot_service import HotspotService
from app.services.notification_service import NotificationService
from app.services.prediction_service import PredictionService
from app.services.report_management_service import ReportManagementService
from app.services.report_service import ReportService
from app.services.worker_service import WorkerService
from test_credentials import TEST_PASSWORD
from testing_config import TestConfig


@pytest.fixture
def analytics_app(tmp_path):
    app = create_app(TestConfig)
    app.config.update(
        TESTING=True,
        UPLOAD_FOLDER=str(tmp_path),
    )

    with app.app_context():
        db.create_all()

        # 1. Admin User
        admin = User(full_name="Municipal Admin", email="admin.analytics@example.test", role="admin")
        admin.set_password(TEST_PASSWORD)

        # 2. Resident Users
        res1 = User(full_name="Pooja Sharma", email="pooja.analytics@example.test", role="resident")
        res1.set_password(TEST_PASSWORD)

        res2 = User(full_name="Karan Mehta", email="karan.analytics@example.test", role="resident")
        res2.set_password(TEST_PASSWORD)

        db.session.add_all([admin, res1, res2])
        db.session.commit()

        # 3. Worker User & Profile
        w_res, _, _ = WorkerService.create_worker({
            "full_name": "Worker Vijay",
            "email": "vijay.worker@example.test",
            "password": TEST_PASSWORD,
            "department": "Zone 1 Operations",
        })
        assert w_res
        worker_user = User.query.filter_by(email="vijay.worker@example.test").first()
        worker_profile = WorkerProfile.query.filter_by(user_id=worker_user.id).first()

        # 4. Vehicle
        vehicle = Vehicle(
            registration_number="MH-01-AN-9900",
            vehicle_type="Compactor Truck",
            capacity_kg=2500.0,
            status="Active",
            assigned_worker_id=worker_user.id,
        )
        db.session.add(vehicle)
        db.session.commit()

        # 5. Waste Reports - Bandra West Cluster (3 reports)
        now = datetime.now(timezone.utc)
        rep_b1 = WasteReport(
            resident_id=res1.id,
            report_code="REP-AN-BANDRA-01",
            title="Bandra Hill Road Plastic Dump",
            waste_category="Plastic",
            latitude=19.0596,
            longitude=72.8295,
            address="Hill Road, Bandra West, Mumbai",
            priority="High",
            status="Pending",
            created_at=now - timedelta(days=2),
        )
        rep_b2 = WasteReport(
            resident_id=res1.id,
            report_code="REP-AN-BANDRA-02",
            title="Bandra Station Organic Waste",
            waste_category="Organic",
            latitude=19.0601,
            longitude=72.8300,
            address="Station Road, Bandra West, Mumbai",
            priority="Medium",
            status="Assigned",
            created_at=now - timedelta(days=3),
        )
        rep_b3 = WasteReport(
            resident_id=res2.id,
            report_code="REP-AN-BANDRA-03",
            title="Bandra Bazar Overflowing Bin",
            waste_category="Plastic",
            latitude=19.0590,
            longitude=72.8288,
            address="Bazar Road, Bandra West, Mumbai",
            priority="Critical",
            status="Pending",
            created_at=now - timedelta(days=1),
        )

        # Andheri East Cluster (2 reports)
        rep_a1 = WasteReport(
            resident_id=res2.id,
            report_code="REP-AN-ANDHERI-01",
            title="MIDC Industrial Waste",
            waste_category="Metal",
            latitude=19.1136,
            longitude=72.8697,
            address="MIDC Central Road, Andheri East, Mumbai",
            priority="High",
            status="In Progress",
            created_at=now - timedelta(days=4),
        )
        rep_a2 = WasteReport(
            resident_id=res1.id,
            report_code="REP-AN-ANDHERI-02",
            title="Chakala Metro Debris",
            waste_category="Metal",
            latitude=19.1140,
            longitude=72.8705,
            address="Chakala Metro Station, Andheri East, Mumbai",
            priority="Normal",
            status="Pending",
            created_at=now - timedelta(days=5),
        )

        # Completed report at Dadar
        rep_d1 = WasteReport(
            resident_id=res1.id,
            report_code="REP-AN-DADAR-01",
            title="Dadar Market E-Waste",
            waste_category="E-Waste",
            latitude=19.0178,
            longitude=72.8478,
            address="Dadar Market, Mumbai",
            priority="Critical",
            status="Completed",
            created_at=now - timedelta(days=6),
        )

        db.session.add_all([rep_b1, rep_b2, rep_b3, rep_a1, rep_a2, rep_d1])
        db.session.commit()

        # 6. Collection Task & Evidence for Dadar
        task_d1 = CollectionTask(
            report_id=rep_d1.id,
            task_code="TSK-AN-DADAR-01",
            status="Completed",
            priority="Critical",
            assigned_worker_id=worker_user.id,
            vehicle_id=vehicle.id,
            estimated_waste_quantity=45.0,
            quantity_unit="kg",
            created_at=now - timedelta(days=6),
            completed_at=now - timedelta(days=5, hours=20),
        )
        db.session.add(task_d1)
        db.session.commit()

        assignment_d1 = Assignment(
            collection_request_id=task_d1.id,
            worker_id=worker_profile.id,
            vehicle_id=vehicle.id,
            assignment_status="Completed",
        )
        db.session.add(assignment_d1)
        db.session.commit()

        evidence = CollectionEvidence(
            assignment_id=assignment_d1.id,
            before_image_path="/uploads/before.jpg",
            after_image_path="/uploads/after.jpg",
            collected_quantity=42.5,
            quantity_unit="kg",
            submitted_at=now - timedelta(days=5, hours=20),
            verification_status="Verified",
        )
        db.session.add(evidence)

        # 7. Optimized Route
        route = OptimizedRoute(
            route_code="RT-AN-20261109-01",
            vehicle_id=vehicle.id,
            worker_id=worker_profile.id,
            created_by=admin.id,
            status="Completed",
            start_latitude=19.0760,
            start_longitude=72.8777,
            total_distance_km=18.6,
            total_duration_minutes=54.0,
            total_waste_kg=42.5,
            created_at=now - timedelta(days=2),
        )
        db.session.add(route)

        # 8. Reward Account & Transaction
        account = RewardAccount(
            user_id=res1.id,
            points_balance=60,
            total_points_earned=60,
            tier="Silver",
        )
        db.session.add(account)
        db.session.flush()

        tx = RewardTransaction(
            account_id=account.id,
            user_id=res1.id,
            report_id=rep_d1.id,
            points=60,
            transaction_type="earn",
            reference_key="AN-TX-001",
            description="Verified collection reward",
            created_at=now - timedelta(days=5),
        )
        db.session.add(tx)
        db.session.commit()

    return app


@pytest.fixture
def client(analytics_app):
    return analytics_app.test_client()


@pytest.fixture
def admin_token(analytics_app):
    with analytics_app.app_context():
        admin = User.query.filter_by(role="admin").first()
        return create_access_token(identity=str(admin.id), additional_claims={"role": "admin"})


@pytest.fixture
def resident_token(analytics_app):
    with analytics_app.app_context():
        res = User.query.filter_by(email="pooja.analytics@example.test").first()
        return create_access_token(identity=str(res.id), additional_claims={"role": "resident"})


@pytest.fixture
def worker_token(analytics_app):
    with analytics_app.app_context():
        worker = User.query.filter_by(role="worker").first()
        return create_access_token(identity=str(worker.id), additional_claims={"role": "worker"})


# ============================================================================
# 1. NOTIFICATION SERVICE & IDEMPOTENCY TESTS
# ============================================================================

def test_notification_creation_and_idempotency(analytics_app):
    with analytics_app.app_context():
        res = User.query.filter_by(role="resident").first()
        event_key = "test_evt_idemp_001"

        n1 = NotificationService.create_notification(
            recipient_user_id=res.id,
            role="resident",
            notification_type="report_submitted",
            title="Report Logged",
            message="Your report has been logged successfully.",
            event_key=event_key,
        )
        assert n1 is not None
        assert n1.id is not None
        assert n1.is_read is False

        # Duplicate creation with same event_key must return existing instance without insert
        n2 = NotificationService.create_notification(
            recipient_user_id=res.id,
            role="resident",
            notification_type="report_submitted",
            title="Report Logged Duplicate",
            message="Duplicate attempt",
            event_key=event_key,
        )
        assert n2.id == n1.id
        total_with_key = Notification.query.filter_by(event_key=event_key).count()
        assert total_with_key == 1


def test_user_notification_retrieval_and_filtering(analytics_app):
    with analytics_app.app_context():
        res = User.query.filter_by(email="pooja.analytics@example.test").first()

        # Create 2 unread, 1 read
        NotificationService.create_notification(
            recipient_user_id=res.id,
            role="resident",
            notification_type="report_submitted",
            title="Alert 1",
            message="Msg 1",
            event_key="evt_user_1",
        )
        NotificationService.create_notification(
            recipient_user_id=res.id,
            role="resident",
            notification_type="report_submitted",
            title="Alert 2",
            message="Msg 2",
            event_key="evt_user_2",
        )
        n3 = NotificationService.create_notification(
            recipient_user_id=res.id,
            role="resident",
            notification_type="reward_credited",
            title="Alert 3",
            message="Msg 3",
            event_key="evt_user_3",
        )
        NotificationService.mark_as_read(n3.id, res.id)

        unread_count = NotificationService.get_unread_count(res.id)
        assert unread_count >= 2

        unread_data = NotificationService.get_user_notifications(user_id=res.id, is_read=False)
        assert all(n["is_read"] is False for n in unread_data["notifications"])


def test_mark_notification_as_read_and_mark_all(analytics_app):
    with analytics_app.app_context():
        res = User.query.filter_by(email="pooja.analytics@example.test").first()
        n = NotificationService.create_notification(
            recipient_user_id=res.id,
            role="resident",
            notification_type="report_submitted",
            title="Test Read",
            message="To be marked read",
            event_key="evt_mark_read_01",
        )
        assert n.is_read is False

        updated, err = NotificationService.mark_as_read(n.id, res.id)
        assert err is None
        assert updated["is_read"] is True
        assert updated["read_at"] is not None

        # Mark all as read
        NotificationService.create_notification(
            recipient_user_id=res.id,
            role="resident",
            notification_type="alert",
            title="Unread 1",
            message="Unread text",
            event_key="evt_mark_all_01",
        )
        count_marked = NotificationService.mark_all_as_read(res.id)
        assert count_marked >= 1
        assert NotificationService.get_unread_count(res.id) == 0


def test_notifications_rest_endpoints(client, resident_token):
    headers = {"Authorization": f"Bearer {resident_token}"}

    # 1. List notifications
    res = client.get("/api/v1/notifications", headers=headers)
    assert res.status_code == 200
    body = res.get_json()
    assert body["status"] == "success"
    assert "notifications" in body["data"]

    # 2. Unread count
    res_count = client.get("/api/v1/notifications/unread-count", headers=headers)
    assert res_count.status_code == 200
    assert "unread_count" in res_count.get_json()

    # 3. Mark all read
    res_all = client.post("/api/v1/notifications/mark-all-read", headers=headers)
    assert res_all.status_code == 200
    assert res_all.get_json()["status"] == "success"


# ============================================================================
# 2. ANALYTICS SERVICE & REST API TESTS
# ============================================================================

def test_analytics_date_range_parsing():
    now = datetime.now(timezone.utc)

    # Today
    s, e = AnalyticsService.parse_date_range("today")
    assert s.date() == now.date()

    # 7d
    s7, e7 = AnalyticsService.parse_date_range("7d")
    assert (e7 - s7).days == 7

    # 30d
    s30, e30 = AnalyticsService.parse_date_range("30d")
    assert (e30 - s30).days == 30

    # Custom
    start_str = "2026-11-01T00:00:00Z"
    end_str = "2026-11-08T23:59:59Z"
    sc, ec = AnalyticsService.parse_date_range("custom", start_str, end_str)
    assert sc.year == 2026 and sc.month == 11 and sc.day == 1
    assert ec.year == 2026 and ec.month == 11 and ec.day == 8


def test_analytics_overview_kpis_and_distributions(analytics_app):
    with analytics_app.app_context():
        start_dt, end_dt = AnalyticsService.parse_date_range("30d")
        kpis = AnalyticsService.get_overview_kpis(start_dt, end_dt)

        assert kpis["total_reports"] >= 6
        assert kpis["resolved_reports"] >= 1
        assert kpis["pending_reports"] >= 4
        assert kpis["resolution_rate"] > 0.0
        assert kpis["total_waste_collected_kg"] == 42.5
        assert kpis["total_distance_km"] == 18.6
        assert kpis["active_vehicles_count"] >= 1
        assert kpis["active_workers_count"] >= 1
        assert kpis["total_reward_points_awarded"] == 60

        # Trends
        trends = AnalyticsService.get_trend_data(start_dt, end_dt)
        assert len(trends) > 0
        assert any(t["reports_submitted"] > 0 for t in trends)

        # Categories
        cats = AnalyticsService.get_category_breakdown(start_dt, end_dt)
        cat_names = [c["category"].lower() for c in cats]
        assert "plastic" in cat_names
        assert "metal" in cat_names

        # Priorities
        prios = AnalyticsService.get_priority_distribution(start_dt, end_dt)
        prio_names = [p["priority"].lower() for p in prios]
        assert any(p in prio_names for p in ["critical", "high", "medium"])

        # Leaderboard
        board = AnalyticsService.get_worker_leaderboard(start_dt, end_dt)
        assert len(board) >= 1
        top_worker = board[0]
        assert top_worker["completed_count"] >= 1


def test_analytics_rbac_protection(client, resident_token, admin_token):
    # Resident must be forbidden
    res_forbidden = client.get(
        "/api/v1/analytics/overview",
        headers={"Authorization": f"Bearer {resident_token}"}
    )
    assert res_forbidden.status_code == 403

    # Admin is authorized
    res_admin = client.get(
        "/api/v1/analytics/overview?range=30d",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert res_admin.status_code == 200
    body = res_admin.get_json()
    assert body["status"] == "success"
    assert "kpis" in body["data"]
    assert "trends" in body["data"]
    assert "categories" in body["data"]


# ============================================================================
# 3. SPATIAL HOTSPOT CLUSTERING & SEVERITY TESTS
# ============================================================================

def test_hotspot_spatial_clustering(analytics_app, client, admin_token):
    with analytics_app.app_context():
        hotspots = HotspotService.detect_hotspots(cluster_radius=500.0, min_reports=2)
        assert len(hotspots) >= 2  # Bandra West cluster and Andheri East cluster

        bandra_hs = next((h for h in hotspots if "Bandra" in h["location_name"] or h["total_reports"] >= 3), None)
        assert bandra_hs is not None
        assert bandra_hs["total_reports"] >= 3
        assert bandra_hs["unresolved_reports"] >= 3
        assert bandra_hs["severity"] in ["Medium", "High", "Critical"]
        assert bandra_hs["dominant_category"].lower() in ["plastic", "organic"]

    # Test via API
    res = client.get(
        "/api/v1/analytics/hotspots?radius=500&min_reports=2",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "success"
    assert data["count"] >= 2
    assert len(data["hotspots"]) >= 2


# ============================================================================
# 4. PREDICTIVE ACCUMULATION ENGINE TESTS
# ============================================================================

def test_predictive_accumulation_engine(analytics_app, client, admin_token):
    with analytics_app.app_context():
        predictions = PredictionService.generate_zone_predictions(cluster_radius=500.0)
        assert len(predictions) >= 1

        top_pred = predictions[0]
        assert top_pred["is_prediction"] is True
        assert "Statistical Estimate" in top_pred["disclaimer"]
        assert top_pred["predicted_reports_next_7d"] >= 0.0
        assert top_pred["predicted_waste_volume_kg"] >= 0.0
        assert 0.0 < top_pred["confidence_score"] <= 1.0
        assert top_pred["confidence_level"] in ["High", "Moderate", "Low (Sparse Data)"]
        assert len(top_pred["confidence_interval"]) == 2
        assert "recommended_frequency" in top_pred

    # Test REST API
    res = client.get(
        "/api/v1/analytics/predictions",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "success"
    assert "predictions" in data
    assert "Statistical Estimate" in data["disclaimer"]


# ============================================================================
# 5. AUTOMATED BUSINESS EVENT NOTIFICATION TRIGGERS
# ============================================================================

def test_automated_notification_on_report_submission_and_approval(analytics_app):
    with analytics_app.app_context():
        res = User.query.filter_by(role="resident").first()
        admin = User.query.filter_by(role="admin").first()

        # 1. Report submission trigger
        success, report_data, status_code = ReportService.create_report(
            user_id=res.id,
            user_role="resident",
            form_data={
                "title": "Fresh Report Near Dadar Flower Market",
                "waste_category": "Organic",
                "latitude": 19.0180,
                "longitude": 72.8480,
                "address": "Dadar Flower Market, Mumbai",
                "priority": "High",
            },
            file_storage=None,
        )
        assert success
        report_id = report_data["id"]

        # Check resident received submission notification
        res_notif = Notification.query.filter_by(
            recipient_user_id=res.id,
            related_entity_type="waste_report",
            related_entity_id=report_id,
            notification_type="report_submitted",
        ).first()
        assert res_notif is not None
        assert "submitted" in res_notif.message.lower()

        # Check admin received submission notification
        admin_notif = Notification.query.filter_by(
            recipient_user_id=admin.id,
            related_entity_type="waste_report",
            related_entity_id=report_id,
        ).first()
        assert admin_notif is not None

        # 2. Report approval trigger
        app_success, _, _ = ReportManagementService.approve_report(report_id, admin.id)
        assert app_success

        approved_notif = Notification.query.filter_by(
            recipient_user_id=res.id,
            related_entity_type="waste_report",
            related_entity_id=report_id,
            notification_type="report_approved",
        ).first()
        assert approved_notif is not None
        assert "approved" in approved_notif.title.lower()
