import pytest
from flask_jwt_extended import create_access_token

from app import create_app
from app.extensions import db
from app.models.assignment import Assignment
from app.models.collection_evidence import CollectionEvidence
from app.models.collection_task import CollectionTask
from app.models.qr_code import QRCode, QRVerification
from app.models.reward import RewardAccount, RewardTransaction
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.waste_report import WasteReport
from app.models.worker_profile import WorkerProfile
from app.services.qr_service import QRService
from app.services.reward_service import RewardService
from app.services.worker_service import WorkerService
from test_credentials import TEST_PASSWORD
from testing_config import TestConfig


@pytest.fixture
def qr_app(tmp_path):
    app = create_app(TestConfig)
    app.config.update(
        TESTING=True,
        UPLOAD_FOLDER=str(tmp_path),
        QR_VERIFICATION_MAX_DISTANCE_METERS=500.0,
    )

    with app.app_context():
        db.create_all()

        # 1. Admin
        admin = User(full_name="Admin Chief", email="admin.qr@example.test", role="admin")
        admin.set_password(TEST_PASSWORD)

        # 2. Resident 1
        resident_1 = User(full_name="Ananya Resident", email="ananya@example.test", role="resident")
        resident_1.set_password(TEST_PASSWORD)

        # 3. Resident 2
        resident_2 = User(full_name="Vikram Resident", email="vikram@example.test", role="resident")
        resident_2.set_password(TEST_PASSWORD)

        db.session.add_all([admin, resident_1, resident_2])
        db.session.commit()

        # 4. Worker 1
        w1_res, _, _ = WorkerService.create_worker({
            "full_name": "Worker Ramesh",
            "email": "worker.ramesh@example.test",
            "password": TEST_PASSWORD,
            "department": "Zone 1 Operations",
        })
        assert w1_res
        worker_user_1 = User.query.filter_by(email="worker.ramesh@example.test").first()
        worker_profile_1 = WorkerProfile.query.filter_by(user_id=worker_user_1.id).first()

        # 5. Worker 2
        w2_res, _, _ = WorkerService.create_worker({
            "full_name": "Worker Suresh",
            "email": "worker.suresh@example.test",
            "password": TEST_PASSWORD,
            "department": "Zone 2 Operations",
        })
        assert w2_res
        worker_user_2 = User.query.filter_by(email="worker.suresh@example.test").first()
        worker_profile_2 = WorkerProfile.query.filter_by(user_id=worker_user_2.id).first()

        # 6. Vehicle
        vehicle = Vehicle(
            registration_number="MH-01-QR-1000",
            vehicle_type="Compact Van",
            capacity_kg=600.0,
            status="Available",
            assigned_worker_id=worker_user_1.id,
        )
        db.session.add(vehicle)
        db.session.commit()

        # 7. Waste Report at Dadar West (19.0178, 72.8478)
        report = WasteReport(
            resident_id=resident_1.id,
            report_code="REP-QR-20261109-001",
            title="Dadar West Plastic & E-Waste Dump",
            waste_category="E-Waste",
            latitude=19.0178,
            longitude=72.8478,
            address="Dadar West Station Area, Mumbai",
            priority="Critical",
            status="Assigned",
        )
        db.session.add(report)
        db.session.flush()

        # 8. Collection Task
        task = CollectionTask(
            report_id=report.id,
            task_code="TSK-QR-20261109-001",
            status="In Progress",
            priority="Critical",
            estimated_waste_quantity=35.0,
        )
        db.session.add(task)
        db.session.flush()

        # 9. Assignment for Worker 1
        assignment_1 = Assignment(
            collection_request_id=task.id,
            worker_id=worker_profile_1.id,
            vehicle_id=vehicle.id,
            assignment_status="In Progress",
        )
        db.session.add(assignment_1)
        db.session.commit()

        # 10. Registered QR code for Dadar West collection point
        qr = QRCode(
            code="ECO-QR-DADAR-001",
            label="Dadar West E-Waste Collection Bin",
            qr_type="Smart Bin",
            latitude=19.0178,
            longitude=72.8478,
            address="Dadar West Station Area",
            collection_task_id=task.id,
            is_active=True,
            created_by=admin.id,
        )
        # 11. Deactivated QR code for testing inactive rejection
        inactive_qr = QRCode(
            code="ECO-QR-INACTIVE-001",
            label="Deactivated Municipal Bin",
            qr_type="Smart Bin",
            latitude=19.0178,
            longitude=72.8478,
            collection_task_id=task.id,
            is_active=False,
            created_by=admin.id,
        )
        db.session.add_all([qr, inactive_qr])

        # 12. Rejected Report for testing reward eligibility
        rejected_report = WasteReport(
            resident_id=resident_1.id,
            report_code="REP-QR-REJECTED-001",
            title="Rejected Report Spam",
            waste_category="Mixed",
            status="Rejected",
            priority="Normal",
        )
        db.session.add(rejected_report)
        db.session.flush()

        # 13. Completed Task without QR Verification for unverified testing
        unverified_report = WasteReport(
            resident_id=resident_1.id,
            report_code="REP-QR-UNVERIFIED-001",
            title="Unverified Cleanup",
            waste_category="Plastic",
            status="Resolved",
            priority="High",
        )
        db.session.add(unverified_report)
        db.session.flush()

        unverified_task = CollectionTask(
            report_id=unverified_report.id,
            task_code="TSK-QR-UNVERIFIED-001",
            status="Completed",
            priority="High",
        )
        db.session.add(unverified_task)
        db.session.flush()

        unverified_assignment = Assignment(
            collection_request_id=unverified_task.id,
            worker_id=worker_profile_1.id,
            vehicle_id=vehicle.id,
            assignment_status="Completed",
        )
        db.session.add(unverified_assignment)

        db.session.commit()

        app.test_ids = {
            "admin_id": admin.id,
            "resident_1_id": resident_1.id,
            "resident_2_id": resident_2.id,
            "worker_user_1_id": worker_user_1.id,
            "worker_profile_1_id": worker_profile_1.id,
            "worker_user_2_id": worker_user_2.id,
            "worker_profile_2_id": worker_profile_2.id,
            "vehicle_id": vehicle.id,
            "report_id": report.id,
            "task_id": task.id,
            "assignment_1_id": assignment_1.id,
            "qr_id": qr.id,
            "qr_code": qr.code,
            "inactive_qr_code": inactive_qr.code,
            "rejected_report_id": rejected_report.id,
            "unverified_report_id": unverified_report.id,
        }

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(qr_app):
    return qr_app.test_client()


