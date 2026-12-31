import io
import pytest
from PIL import Image
from flask_jwt_extended import create_access_token
from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.waste_report import WasteReport
from test_credentials import TEST_PASSWORD
from testing_config import TestConfig

@pytest.fixture
def app():
    app = create_app(TestConfig)
    app.config["TESTING"] = True
    with app.app_context():
        db.create_all()
        # Seed test users
        resident1 = User(full_name="Citizen One", email="citizen1@example.com", role="resident")
        resident1.set_password(TEST_PASSWORD)
        resident2 = User(full_name="Citizen Two", email="citizen2@example.com", role="resident")
        resident2.set_password(TEST_PASSWORD)
        worker = User(full_name="Worker Joe", email="worker@example.com", role="worker")
        worker.set_password(TEST_PASSWORD)
        db.session.add_all([resident1, resident2, worker])
        db.session.commit()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def get_token(app, user_id, role):
    with app.app_context():
        return create_access_token(identity=str(user_id), additional_claims={"role": role})

def create_test_image(format="PNG", size=(100, 100), color="green"):
    """Helper to create dummy in-memory image bytes."""
    file_bytes = io.BytesIO()
    img = Image.new("RGB", size, color=color)
    img.save(file_bytes, format=format)
    file_bytes.seek(0)
    return file_bytes

# Test 1 & 9 & 10: Resident can submit a valid report with photo, metadata saved, AI fallback
def test_submit_valid_report(app, client):
    token = get_token(app, user_id=1, role="resident")
    img_data = create_test_image(format="JPEG")

    res = client.post("/api/v1/reports", data={
        "title": "Overflowing Plastic Waste",
        "description": "Garbage bins near bus stop are overflowing with plastic bottles",
        "waste_category": "Plastic",
        "latitude": 19.1136,
        "longitude": 72.8697,
        "address": "Andheri West, SV Road",
        "priority": "high",
        "image": (img_data, "bins.jpg")
    }, headers={"Authorization": f"Bearer {token}"}, content_type="multipart/form-data")

    assert res.status_code == 201
    data = res.get_json()
    assert data["status"] == "success"
    report = data["data"]
    assert report["title"] == "Overflowing Plastic Waste"
    assert report["waste_category"] == "Plastic"
    assert report["status"] == "Pending"
    assert report["report_code"].startswith("RPT-")
    assert len(report["media"]) == 1
    assert report["media"][0]["file_name"] == "bins.jpg"
    assert "reports/" in report["media"][0]["file_path"]
    # AI prediction record is present with transparent status
    assert report["ai_prediction"] is not None
    assert report["ai_prediction"]["prediction_status"] in ["model_unavailable", "completed", "low_confidence"]


def test_low_confidence_ai_result_keeps_manual_category(app, client, monkeypatch):
    from app.services.report_service import waste_classifier

    monkeypatch.setattr(
        waste_classifier,
        "classify_image",
        lambda _path: {
            "prediction_status": "low_confidence",
            "predicted_category": None,
            "candidate_category": "Plastic",
            "confidence": 0.42,
            "manual_category_required": True,
            "supported_categories": ["Paper", "Glass", "Metal", "Plastic", "Other"],
            "unsupported_categories": ["Organic", "E-Waste", "Construction Waste", "Mixed Waste"],
            "available_categories": [
                "Plastic", "Paper", "Glass", "Metal", "Organic",
                "E-Waste", "Construction Waste", "Mixed Waste", "Other",
            ],
            "model_name": "MobileNetV2-TrashNet",
            "model_version": "v1.0",
        },
    )
    token = get_token(app, user_id=1, role="resident")

    response = client.post(
        "/api/v1/reports",
        data={
            "title": "Mixed waste pile",
            "waste_category": "Mixed Waste",
            "latitude": 19.1136,
            "longitude": 72.8697,
            "image": (create_test_image(format="JPEG"), "mixed.jpg"),
        },
        headers={"Authorization": f"Bearer {token}"},
        content_type="multipart/form-data",
    )

    assert response.status_code == 201
    result = response.get_json()["data"]
    assert result["waste_category"] == "Mixed Waste"
    assert result["ai_prediction"]["prediction_status"] == "low_confidence"
    assert result["ai_prediction"]["manual_category_required"] is True
    assert "Mixed Waste" in result["ai_prediction"]["available_categories"]

