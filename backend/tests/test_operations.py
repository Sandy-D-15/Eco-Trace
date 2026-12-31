import io

import pytest
from PIL import Image
from flask_jwt_extended import create_access_token

from app import create_app
from app.extensions import db
from app.models.assignment import Assignment
from app.models.collection_task import CollectionTask
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.waste_report import WasteReport
from app.services.worker_service import WorkerService
from test_credentials import TEST_PASSWORD
from testing_config import TestConfig


@pytest.fixture
def operations_app(tmp_path):
    app = create_app(TestConfig)
    app.config.update(
        TESTING=True,
        UPLOAD_FOLDER=str(tmp_path),
    )
    with app.app_context():
        db.create_all()
        admin = User(full_name="Operations Admin", email="ops-admin@example.test", role="admin")
        resident = User(full_name="Resident", email="ops-resident@example.test", role="resident")
        admin.set_password(TEST_PASSWORD)
        resident.set_password(TEST_PASSWORD)
        db.session.add_all([admin, resident])
        db.session.commit()
        app.operation_user_ids = {"admin": admin.id, "resident": resident.id}
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(operations_app):
    return operations_app.test_client()


def headers(app, user_id):
    with app.app_context():
        token = create_access_token(identity=str(user_id))
    return {"Authorization": f"Bearer {token}"}


def create_worker(client, admin_headers, email="worker@example.test"):
    response = client.post(
        "/api/v1/admin/workers",
        headers=admin_headers,
        json={
            "full_name": "Collection Worker",
            "email": email,
            "password": TEST_PASSWORD,
            "department": "Sanitation",
        },
    )
    assert response.status_code == 201, response.get_json()
    return response.get_json()["data"]


def create_vehicle(client, admin_headers, registration="MH01-OPS-01"):
    response = client.post(
        "/api/v1/admin/vehicles",
        headers=admin_headers,
        json={
            "registration_number": registration,
            "vehicle_type": "Garbage Truck",
            "capacity_kg": 1000,
            "capacity_unit": "kg",
        },
    )
    assert response.status_code == 201, response.get_json()
    return response.get_json()["data"]


def create_approved_report(app):
    with app.app_context():
        report = WasteReport(
            resident_id=app.operation_user_ids["resident"],
            title="Approved roadside waste",
            description="Plastic and paper waste beside the municipal bin",
            waste_category="Mixed Waste",
            address="Main Road",
            status="Approved",
        )
        db.session.add(report)
        db.session.commit()
        return report.id


def test_worker_collection_evidence_completion_flow(client, operations_app):
    admin_headers = headers(operations_app, operations_app.operation_user_ids["admin"])
    worker = create_worker(client, admin_headers)
    vehicle = create_vehicle(client, admin_headers)
    report_id = create_approved_report(operations_app)

    created = client.post(
        "/api/v1/admin/collections",
        headers=admin_headers,
        json={
            "report_id": report_id,
            "priority": "High",
            "estimated_waste_quantity": 25,
            "quantity_unit": "kg",
        },
    )
    assert created.status_code == 201, created.get_json()
    request_id = created.get_json()["data"]["id"]

    assigned = client.post(
        f"/api/v1/admin/collections/{request_id}/assign",
        headers=admin_headers,
        json={"worker_id": worker["id"], "vehicle_id": vehicle["id"]},
    )
    assert assigned.status_code == 201, assigned.get_json()
    assignment_id = assigned.get_json()["data"]["id"]
    worker_headers = headers(operations_app, worker["user_id"])

    assert client.post(
        f"/api/v1/worker/assignments/{assignment_id}/accept",
        headers=worker_headers,
    ).status_code == 200
    assert client.post(
        f"/api/v1/worker/assignments/{assignment_id}/start",
        headers=worker_headers,
    ).status_code == 200

    image = io.BytesIO()
    Image.new("RGB", (1, 1), color="green").save(image, format="PNG")
    png = image.getvalue()
    evidence = client.post(
        f"/api/v1/worker/assignments/{assignment_id}/evidence",
        headers=worker_headers,
        data={
            "collected_quantity": "23.5",
            "quantity_unit": "kg",
            "notes": "Waste removed and area cleaned.",
            "before_image": (io.BytesIO(png), "before.png"),
            "after_image": (io.BytesIO(png), "after.png"),
        },
        content_type="multipart/form-data",
    )
    assert evidence.status_code == 201, evidence.get_json()
    evidence_id = evidence.get_json()["data"]["id"]

    completed = client.post(
        f"/api/v1/worker/assignments/{assignment_id}/complete",
        headers=worker_headers,
    )
    assert completed.status_code == 200, completed.get_json()

    detail = client.get(
        f"/api/v1/admin/collections/{request_id}",
        headers=admin_headers,
    ).get_json()["data"]
    assert detail["stored_status"] == "Completed"
    assert detail["evidence"][0]["id"] == evidence_id
    assert detail["evidence"][0]["collected_quantity"] == 23.5

    with operations_app.app_context():
        task = db.session.get(CollectionTask, request_id)
        assignment = db.session.get(Assignment, assignment_id)
        report = db.session.get(WasteReport, report_id)
        persisted_vehicle = db.session.get(Vehicle, vehicle["id"])
        assert task.status == "Completed"
        assert assignment.assignment_status == "Completed"
        assert report.status == "Resolved"
        assert persisted_vehicle.status == "Available"