def get_token_header(app, user_id):
    with app.app_context():
        token = create_access_token(identity=str(user_id))
    return {"Authorization": f"Bearer {token}"}


# =========================================================================
# 1. QR Security & Verification Tests
# =========================================================================

def test_valid_qr_verification(qr_app, client):
    worker_hdr = get_token_header(qr_app, qr_app.test_ids["worker_user_1_id"])

    # Worker arrives at Dadar West (coords within 50 meters)
    res = client.post(
        "/api/v1/worker/qr/verify",
        headers=worker_hdr,
        json={
            "qr_code": qr_app.test_ids["qr_code"],
            "assignment_id": qr_app.test_ids["assignment_1_id"],
            "latitude": 19.0180,
            "longitude": 72.8480,
        },
    )
    assert res.status_code == 200, res.get_json()
    data = res.get_json()["data"]
    assert data["verified"] is True
    assert data["already_verified"] is False
    assert data["verification"]["verification_status"] == "Verified"
    assert data["verification"]["verification_method"] == "Camera Scan"


def test_invalid_qr_identifier(qr_app, client):
    worker_hdr = get_token_header(qr_app, qr_app.test_ids["worker_user_1_id"])

    res = client.post(
        "/api/v1/worker/qr/verify",
        headers=worker_hdr,
        json={
            "qr_code": "FAKE-QR-TOKEN-9999",
            "assignment_id": qr_app.test_ids["assignment_1_id"],
            "latitude": 19.0178,
            "longitude": 72.8478,
        },
    )
    assert res.status_code == 400
    assert "Invalid or unrecognized" in res.get_json()["message"]


