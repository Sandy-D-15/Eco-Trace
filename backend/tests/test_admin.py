from datetime import datetime, timedelta, timezone

import pytest
from flask_jwt_extended import create_access_token

from app import create_app
from app.extensions import db
from app.models.collection_task import CollectionTask
from app.models.duplicate_report_match import DuplicateReportMatch
from app.models.report_activity import ReportActivity
from app.models.user import User
from app.models.waste_report import WasteReport
from test_credentials import TEST_PASSWORD
from testing_config import TestConfig


@pytest.fixture
def admin_app():
    app = create_app(TestConfig)
    app.config["TESTING"] = True
    with app.app_context():
        db.create_all()
        admin = User(full_name="Admin", email="phase5-admin@example.test", role="admin")
        resident = User(full_name="Resident", email="phase5-resident@example.test", role="resident")
        worker = User(full_name="Worker", email="phase5-worker@example.test", role="worker")
        for user in (admin, resident, worker):
            user.set_password(TEST_PASSWORD)
        db.session.add_all([admin, resident, worker])
        db.session.commit()
        app.test_user_ids = {
            "admin": admin.id,
            "resident": resident.id,
            "worker": worker.id,
        }
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(admin_app):
    return admin_app.test_client()


def auth_headers(app, user_id, role):
    with app.app_context():
        token = create_access_token(
            identity=str(user_id),
            additional_claims={"role": role},
        )
    return {"Authorization": f"Bearer {token}"}


def add_report(app, **overrides):
    with app.app_context():
        values = {
            "resident_id": app.test_user_ids["resident"],
            "title": "Phase 5 roadside waste",
            "description": "Plastic bottles beside the municipal bin",
            "waste_category": "Plastic",
            "latitude": 19.1136,
            "longitude": 72.8697,
            "status": "Pending",
        }
        values.update(overrides)
        report = WasteReport(**values)
        db.session.add(report)
        db.session.commit()
        return report.id


def test_admin_dashboard_aggregates_real_database_data(client, admin_app):
    report_id = add_report(admin_app)
    with admin_app.app_context():
        second = WasteReport(
            resident_id=admin_app.test_user_ids["resident"],
            title="Paper report",
            waste_category="Paper",
            latitude=19.1,
            longitude=72.8,
            status="Approved",
        )
        db.session.add(second)
        db.session.flush()
        db.session.add(
            CollectionTask(
                report_id=second.id,
                status="Completed",
            )
        )
        db.session.add(
            DuplicateReportMatch(
                source_report_id=report_id,
                matched_report_id=second.id,
                overall_score=85,
                review_status="Pending Review",
            )
        )
        db.session.commit()

    headers = auth_headers(admin_app, admin_app.test_user_ids["admin"], "admin")
    overview = client.get("/api/v1/admin/dashboard/overview", headers=headers)
    assert overview.status_code == 200
    data = overview.get_json()["data"]
    assert data["total_reports"] == 2
    assert data["pending_reviews"] == 1
    assert data["approved_reports"] == 1
    assert data["completed_collections"] == 1
    assert data["potential_duplicates"] == 1

    categories = client.get("/api/v1/admin/dashboard/categories", headers=headers)
    assert categories.status_code == 200
    category_counts = {row["category"]: row["count"] for row in categories.get_json()["data"]}
    assert category_counts["Plastic"] == 1
    assert category_counts["Paper"] == 1

    statuses = client.get("/api/v1/admin/dashboard/status", headers=headers)
    status_counts = {row["status"]: row["count"] for row in statuses.get_json()["data"]}
    assert status_counts["Pending"] == 1
    assert status_counts["Approved"] == 1

    trends = client.get("/api/v1/admin/dashboard/trends?interval=day", headers=headers)
    assert trends.status_code == 200
    assert sum(point["count"] for point in trends.get_json()["data"]["points"]) == 2


def test_admin_report_list_filters_search_pagination_and_map(client, admin_app):
    first_id = add_report(admin_app, title="Plastic roadside bag", priority="urgent")
    add_report(
        admin_app,
        title="Glass near station",
        waste_category="Glass",
        latitude=19.2,
        longitude=72.9,
        status="Under Review",
    )
    headers = auth_headers(admin_app, admin_app.test_user_ids["admin"], "admin")

    searched = client.get(
        "/api/v1/admin/reports?search=roadside&category=Plastic&status=Pending&page=1&per_page=1",
        headers=headers,
    )
    assert searched.status_code == 200
    result = searched.get_json()["data"]
    assert result["total"] == 1
    assert result["reports"][0]["id"] == first_id
    assert result["per_page"] == 1

    invalid = client.get("/api/v1/admin/reports?status=MadeUp", headers=headers)
    assert invalid.status_code == 400
    invalid_page = client.get("/api/v1/admin/reports?page=0", headers=headers)
    assert invalid_page.status_code == 400

    mapped = client.get(
        "/api/v1/admin/reports/map?category=Plastic&status=Pending",
        headers=headers,
    )
    map_data = mapped.get_json()["data"]
    assert mapped.status_code == 200
    assert map_data["total"] == 1
    assert map_data["reports"][0]["id"] == first_id
    assert "resident" not in map_data["reports"][0]


