import json
import pytest
import requests
from flask_jwt_extended import create_access_token

from app import create_app
from app.extensions import db
from app.models.collection_task import CollectionTask
from app.models.optimized_route import OptimizedRoute, OptimizedRouteStop
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.waste_report import WasteReport
from app.models.worker_profile import WorkerProfile
from app.services.route_engine import RouteEngine
from app.services.route_optimizer import RouteOptimizer
from app.services.route_service import RouteService
from app.services.worker_service import WorkerService
from test_credentials import TEST_PASSWORD
from testing_config import TestConfig


@pytest.fixture
def route_app(tmp_path):
    app = create_app(TestConfig)
    app.config.update(
        TESTING=True,
        UPLOAD_FOLDER=str(tmp_path),
        OSRM_BASE_URL="http://127.0.0.1:9999",  # Force fallback in test environment
    )

    with app.app_context():
        db.create_all()

        # 1. Admin user
        admin = User(full_name="Route Admin", email="admin.route@example.test", role="admin")
        admin.set_password(TEST_PASSWORD)

        # 2. Resident user
        resident = User(full_name="Resident Jane", email="resident.route@example.test", role="resident")
        resident.set_password(TEST_PASSWORD)

        db.session.add_all([admin, resident])
        db.session.commit()

        # 3. Worker user & profile
        worker_res, worker_data, _ = WorkerService.create_worker({
            "full_name": "Driver Mahesh",
            "email": "driver.mahesh@example.test",
            "password": TEST_PASSWORD,
            "department": "Waste Logistics",
        })
        assert worker_res, worker_data

        worker_user = User.query.filter_by(email="driver.mahesh@example.test").first()
        worker_profile = WorkerProfile.query.filter_by(user_id=worker_user.id).first()

        # 4. Vehicle
        vehicle = Vehicle(
            registration_number="MH-03-EC-5555",
            vehicle_type="Electric Van",
            capacity_kg=250.0,
            status="Available",
            current_latitude=19.0760,
            current_longitude=72.8777,
            assigned_worker_id=worker_user.id,
        )
        db.session.add(vehicle)
        db.session.commit()

        # 5. Waste reports & collection tasks across Mumbai
        reports_data = [
            {"title": "Dadar Market Plastic Heap", "lat": 19.0178, "lon": 72.8478, "prio": "Critical", "qty": 45.0},
            {"title": "Bandra Kurla Commercial Waste", "lat": 19.0657, "lon": 72.8687, "prio": "High", "qty": 60.0},
            {"title": "Kurla West Scrap Pile", "lat": 19.0726, "lon": 72.8845, "prio": "Medium", "qty": 30.0},
            {"title": "Sion Circle Overflow", "lat": 19.0434, "lon": 72.8634, "prio": "Normal", "qty": 40.0},
        ]

        task_ids = []
        for i, rdata in enumerate(reports_data, start=1):
            rep = WasteReport(
                resident_id=resident.id,
                report_code=f"REP-20261109-00{i}",
                title=rdata["title"],
                waste_category="Plastic",
                latitude=rdata["lat"],
                longitude=rdata["lon"],
                address=f"Mumbai Landmark {i}",
                priority=rdata["prio"],
                status="Assigned",
            )
            db.session.add(rep)
            db.session.flush()

            task = CollectionTask(
                report_id=rep.id,
                task_code=f"TSK-20261109-00{i}",
                status="Queued",
                priority=rdata["prio"],
                estimated_waste_quantity=rdata["qty"],
            )
            db.session.add(task)
            db.session.flush()
            task_ids.append(task.id)

        db.session.commit()

        app.test_ids = {
            "admin_id": admin.id,
            "resident_id": resident.id,
            "worker_user_id": worker_user.id,
            "worker_profile_id": worker_profile.id,
            "vehicle_id": vehicle.id,
            "task_ids": task_ids,
        }

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(route_app):
    return route_app.test_client()


def get_auth_header(app, user_id):
    with app.app_context():
        token = create_access_token(identity=str(user_id))
    return {"Authorization": f"Bearer {token}"}


# =========================================================================
# 1. RouteEngine Unit Tests
# =========================================================================