def test_inactive_qr(qr_app, client):
    worker_hdr = get_token_header(qr_app, qr_app.test_ids["worker_user_1_id"])
    res = client.post(
        "/api/v1/worker/qr/verify",
        headers=worker_hdr,
        json={
            "qr_code": qr_app.test_ids["inactive_qr_code"],
            "assignment_id": qr_app.test_ids["assignment_1_id"],
        },
    )
    assert res.status_code == 400
    assert "deactivated" in res.get_json()["message"].lower()
    assert "deactivated" in res.get_json()["message"].lower()


def test_missing_jwt_rejected(qr_app, client):
    res = client.post(
        "/api/v1/worker/qr/verify",
        json={"qr_code": qr_app.test_ids["qr_code"], "assignment_id": 1},
    )
    assert res.status_code == 401


def test_unauthorized_resident_rejected(qr_app, client):
    res_hdr = get_token_header(qr_app, qr_app.test_ids["resident_1_id"])
    res = client.post(
        "/api/v1/worker/qr/verify",
        headers=res_hdr,
        json={"qr_code": qr_app.test_ids["qr_code"], "assignment_id": qr_app.test_ids["assignment_1_id"]},
    )
    assert res.status_code == 403


def test_unauthorized_admin_rejected_from_worker_verification(qr_app, client):
    admin_hdr = get_token_header(qr_app, qr_app.test_ids["admin_id"])
    res = client.post(
        "/api/v1/worker/qr/verify",
        headers=admin_hdr,
        json={"qr_code": qr_app.test_ids["qr_code"], "assignment_id": qr_app.test_ids["assignment_1_id"]},
    )
    assert res.status_code == 403


def test_worker_cannot_verify_another_workers_assignment(qr_app, client):
    # Worker 2 attempts to verify Worker 1's assignment
    w2_hdr = get_token_header(qr_app, qr_app.test_ids["worker_user_2_id"])
    res = client.post(
        "/api/v1/worker/qr/verify",
        headers=w2_hdr,
        json={
            "qr_code": qr_app.test_ids["qr_code"],
            "assignment_id": qr_app.test_ids["assignment_1_id"],
        },
    )
    assert res.status_code == 403
    assert "another worker" in res.get_json()["message"].lower()


def test_duplicate_qr_verification_is_idempotent(qr_app, client):
    worker_hdr = get_token_header(qr_app, qr_app.test_ids["worker_user_1_id"])

    # First verification
    res1 = client.post(
        "/api/v1/worker/qr/verify",
        headers=worker_hdr,
        json={
            "qr_code": qr_app.test_ids["qr_code"],
            "assignment_id": qr_app.test_ids["assignment_1_id"],
            "latitude": 19.0178,
            "longitude": 72.8478,
        },
    )
    assert res1.status_code == 200
    assert res1.get_json()["data"]["already_verified"] is False

    # Second verification with same code
    res2 = client.post(
        "/api/v1/worker/qr/verify",
        headers=worker_hdr,
        json={
            "qr_code": qr_app.test_ids["qr_code"],
            "assignment_id": qr_app.test_ids["assignment_1_id"],
            "latitude": 19.0178,
            "longitude": 72.8478,
        },
    )
    assert res2.status_code == 200
    assert res2.get_json()["data"]["already_verified"] is True

    # Confirm only one verification record exists in DB
    with qr_app.app_context():
        count = QRVerification.query.filter_by(
            assignment_id=qr_app.test_ids["assignment_1_id"],
            verification_status="Verified",
        ).count()
        assert count == 1


def test_gps_location_outside_configured_radius_rejected(qr_app, client):
    worker_hdr = get_token_header(qr_app, qr_app.test_ids["worker_user_1_id"])

    # Worker reports location at Churchgate (18.9322, 72.8264) - ~10km away from Dadar
    res = client.post(
        "/api/v1/worker/qr/verify",
        headers=worker_hdr,
        json={
            "qr_code": qr_app.test_ids["qr_code"],
            "assignment_id": qr_app.test_ids["assignment_1_id"],
            "latitude": 18.9322,
            "longitude": 72.8264,
        },
    )
    assert res.status_code == 400
    assert "Location mismatch" in res.get_json()["message"]