def test_admin_detail_approval_rejection_and_activity(client, admin_app):
    approve_id = add_report(admin_app)
    reject_id = add_report(admin_app, title="Invalid report")
    headers = auth_headers(admin_app, admin_app.test_user_ids["admin"], "admin")

    detail = client.get(f"/api/v1/admin/reports/{approve_id}", headers=headers)
    assert detail.status_code == 200
    assert detail.get_json()["data"]["resident"]["email"] == "phase5-resident@example.test"

    missing_reason = client.patch(
        f"/api/v1/admin/reports/{reject_id}/reject",
        json={"reason": "  "},
        headers=headers,
    )
    assert missing_reason.status_code == 400

    approved = client.patch(
        f"/api/v1/admin/reports/{approve_id}/approve",
        headers=headers,
    )
    assert approved.status_code == 200
    assert approved.get_json()["data"]["status"] == "Approved"

    rejected = client.patch(
        f"/api/v1/admin/reports/{reject_id}/reject",
        json={"reason": "No waste was present at the submitted location."},
        headers=headers,
    )
    assert rejected.status_code == 200
    assert rejected.get_json()["data"]["rejection_reason"].startswith("No waste")

    with admin_app.app_context():
        report = db.session.get(WasteReport, approve_id)
        assert report.reviewed_by == admin_app.test_user_ids["admin"]
        assert report.reviewed_at is not None
        actions = {event.action for event in ReportActivity.query.all()}
        assert "Report approved" in actions
        assert "Report rejected" in actions
        assert ReportActivity.query.filter_by(report_id=reject_id).first().reason

    activity = client.get("/api/v1/admin/dashboard/activity", headers=headers)
    assert activity.status_code == 200
    assert any(item["event"] == "Report approved" for item in activity.get_json()["data"])

    duplicate_transition = client.patch(
        f"/api/v1/admin/reports/{reject_id}/approve",
        headers=headers,
    )
    assert duplicate_transition.status_code == 409


def test_safe_status_transitions_and_map_missing_coordinates(client, admin_app):
    report_id = add_report(admin_app)
    missing_location_id = add_report(
        admin_app,
        title="No GPS report",
        latitude=None,
        longitude=None,
    )
    headers = auth_headers(admin_app, admin_app.test_user_ids["admin"], "admin")

    changed = client.patch(
        f"/api/v1/admin/reports/{report_id}/status",
        json={"status": "Under Review"},
        headers=headers,
    )
    assert changed.status_code == 200
    invalid = client.patch(
        f"/api/v1/admin/reports/{report_id}/status",
        json={"status": "Assigned"},
        headers=headers,
    )
    assert invalid.status_code == 409

    mapped = client.get("/api/v1/admin/reports/map", headers=headers)
    assert mapped.status_code == 200
    assert all(
        point["id"] != missing_location_id
        for point in mapped.get_json()["data"]["reports"]
    )


def test_dashboard_activity_does_not_duplicate_submission_events(client, admin_app):
    tracked_id = add_report(admin_app, title="Tracked submission")
    legacy_id = add_report(admin_app, title="Legacy submission")
    with admin_app.app_context():
        db.session.add(
            ReportActivity(
                report_id=tracked_id,
                actor_id=admin_app.test_user_ids["resident"],
                action="New report submitted",
                new_status="Pending",
            )
        )
        db.session.commit()

    headers = auth_headers(admin_app, admin_app.test_user_ids["admin"], "admin")
    response = client.get("/api/v1/admin/dashboard/activity", headers=headers)
    assert response.status_code == 200
    submissions = [
        item for item in response.get_json()["data"]
        if item["event"] == "New report submitted"
    ]
    assert len([item for item in submissions if item["report_id"] == tracked_id]) == 1
    assert len([item for item in submissions if item["report_id"] == legacy_id]) == 1


@pytest.mark.parametrize("role", ["resident", "worker"])
def test_non_admin_roles_are_denied(client, admin_app, role):
    user_id = admin_app.test_user_ids[role]
    headers = auth_headers(admin_app, user_id, role)
    for path in (
        "/api/v1/admin/dashboard/overview",
        "/api/v1/admin/reports",
        "/api/v1/admin/reports/map",
    ):
        response = client.get(path, headers=headers)
        assert response.status_code == 403


def test_database_role_not_jwt_claim_controls_admin_access(client, admin_app):
    headers = auth_headers(
        admin_app,
        admin_app.test_user_ids["resident"],
        "admin",
    )
    response = client.get("/api/v1/admin/dashboard/overview", headers=headers)
    assert response.status_code == 403


def test_dashboard_endpoints_require_authentication(client):
    response = client.get("/api/v1/admin/dashboard/overview")
    assert response.status_code == 401
