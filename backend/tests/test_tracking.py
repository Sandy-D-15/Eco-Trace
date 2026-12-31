import pytest
from flask_jwt_extended import create_access_token

from app import create_app
from app.extensions import db, socketio
from app.models.location_history import LocationHistory
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.worker_profile import WorkerProfile
from app.services.worker_service import WorkerService
from test_credentials import TEST_PASSWORD
from testing_config import TestConfig


@pytest.fixture
def tracking_app(tmp_path):
    app = create_app(TestConfig)
    app.config.update(
        TESTING=True,
        UPLOAD_FOLDER=str(tmp_path),
    )
    with app.app_context():
        db.create_all()

        admin = User(full_name="Fleet Admin", email="fleet-admin@example.test", role="admin")
        admin.set_password(TEST_PASSWORD)

        resident = User(full_name="Resident User", email="resident@example.test", role="resident")
        resident.set_password(TEST_PASSWORD)

        db.session.add_all([admin, resident])
        db.session.commit()

        # Create worker using WorkerService
        worker_res, worker_data, _ = WorkerService.create_worker({
            "full_name": "Fleet Driver",
            "email": "driver@example.test",
            "password": TEST_PASSWORD,
            "department": "Logistics",
        })
        assert worker_res, worker_data

        worker_user = User.query.filter_by(email="driver@example.test").first()
        worker_profile = WorkerProfile.query.filter_by(user_id=worker_user.id).first()

        # Create vehicle assigned to this worker
        vehicle = Vehicle(
            registration_number="MH-02-TRK-777",
            vehicle_type="Truck",
            capacity_kg=2500,
            status="Available",
            assigned_worker_id=worker_user.id,
        )
        db.session.add(vehicle)
        db.session.commit()

        app.test_ids = {
            "admin_id": admin.id,
            "resident_id": resident.id,
            "worker_user_id": worker_user.id,
            "worker_profile_id": worker_profile.id,
            "vehicle_id": vehicle.id,
        }

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(tracking_app):
    return tracking_app.test_client()


def get_headers(app, user_id):
    with app.app_context():
        token = create_access_token(identity=str(user_id))
    return {"Authorization": f"Bearer {token}"}


def test_worker_location_update_valid(tracking_app, client):
    """Verifies that an authenticated worker can send valid GPS coordinates."""
    worker_headers = get_headers(tracking_app, tracking_app.test_ids["worker_user_id"])

    response = client.post(
        "/api/v1/worker/location/update",
        headers=worker_headers,
        json={
            "latitude": 19.0760,
            "longitude": 72.8777,
            "accuracy": 5.2,
            "speed": 24.5,
            "heading": 180.0,
            "vehicle_id": tracking_app.test_ids["vehicle_id"],
        },
    )

    assert response.status_code == 200, response.get_json()
    data = response.get_json()["data"]
    assert data["latitude"] == 19.0760
    assert data["longitude"] == 72.8777
    assert data["speed"] == 24.5
    assert data["vehicle_registration"] == "MH-02-TRK-777"

    # Verify database state
    with tracking_app.app_context():
        veh = db.session.get(Vehicle, tracking_app.test_ids["vehicle_id"])
        assert veh.current_latitude == 19.0760
        assert veh.current_longitude == 72.8777
        assert veh.status == "On Duty"

        history = LocationHistory.query.filter_by(
            worker_id=tracking_app.test_ids["worker_profile_id"]
        ).all()
        assert len(history) >= 1
        assert history[-1].latitude == 19.0760
        assert history[-1].speed == 24.5


def test_worker_location_update_invalid_coordinates(tracking_app, client):
    """Rejects latitude or longitude outside valid geographic ranges."""
    worker_headers = get_headers(tracking_app, tracking_app.test_ids["worker_user_id"])

    # Latitude > 90
    resp_lat = client.post(
        "/api/v1/worker/location/update",
        headers=worker_headers,
        json={"latitude": 95.0, "longitude": 72.8777},
    )
    assert resp_lat.status_code == 400
    assert "latitude must be between" in resp_lat.get_json()["message"]

    # Longitude < -180
    resp_lon = client.post(
        "/api/v1/worker/location/update",
        headers=worker_headers,
        json={"latitude": 19.0760, "longitude": -195.0},
    )
    assert resp_lon.status_code == 400
    assert "longitude must be between" in resp_lon.get_json()["message"]


def test_worker_location_update_missing_or_non_numeric(tracking_app, client):
    """Rejects missing coordinates or invalid datatypes."""
    worker_headers = get_headers(tracking_app, tracking_app.test_ids["worker_user_id"])

    resp_missing = client.post(
        "/api/v1/worker/location/update",
        headers=worker_headers,
        json={"speed": 10.0},
    )
    assert resp_missing.status_code == 400

    resp_text = client.post(
        "/api/v1/worker/location/update",
        headers=worker_headers,
        json={"latitude": "abc", "longitude": "xyz"},
    )
    assert resp_text.status_code == 400