def test_manual_task_code_fallback(qr_app, client):
    worker_hdr = get_token_header(qr_app, qr_app.test_ids["worker_user_1_id"])

    # Enter task code manually (camera disabled fallback)
    res = client.post(
        "/api/v1/worker/qr/verify",
        headers=worker_hdr,
        json={
            "qr_code": "TSK-QR-20261109-001",
            "assignment_id": qr_app.test_ids["assignment_1_id"],
            "latitude": 19.0178,
            "longitude": 72.8478,
        },
    )
    assert res.status_code == 200
    data = res.get_json()["data"]
    assert data["verified"] is True
    assert data["verification"]["verification_method"] == "Manual Entry"


# =========================================================================
# 2. Resident Reward Points System Tests
# =========================================================================

def test_pending_report_earns_no_points(qr_app, client):
    with qr_app.app_context():
        # Change report status back to Pending
        rep = db.session.get(WasteReport, qr_app.test_ids["report_id"])
        rep.status = "Pending"
        task = db.session.get(CollectionTask, qr_app.test_ids["task_id"])
        task.status = "Queued"
        db.session.commit()

    admin_hdr = get_token_header(qr_app, qr_app.test_ids["admin_id"])
    res = client.post(
        f"/api/v1/admin/rewards/award/{qr_app.test_ids['report_id']}",
        headers=admin_hdr,
    )
    assert res.status_code == 400
    assert "not yet fully completed" in res.get_json()["message"]


def test_rejected_report_earns_no_points(qr_app, client):
    admin_hdr = get_token_header(qr_app, qr_app.test_ids["admin_id"])
    res = client.post(
        f"/api/v1/admin/rewards/award/{qr_app.test_ids['rejected_report_id']}",
        headers=admin_hdr,
    )
    assert res.status_code == 400
    assert "Rejected" in res.get_json()["message"]


def test_unverified_collection_earns_no_points(qr_app, client):
    admin_hdr = get_token_header(qr_app, qr_app.test_ids["admin_id"])
    res = client.post(
        f"/api/v1/admin/rewards/award/{qr_app.test_ids['unverified_report_id']}",
        headers=admin_hdr,
    )
    assert res.status_code == 400
    assert "QR verification was not completed" in res.get_json()["message"]


def test_eligible_completed_report_earns_points_and_idempotency(qr_app, client):
    admin_hdr = get_token_header(qr_app, qr_app.test_ids["admin_id"])
    worker_hdr = get_token_header(qr_app, qr_app.test_ids["worker_user_1_id"])
    resident_hdr = get_token_header(qr_app, qr_app.test_ids["resident_1_id"])

    # 1. Worker verifies on-site arrival via QR
    qr_res = client.post(
        "/api/v1/worker/qr/verify",
        headers=worker_hdr,
        json={
            "qr_code": qr_app.test_ids["qr_code"],
            "assignment_id": qr_app.test_ids["assignment_1_id"],
            "latitude": 19.0178,
            "longitude": 72.8478,
        },
    )
    assert qr_res.status_code == 200

    # 2. Add collection evidence & complete task
    with qr_app.app_context():
        evidence = CollectionEvidence(
            assignment_id=qr_app.test_ids["assignment_1_id"],
            before_image_path="collection-evidence/before.jpg",
            after_image_path="collection-evidence/after.jpg",
            collected_quantity=35.0,
            quantity_unit="kg",
            verification_status="Verified",
        )
        db.session.add(evidence)

        assignment = db.session.get(Assignment, qr_app.test_ids["assignment_1_id"])
        assignment.assignment_status = "Completed"
        task = db.session.get(CollectionTask, qr_app.test_ids["task_id"])
        task.status = "Completed"
        report = db.session.get(WasteReport, qr_app.test_ids["report_id"])
        report.status = "Resolved"
        db.session.commit()

    # 3. Check resident reward eligibility endpoint
    elig_res = client.get(
        f"/api/v1/resident/rewards/eligibility/{qr_app.test_ids['report_id']}",
        headers=resident_hdr,
    )
    assert elig_res.status_code == 200
    elig_data = elig_res.get_json()["data"]
    assert elig_data["is_eligible"] is True
    # E-Waste (75) + Critical Priority Bonus (25) = 100 points
    assert elig_data["estimated_points"] == 100

    # 4. Award points
    award_res = client.post(
        f"/api/v1/admin/rewards/award/{qr_app.test_ids['report_id']}",
        headers=admin_hdr,
    )
    assert award_res.status_code == 201, award_res.get_json()
    award_data = award_res.get_json()["data"]
    assert award_data["awarded"] is True
    assert award_data["points"] == 100
    assert award_data["new_balance"] == 100

    # 5. Verify resident rewards summary
    summary_res = client.get("/api/v1/resident/rewards", headers=resident_hdr)
    assert summary_res.status_code == 200
    sum_data = summary_res.get_json()["data"]
    assert sum_data["account"]["points_balance"] == 100
    assert sum_data["account"]["total_points_earned"] == 100
    assert len(sum_data["transactions"]) == 1
    assert sum_data["transactions"][0]["points"] == 100

    # 6. IDEMPOTENCY TEST: Award again for same report
    dup_res = client.post(
        f"/api/v1/admin/rewards/award/{qr_app.test_ids['report_id']}",
        headers=admin_hdr,
    )
    assert dup_res.status_code == 200
    assert dup_res.get_json()["data"]["already_awarded"] is True

    # Balance must NOT increase again
    summary_res2 = client.get("/api/v1/resident/rewards", headers=resident_hdr)
    assert summary_res2.get_json()["data"]["account"]["points_balance"] == 100