def test_haversine_identical_points():
    dist = RouteEngine.haversine_distance_meters(19.0760, 72.8777, 19.0760, 72.8777)
    assert dist == 0.0


def test_haversine_known_mumbai_distance():
    # CST to Dadar is ~8.5-9.5 km straight line
    cst = (18.9400, 72.8353)
    dadar = (19.0178, 72.8478)
    dist_m = RouteEngine.haversine_distance_meters(cst[0], cst[1], dadar[0], dadar[1])
    assert 8000 < dist_m < 10000


def test_distance_matrix_fallback(monkeypatch):
    # With unreachable OSRM base URL, fallback activates cleanly
    def unavailable_osrm(*args, **kwargs):
        raise requests.ConnectionError("OSRM unavailable")

    monkeypatch.setattr("app.services.route_engine.requests.get", unavailable_osrm)
    coords = [(19.0760, 72.8777), (19.0178, 72.8478), (19.0657, 72.8687)]
    distances, durations, is_fallback, engine = RouteEngine.calculate_distance_matrix(coords)

    assert len(distances) == 3
    assert len(durations) == 3
    assert is_fallback is True
    assert "Haversine" in engine
    assert distances[0][0] == 0.0
    assert distances[0][1] > 0.0
    assert durations[0][1] > 0.0


def test_route_geometry_fallback(monkeypatch):
    def unavailable_osrm(*args, **kwargs):
        raise requests.ConnectionError("OSRM unavailable")

    monkeypatch.setattr("app.services.route_engine.requests.get", unavailable_osrm)
    coords = [(19.0760, 72.8777), (19.0178, 72.8478)]
    geom, dist_m, dur_s, is_fallback = RouteEngine.get_route_geometry(coords)

    assert dist_m > 0.0
    assert dur_s > 0.0
    assert geom["type"] == "LineString"
    assert len(geom["coordinates"]) == 2
    assert is_fallback is True


# =========================================================================
# 2. RouteOptimizer Unit Tests
# =========================================================================

def test_optimizer_empty_tasks(route_app):
    with route_app.app_context():
        veh = db.session.get(Vehicle, route_app.test_ids["vehicle_id"])
        res = RouteOptimizer.optimize(
            start_location=(19.0760, 72.8777),
            tasks=[],
            vehicle=veh,
        )
        assert res["ordered_stops"] == []
        assert res["total_distance_km"] == 0.0
        assert res["total_waste_kg"] == 0.0


def test_optimizer_single_task(route_app):
    with route_app.app_context():
        veh = db.session.get(Vehicle, route_app.test_ids["vehicle_id"])
        task = db.session.get(CollectionTask, route_app.test_ids["task_ids"][0])
        res = RouteOptimizer.optimize(
            start_location=(19.0760, 72.8777),
            tasks=[task],
            vehicle=veh,
        )
        assert len(res["ordered_stops"]) == 1
        assert res["ordered_stops"][0]["stop_order"] == 1
        assert res["ordered_stops"][0]["collection_task_id"] == task.id
        assert res["total_distance_km"] > 0.0


def test_optimizer_invalid_coordinate_filtering(route_app):
    with route_app.app_context():
        resident_id = route_app.test_ids["resident_id"]
        # Create a report with out-of-range latitude (> 90)
        rep = WasteReport(
            resident_id=resident_id,
            report_code="REP-INVALID-COORD",
            title="Broken GPS",
            waste_category="Plastic",
            latitude=999.0,
            longitude=72.8,
            priority="Normal",
        )
        db.session.add(rep)
        db.session.flush()

        broken_task = CollectionTask(
            report_id=rep.id,
            task_code="TSK-INVALID-COORD",
            status="Queued",
        )
        db.session.add(broken_task)
        db.session.flush()

        veh = db.session.get(Vehicle, route_app.test_ids["vehicle_id"])
        res = RouteOptimizer.optimize(
            start_location=(19.0760, 72.8777),
            tasks=[broken_task],
            vehicle=veh,
        )
        assert len(res["ordered_stops"]) == 0
        assert len(res["excluded_stops"]) == 1
        assert "Invalid coordinates" in res["excluded_stops"][0]["reason"]