def test_worker_authorization_and_active_resource_conflict(client, operations_app):
    admin_headers = headers(operations_app, operations_app.operation_user_ids["admin"])
    worker = create_worker(client, admin_headers, "conflict-worker@example.test")
    vehicle = create_vehicle(client, admin_headers, "MH01-OPS-02")
    report_one = create_approved_report(operations_app)
    report_two = create_approved_report(operations_app)
    resident_headers = headers(operations_app, operations_app.operation_user_ids["resident"])

    assert client.get("/api/v1/worker/assignments", headers=resident_headers).status_code == 403
    collection_ids = []
    for report_id in (report_one, report_two):
        response = client.post(
            "/api/v1/admin/collections",
            headers=admin_headers,
            json={"report_id": report_id},
        )
        assert response.status_code == 201
        collection_ids.append(response.get_json()["data"]["id"])

    first = client.post(
        f"/api/v1/admin/collections/{collection_ids[0]}/assign",
        headers=admin_headers,
        json={"worker_id": worker["id"], "vehicle_id": vehicle["id"]},
    )
    assert first.status_code == 201
    conflict = client.post(
        f"/api/v1/admin/collections/{collection_ids[1]}/assign",
        headers=admin_headers,
        json={"worker_id": worker["id"], "vehicle_id": vehicle["id"]},
    )
    assert conflict.status_code == 409


def test_existing_worker_without_profile_is_provisioned_without_new_user(client, operations_app):
    admin_headers = headers(operations_app, operations_app.operation_user_ids["admin"])
    with operations_app.app_context():
        existing_worker = User(
            full_name="Legacy Worker",
            email="legacy-worker@example.test",
            role="worker",
        )
        existing_worker.set_password(TEST_PASSWORD)
        db.session.add(existing_worker)
        db.session.commit()
        user_id = existing_worker.id

    assert user_id in {
        user["id"] for user in WorkerService.list_unprofiled_workers()
    }
    unprofiled_response = client.get(
        "/api/v1/admin/workers/unprofiled",
        headers=admin_headers,
    )
    assert unprofiled_response.status_code == 200, unprofiled_response.get_json()
    assert any(
        user["id"] == user_id
        for user in unprofiled_response.get_json()["data"]
    ), unprofiled_response.get_json()
    created = client.post(
        f"/api/v1/admin/workers/{user_id}/profile",
        headers=admin_headers,
        json={"department": "Legacy team"},
    )
    assert created.status_code == 201, created.get_json()
    assert created.get_json()["data"]["user"]["id"] == user_id
    assert client.post(
        f"/api/v1/admin/workers/{user_id}/profile",
        headers=admin_headers,
        json={},
    ).status_code == 409