def test_resident_isolation(qr_app, client):
    res1_hdr = get_token_header(qr_app, qr_app.test_ids["resident_1_id"])
    res2_hdr = get_token_header(qr_app, qr_app.test_ids["resident_2_id"])

    # Credit points to Resident 1
    with qr_app.app_context():
        account1 = RewardService.get_or_create_account(qr_app.test_ids["resident_1_id"])
        account1.points_balance = 250
        account1.total_points_earned = 250
        db.session.commit()

    # Resident 1 sees 250
    s1 = client.get("/api/v1/resident/rewards", headers=res1_hdr).get_json()["data"]
    assert s1["account"]["points_balance"] == 250

    # Resident 2 sees 0
    s2 = client.get("/api/v1/resident/rewards", headers=res2_hdr).get_json()["data"]
    assert s2["account"]["points_balance"] == 0


def test_admin_qr_management_crud(qr_app, client):
    admin_hdr = get_token_header(qr_app, qr_app.test_ids["admin_id"])

    # 1. Generate new QR
    gen_res = client.post(
        "/api/v1/admin/qr/generate",
        headers=admin_hdr,
        json={
            "label": "Bandra Kurla Recycler Bin #1",
            "qr_type": "Smart Bin",
            "latitude": 19.0657,
            "longitude": 72.8687,
            "address": "BKC G-Block",
        },
    )
    assert gen_res.status_code == 201
    created_qr = gen_res.get_json()["data"]
    qr_id = created_qr["id"]
    original_code = created_qr["code"]

    # 2. List QR codes
    list_res = client.get("/api/v1/admin/qr?search=Bandra", headers=admin_hdr)
    assert list_res.status_code == 200
    items = list_res.get_json()["data"]["items"]
    assert any(item["id"] == qr_id for item in items)

    # 3. Deactivate QR code
    deact_res = client.patch(
        f"/api/v1/admin/qr/{qr_id}/status",
        headers=admin_hdr,
        json={"is_active": False},
    )
    assert deact_res.status_code == 200
    assert deact_res.get_json()["data"]["is_active"] is False

    # 4. Regenerate QR code
    regen_res = client.post(
        f"/api/v1/admin/qr/{qr_id}/regenerate",
        headers=admin_hdr,
    )
    assert regen_res.status_code == 200
    new_qr = regen_res.get_json()["data"]
    assert new_qr["code"] != original_code
    assert new_qr["is_active"] is True