def test_optimizer_capacity_constraint(route_app):
    with route_app.app_context():
        # Vehicle capacity = 80 kg; tasks are 45, 60, 30, 40 kg (total = 175 kg)
        # Highest priority (Critical 45kg) is kept, then next (High 60kg) exceeds 80kg, etc.
        veh = db.session.get(Vehicle, route_app.test_ids["vehicle_id"])
        veh.capacity_kg = 80.0
        db.session.commit()

        tasks = [db.session.get(CollectionTask, tid) for tid in route_app.test_ids["task_ids"]]
        res = RouteOptimizer.optimize(
            start_location=(19.0760, 72.8777),
            tasks=tasks,
            vehicle=veh,
            apply_capacity_constraint=True,
        )

        assert len(res["ordered_stops"]) < len(tasks)
        assert res["total_waste_kg"] <= 80.0
        assert len(res["excluded_stops"]) > 0


# =========================================================================
# 3. RouteService Integration Tests
# =========================================================================

def test_service_calculate_and_create_route(route_app):
    with route_app.app_context():
        vehicle_id = route_app.test_ids["vehicle_id"]
        task_ids = route_app.test_ids["task_ids"]
        admin_id = route_app.test_ids["admin_id"]

        # 1. Preview calculation
        success, calc_data, code = RouteService.calculate_optimal_route(
            vehicle_id=vehicle_id,
            task_ids=task_ids,
            start_lat=19.0760,
            start_lon=72.8777,
        )
        assert success is True
        assert code == 200
        assert len(calc_data["ordered_stops"]) == 4
        assert calc_data["total_distance_km"] > 0.0

        # 2. Persist route
        payload = {
            "vehicle_id": vehicle_id,
            "task_ids": task_ids,
            "start_latitude": 19.0760,
            "start_longitude": 72.8777,
            "start_location_name": "Municipal Central Depot",
        }
        create_success, route_data, create_code = RouteService.create_route(
            admin_id=admin_id,
            payload=payload,
        )
        assert create_success is True
        assert create_code == 201
        assert route_data["status"] == "Planned"
        assert len(route_data["stops"]) == 4

        # 3. Verify in database
        saved_route = db.session.get(OptimizedRoute, route_data["id"])
        assert saved_route is not None
        assert saved_route.vehicle_id == vehicle_id
        assert len(saved_route.stops) == 4
        assert saved_route.stops[0].stop_order == 1


def test_service_assign_route(route_app):
    with route_app.app_context():
        vehicle_id = route_app.test_ids["vehicle_id"]
        task_ids = route_app.test_ids["task_ids"]
        admin_id = route_app.test_ids["admin_id"]
        worker_profile_id = route_app.test_ids["worker_profile_id"]

        # Calculate and save route
        _, calc_data, _ = RouteService.calculate_optimal_route(
            vehicle_id=vehicle_id,
            task_ids=task_ids,
            start_lat=19.0760,
            start_lon=72.8777,
        )
        _, route_data, _ = RouteService.create_route(
            admin_id=admin_id,
            payload={
                "vehicle_id": vehicle_id,
                "task_ids": task_ids,
                "start_latitude": 19.0760,
                "start_longitude": 72.8777,
            },
        )
        route_id = route_data["id"]

        # Assign route to worker
        assign_success, assign_data, assign_code = RouteService.assign_route(
            route_id=route_id,
            admin_id=admin_id,
            payload={
                "worker_id": worker_profile_id,
                "vehicle_id": vehicle_id,
                "notes": "Urgent collection run for zone A",
            },
        )
        assert assign_success is True
        assert assign_code == 200
        assert assign_data["status"] == "Assigned"
        assert assign_data["worker_id"] == worker_profile_id

        # Verify linked collection tasks were marked Scheduled
        for tid in task_ids:
            ct = db.session.get(CollectionTask, tid)
            assert ct.status == "Scheduled"

        # Verify worker current route retrieval
        worker_route = RouteService.get_worker_current_route(worker_profile_id)
        assert worker_route is not None
        assert worker_route["id"] == route_id
        assert len(worker_route["stops"]) == 4


# =========================================================================
# 4. REST API Endpoint Tests
# =========================================================================