# Test 2: Missing required fields are rejected
def test_missing_required_fields(app, client):
    token = get_token(app, user_id=1, role="resident")

    # Missing title
    res = client.post("/api/v1/reports", data={
        "waste_category": "Plastic",
        "latitude": 19.1136,
        "longitude": 72.8697
    }, headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 400
    assert "title is required" in res.get_json()["message"]

    # Missing coordinates
    res2 = client.post("/api/v1/reports", data={
        "title": "Roadside trash",
        "waste_category": "Plastic"
    }, headers={"Authorization": f"Bearer {token}"})
    assert res2.status_code == 400
    assert "coordinates are required" in res2.get_json()["message"]

# Test 3: Invalid image format rejected
def test_invalid_image_format(app, client):
    token = get_token(app, user_id=1, role="resident")
    fake_txt = io.BytesIO(b"This is not an image file")

    res = client.post("/api/v1/reports", data={
        "title": "Trash pile",
        "waste_category": "Organic",
        "latitude": 19.1136,
        "longitude": 72.8697,
        "image": (fake_txt, "malicious.exe")
    }, headers={"Authorization": f"Bearer {token}"}, content_type="multipart/form-data")
    assert res.status_code == 400
    assert "Invalid file extension" in res.get_json()["message"]

# Test 4: Oversized image rejected (greater than 5MB)
def test_oversized_image_rejected(app, client):
    token = get_token(app, user_id=1, role="resident")
    large_bytes = io.BytesIO(b"0" * (6 * 1024 * 1024))  # 6 MB

    res = client.post("/api/v1/reports", data={
        "title": "Trash pile",
        "waste_category": "Organic",
        "latitude": 19.1136,
        "longitude": 72.8697,
        "image": (large_bytes, "huge.jpg")
    }, headers={"Authorization": f"Bearer {token}"}, content_type="multipart/form-data")
    assert res.status_code == 400
    assert "exceeds maximum allowed limit" in res.get_json()["message"]

# Test 5: Unauthenticated users cannot submit reports
def test_unauthenticated_cannot_submit(client):
    res = client.post("/api/v1/reports", data={
        "title": "Trash pile",
        "waste_category": "Plastic",
        "latitude": 19.1136,
        "longitude": 72.8697
    })
    assert res.status_code == 401

# Test 6: Workers cannot submit resident reports
def test_worker_cannot_submit_resident_report(app, client):
    token = get_token(app, user_id=3, role="worker")
    res = client.post("/api/v1/reports", data={
        "title": "Worker reporting",
        "waste_category": "Plastic",
        "latitude": 19.1136,
        "longitude": 72.8697
    }, headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 403
    assert "Only registered residents" in res.get_json()["message"]

# Test 7 & 8: Resident can only view their own reports; other residents cannot view it
def test_resident_isolation_and_details(app, client):
    token1 = get_token(app, user_id=1, role="resident")
    token2 = get_token(app, user_id=2, role="resident")

    # Resident 1 submits report
    res = client.post("/api/v1/reports", data={
        "title": "Citizen 1 Report",
        "waste_category": "Glass",
        "latitude": 19.1136,
        "longitude": 72.8697
    }, headers={"Authorization": f"Bearer {token1}"})
    assert res.status_code == 201
    report_id = res.get_json()["data"]["id"]

    # Resident 1 can view it
    res_details = client.get(f"/api/v1/reports/{report_id}", headers={"Authorization": f"Bearer {token1}"})
    assert res_details.status_code == 200
    assert res_details.get_json()["data"]["title"] == "Citizen 1 Report"

    # Resident 2 is forbidden
    res_forbidden = client.get(f"/api/v1/reports/{report_id}", headers={"Authorization": f"Bearer {token2}"})
    assert res_forbidden.status_code == 403

# Test: Resident can update and delete their own Pending report
def test_update_and_delete_report(app, client):
    token = get_token(app, user_id=1, role="resident")

    # Submit
    res = client.post("/api/v1/reports", data={
        "title": "Before Update",
        "waste_category": "Paper",
        "latitude": 19.1136,
        "longitude": 72.8697
    }, headers={"Authorization": f"Bearer {token}"})
    report_id = res.get_json()["data"]["id"]

    # Update
    res_up = client.put(f"/api/v1/reports/{report_id}", json={
        "title": "After Update",
        "priority": "urgent"
    }, headers={"Authorization": f"Bearer {token}"})
    assert res_up.status_code == 200
    assert res_up.get_json()["data"]["title"] == "After Update"
    assert res_up.get_json()["data"]["priority"] == "urgent"

    # Delete
    res_del = client.delete(f"/api/v1/reports/{report_id}", headers={"Authorization": f"Bearer {token}"})
    assert res_del.status_code == 200

    # Ensure deleted
    res_check = client.get(f"/api/v1/reports/{report_id}", headers={"Authorization": f"Bearer {token}"})
    assert res_check.status_code == 404

# Test: Categories endpoint is available
def test_get_categories(client):
    res = client.get("/api/v1/reports/categories")
    assert res.status_code == 200
    data = res.get_json()
    assert "Plastic" in data["data"]
    assert "Organic" in data["data"]