def test_worker_location_unauthenticated(client):
    """Rejects location update when missing JWT authorization."""
    response = client.post(
        "/api/v1/worker/location/update",
        json={"latitude": 19.0760, "longitude": 72.8777},
    )
    assert response.status_code == 401


def test_worker_location_forbidden_for_resident_and_admin(tracking_app, client):
    """Ensures residents and admins cannot post to worker location endpoint."""
    resident_headers = get_headers(tracking_app, tracking_app.test_ids["resident_id"])
    resp_res = client.post(
        "/api/v1/worker/location/update",
        headers=resident_headers,
        json={"latitude": 19.0760, "longitude": 72.8777},
    )
    assert resp_res.status_code == 403

    admin_headers = get_headers(tracking_app, tracking_app.test_ids["admin_id"])
    resp_admin = client.post(
        "/api/v1/worker/location/update",
        headers=admin_headers,
        json={"latitude": 19.0760, "longitude": 72.8777},
    )
    assert resp_admin.status_code == 403


def test_worker_location_invalid_assignment(tracking_app, client):
    """Rejects location update when assignment ID does not exist or belong to worker."""
    worker_headers = get_headers(tracking_app, tracking_app.test_ids["worker_user_id"])

    response = client.post(
        "/api/v1/worker/location/update",
        headers=worker_headers,
        json={
            "latitude": 19.0760,
            "longitude": 72.8777,
            "assignment_id": 99999,
        },
    )
    assert response.status_code == 404
    assert "assignment was not found" in response.get_json()["message"]


def test_admin_fleet_live_and_history_endpoints(tracking_app, client):
    """Verifies administrator fleet tracking query and historical trail endpoints."""
    admin_headers = get_headers(tracking_app, tracking_app.test_ids["admin_id"])
    worker_headers = get_headers(tracking_app, tracking_app.test_ids["worker_user_id"])

    # Worker sends two location updates
    client.post(
        "/api/v1/worker/location/update",
        headers=worker_headers,
        json={
            "latitude": 19.0760,
            "longitude": 72.8777,
            "speed": 15.0,
            "vehicle_id": tracking_app.test_ids["vehicle_id"],
        },
    )

    # 1. Test live fleet snapshot
    resp_live = client.get("/api/v1/admin/fleet/live", headers=admin_headers)
    assert resp_live.status_code == 200
    fleet = resp_live.get_json()["data"]
    assert len(fleet) >= 1

    tracked = next((v for v in fleet if v["id"] == tracking_app.test_ids["vehicle_id"]), None)
    assert tracked is not None
    assert tracked["current_latitude"] == 19.0760
    assert tracked["registration_number"] == "MH-02-TRK-777"

    # 2. Test history trail
    resp_hist = client.get(
        f"/api/v1/admin/fleet/history?vehicle_id={tracking_app.test_ids['vehicle_id']}",
        headers=admin_headers,
    )
    assert resp_hist.status_code == 200
    history = resp_hist.get_json()["data"]
    assert len(history) >= 1
    assert history[0]["latitude"] == 19.0760


def test_socketio_authentication_and_event_broadcast(tracking_app, client):
    """Verifies that an admin socket joins 'admin_fleet' and receives broadcast updates."""
    with tracking_app.app_context():
        admin_token = create_access_token(identity=str(tracking_app.test_ids["admin_id"]))

    socket_client = socketio.test_client(tracking_app)
    assert socket_client.is_connected()

    # Authenticate as admin
    socket_client.emit("authenticate", {"token": admin_token})
    received = socket_client.get_received()
    auth_ack = next((r for r in received if r["name"] == "authenticated"), None)
    assert auth_ack is not None
    assert auth_ack["args"][0]["role"] == "admin"
    assert auth_ack["args"][0]["room"] == "admin_fleet"

    # Trigger worker location update via REST API
    worker_headers = get_headers(tracking_app, tracking_app.test_ids["worker_user_id"])
    client.post(
        "/api/v1/worker/location/update",
        headers=worker_headers,
        json={
            "latitude": 19.0850,
            "longitude": 72.8900,
            "speed": 32.0,
            "vehicle_id": tracking_app.test_ids["vehicle_id"],
        },
    )

    # Check that socket client received the broadcast event
    live_events = socket_client.get_received()
    update_event = next((e for e in live_events if e["name"] == "vehicle_location_update"), None)
    assert update_event is not None
    assert update_event["args"][0]["latitude"] == 19.0850
    assert update_event["args"][0]["speed"] == 32.0

    socket_client.disconnect()