def test_api_admin_optimize_preview(route_app, client):
    admin_hdr = get_auth_header(route_app, route_app.test_ids["admin_id"])
    res = client.post(
        "/api/v1/admin/routes/optimize",
        headers=admin_hdr,
        json={
            "vehicle_id": route_app.test_ids["vehicle_id"],
            "task_ids": route_app.test_ids["task_ids"],
            "start_latitude": 19.0760,
            "start_longitude": 72.8777,
        },
    )
    assert res.status_code == 200, res.get_json()
    data = res.get_json()["data"]
    assert "ordered_stops" in data
    assert "total_distance_km" in data
    assert len(data["ordered_stops"]) == 4


def test_api_admin_create_and_list_routes(route_app, client):
    admin_hdr = get_auth_header(route_app, route_app.test_ids["admin_id"])

    # 1. Preview
    prev_res = client.post(
        "/api/v1/admin/routes/optimize",
        headers=admin_hdr,
        json={
            "vehicle_id": route_app.test_ids["vehicle_id"],
            "task_ids": route_app.test_ids["task_ids"],
            "start_latitude": 19.0760,
            "start_longitude": 72.8777,
        },
    )
    calc = prev_res.get_json()["data"]

    # 2. Save
    create_res = client.post(
        "/api/v1/admin/routes",
        headers=admin_hdr,
        json={
            "vehicle_id": route_app.test_ids["vehicle_id"],
            "task_ids": route_app.test_ids["task_ids"],
            "start_latitude": 19.0760,
            "start_longitude": 72.8777,
            "start_location_name": "Municipal Central Hub",
        },
    )
    assert create_res.status_code == 201, create_res.get_json()
    saved = create_res.get_json()["data"]
    route_id = saved["id"]

    # 3. List
    list_res = client.get("/api/v1/admin/routes", headers=admin_hdr)
    assert list_res.status_code == 200
    routes = list_res.get_json()["data"]
    assert any(r["id"] == route_id for r in routes)

    # 4. Get by ID
    get_res = client.get(f"/api/v1/admin/routes/{route_id}", headers=admin_hdr)
    assert get_res.status_code == 200
    assert get_res.get_json()["data"]["id"] == route_id


def test_api_worker_current_route(route_app, client):
    admin_hdr = get_auth_header(route_app, route_app.test_ids["admin_id"])
    worker_hdr = get_auth_header(route_app, route_app.test_ids["worker_user_id"])

    create_res = client.post(
        "/api/v1/admin/routes",
        headers=admin_hdr,
        json={
            "vehicle_id": route_app.test_ids["vehicle_id"],
            "task_ids": route_app.test_ids["task_ids"],
            "start_latitude": 19.0760,
            "start_longitude": 72.8777,
        },
    )
    assert create_res.status_code == 201, create_res.get_json()
    route_id = create_res.get_json()["data"]["id"]

    # Assign to worker
    assign_res = client.post(
        f"/api/v1/admin/routes/{route_id}/assign",
        headers=admin_hdr,
        json={
            "worker_id": route_app.test_ids["worker_profile_id"],
            "vehicle_id": route_app.test_ids["vehicle_id"],
        },
    )
    assert assign_res.status_code == 200

    # Worker retrieves current route
    cur_res = client.get("/api/v1/worker/routes/current", headers=worker_hdr)
    assert cur_res.status_code == 200, cur_res.get_json()
    cur_data = cur_res.get_json()["data"]
    assert cur_data is not None
    assert cur_data["id"] == route_id
    assert len(cur_data["stops"]) == 4


def test_api_role_security(route_app, client):
    resident_hdr = get_auth_header(route_app, route_app.test_ids["resident_id"])

    # Resident cannot optimize or view admin routes
    res_opt = client.post(
        "/api/v1/admin/routes/optimize",
        headers=resident_hdr,
        json={},
    )
    assert res_opt.status_code == 403

    res_list = client.get("/api/v1/admin/routes", headers=resident_hdr)
    assert res_list.status_code == 403

    # Unauthenticated returns 401
    res_unauth = client.get("/api/v1/admin/routes")
    assert res_unauth.status_code == 401
