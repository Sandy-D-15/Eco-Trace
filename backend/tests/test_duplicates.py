from datetime import datetime, timedelta, timezone
import secrets
from types import SimpleNamespace
import pytest
from flask_jwt_extended import create_access_token
from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.waste_report import WasteReport
from app.models.duplicate_report_match import DuplicateReportMatch
from app.services.duplicate_detection_service import DuplicateDetectionService
from app.services.geolocation_service import GeolocationService
from app.utils.similarity import (
    calculate_text_similarity,
    calculate_category_similarity,
    calculate_time_similarity
)
from testing_config import TestConfig

@pytest.fixture
def app():
    app = create_app(TestConfig)
    app.config["TESTING"] = True
    with app.app_context():
        db.create_all()
        test_password = secrets.token_urlsafe(24)
        # Seed test users
        admin = User(full_name="Municipal Admin", email="admin@ecotrace.org", role="admin")
        admin.set_password(test_password)
        res1 = User(full_name="Citizen One", email="res1@example.com", role="resident")
        res1.set_password(test_password)
        res2 = User(full_name="Citizen Two", email="res2@example.com", role="resident")
        res2.set_password(test_password)
        db.session.add_all([admin, res1, res2])
        db.session.commit()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def get_token(app, user_id, role):
    with app.app_context():
        return create_access_token(identity=str(user_id), additional_claims={"role": role})

# Test 1 & 2: Identical descriptions and nearby GPS (< 50m) yield high duplicate likelihood
def test_identical_nearby_reports(app):
    with app.app_context():
        now = datetime.now(timezone.utc)
        rep1 = WasteReport(
            resident_id=2,
            title="Overflowing Plastic Bin",
            description="Large pile of empty mineral water bottles near metro station exit",
            waste_category="Plastic",
            latitude=19.113600,
            longitude=72.869700,
            status="Pending",
            created_at=now - timedelta(hours=2)
        )
        rep2 = WasteReport(
            resident_id=3,
            title="Overflowing Plastic Bin",
            description="Large pile of empty mineral water bottles near metro station exit",
            waste_category="Plastic",
            latitude=19.113700, # ~15 meters away
            longitude=72.869750,
            status="Pending",
            created_at=now
        )
        db.session.add_all([rep1, rep2])
        db.session.commit()

        scores = DuplicateDetectionService.calculate_match_scores(rep2, rep1)
        assert scores["text_similarity"] == 1.0
        assert scores["geo_similarity"] == 1.0
        assert scores["category_similarity"] == 1.0
        assert scores["overall_score"] >= 80.0
        assert scores["distance_meters"] < 50.0

# Test 3: Identical descriptions but distant locations (> 500m)
def test_identical_text_distant_locations(app):
    with app.app_context():
        now = datetime.now(timezone.utc)
        rep1 = WasteReport(
            resident_id=2,
            title="Plastic Bin Full",
            description="Piles of plastic bottles on sidewalk",
            waste_category="Plastic",
            latitude=19.1136, # Andheri
            longitude=72.8697,
            status="Pending",
            created_at=now
        )
        rep2 = WasteReport(
            resident_id=3,
            title="Plastic Bin Full",
            description="Piles of plastic bottles on sidewalk",
            waste_category="Plastic",
            latitude=19.0657, # BKC (~6 km away)
            longitude=72.8687,
            status="Pending",
            created_at=now
        )
        db.session.add_all([rep1, rep2])
        db.session.commit()

        scores = DuplicateDetectionService.calculate_match_scores(rep2, rep1)
        assert scores["text_similarity"] == 1.0
        assert scores["geo_similarity"] == 0.0 # Distant -> 0
        assert scores["overall_score"] < 70.0 # Cannot be high match when distant

# Test 4: Different waste categories reduce category score
def test_different_waste_categories():
    assert calculate_category_similarity("Plastic", "Plastic") == 1.0
    assert calculate_category_similarity("Plastic", "Mixed Waste") == 0.5
    assert calculate_category_similarity("Plastic", "E-Waste") == 0.0

# Test 5: Reports outside time window (> 7 days) are excluded
def test_time_window_exclusion(app):
    with app.app_context():
        now = datetime.now(timezone.utc)
        old_report = WasteReport(
            resident_id=2,
            title="Old Plastic trash",
            description="Trash on road",
            waste_category="Plastic",
            latitude=19.1136,
            longitude=72.8697,
            status="Pending",
            created_at=now - timedelta(days=10) # 10 days ago (outside 7d window)
        )
        new_report = WasteReport(
            resident_id=3,
            title="Old Plastic trash",
            description="Trash on road",
            waste_category="Plastic",
            latitude=19.1136,
            longitude=72.8697,
            status="Pending",
            created_at=now
        )
        db.session.add_all([old_report, new_report])
        db.session.commit()

        success, data, code = DuplicateDetectionService.check_report_for_duplicates(new_report.id)
        assert success is True
        assert data["matches_count"] == 0 # Excluded due to > 7 days


def test_stale_source_is_not_compared_with_recent_reports(app):
    with app.app_context():
        now = datetime.now(timezone.utc)
        stale = WasteReport(
            resident_id=2,
            title="Same plastic pile",
            description="Plastic bottles along the sidewalk",
            waste_category="Plastic",
            latitude=19.1136,
            longitude=72.8697,
            status="Pending",
            created_at=now - timedelta(days=10),
        )
        recent = WasteReport(
            resident_id=3,
            title="Same plastic pile",
            description="Plastic bottles along the sidewalk",
            waste_category="Plastic",
            latitude=19.1136,
            longitude=72.8697,
            status="Pending",
            created_at=now,
        )
        db.session.add_all([stale, recent])
        db.session.commit()

        success, result, status_code = DuplicateDetectionService.check_report_for_duplicates(
            stale.id
        )
        assert success is True
        assert status_code == 200
        assert result["matches_count"] == 0

# Test 6: Rejected reports are excluded
def test_rejected_reports_excluded(app):
    with app.app_context():
        now = datetime.now(timezone.utc)
        rejected_report = WasteReport(
            resident_id=2,
            title="Spam false alarm",
            description="Nothing here",
            waste_category="Plastic",
            latitude=19.1136,
            longitude=72.8697,
            status="Rejected", # Rejected
            created_at=now - timedelta(hours=1)
        )
        new_report = WasteReport(
            resident_id=3,
            title="Spam false alarm",
            description="Nothing here",
            waste_category="Plastic",
            latitude=19.1136,
            longitude=72.8697,
            status="Pending",
            created_at=now
        )
        db.session.add_all([rejected_report, new_report])
        db.session.commit()

        success, data, code = DuplicateDetectionService.check_report_for_duplicates(new_report.id)
        assert success is True
        assert data["matches_count"] == 0

# Test 7 & 8: Missing/extreme GPS & empty descriptions handled safely
def test_extreme_coordinates_and_empty_text():
    # Distance with invalid bounds returns infinity and score 0.0
    dist = GeolocationService.haversine_distance(999, 999, 19.11, 72.86)
    assert dist == float("inf")
    score, d = GeolocationService.calculate_geo_similarity(999, 999, 19.11, 72.86)
    assert score == 0.0
    missing_score, missing_distance = GeolocationService.calculate_geo_similarity(
        None, None, 19.11, 72.86
    )
    assert missing_score == 0.0
    assert missing_distance == float("inf")

    # Empty text comparison returns 0.0 without throwing exceptions
    text_score = calculate_text_similarity("", "", None, None)
    assert text_score == 0.0

# Test 9: Duplicate match record uniqueness
def test_match_record_uniqueness(app):
    with app.app_context():
        now = datetime.now(timezone.utc)
        rep1 = WasteReport(resident_id=2, title="T1", waste_category="Plastic", latitude=19.1, longitude=72.8, created_at=now)
        rep2 = WasteReport(resident_id=3, title="T1", waste_category="Plastic", latitude=19.1, longitude=72.8, created_at=now)
        db.session.add_all([rep1, rep2])
        db.session.commit()

        # Reverse-direction checks reuse the same record as well.
        DuplicateDetectionService.check_report_for_duplicates(rep1.id)
        DuplicateDetectionService.check_report_for_duplicates(rep2.id)
        DuplicateDetectionService.check_report_for_duplicates(rep2.id)

        count = DuplicateReportMatch.query.filter(
            db.or_(
                db.and_(
                    DuplicateReportMatch.source_report_id == rep1.id,
                    DuplicateReportMatch.matched_report_id == rep2.id,
                ),
                db.and_(
                    DuplicateReportMatch.source_report_id == rep2.id,
                    DuplicateReportMatch.matched_report_id == rep1.id,
                ),
            )
        ).count()
        assert count == 1

# Test 10: Unauthorized resident cannot access other residents' duplicate records
def test_resident_unauthorized_access(app, client):
    admin_token = get_token(app, user_id=1, role="admin")
    res1_token = get_token(app, user_id=2, role="resident")
    res2_token = get_token(app, user_id=3, role="resident")

    # Create reports
    with app.app_context():
        now = datetime.now(timezone.utc)
        r1 = WasteReport(resident_id=2, title="Citizen 1 Trash", waste_category="Paper", latitude=19.11, longitude=72.86, created_at=now)
        r2 = WasteReport(resident_id=2, title="Citizen 1 Trash dup", waste_category="Paper", latitude=19.11, longitude=72.86, created_at=now)
        db.session.add_all([r1, r2])
        db.session.commit()
        r1_id, r2_id = r1.id, r2.id
        DuplicateDetectionService.check_report_for_duplicates(r2_id)

    # Resident 2 attempts to view resident 1's matches -> 403 Forbidden
    res = client.get(f"/api/v1/duplicates/report/{r1_id}", headers={"Authorization": f"Bearer {res2_token}"})
    assert res.status_code == 403

    # Admin can view matches -> 200 OK
    res_admin = client.get(f"/api/v1/duplicates/report/{r1_id}", headers={"Authorization": f"Bearer {admin_token}"})
    assert res_admin.status_code == 200

# Test 11, 12, 13: Admin review permissions & Confirm / Dismiss duplicate
def test_admin_review_workflow(app, client):
    admin_token = get_token(app, user_id=1, role="admin")
    res_token = get_token(app, user_id=2, role="resident")

    with app.app_context():
        now = datetime.now(timezone.utc)
        orig = WasteReport(resident_id=2, title="Road Garbage", waste_category="Organic", latitude=19.11, longitude=72.86, created_at=now)
        dup = WasteReport(resident_id=3, title="Road Garbage", waste_category="Organic", latitude=19.1101, longitude=72.8601, created_at=now)
        db.session.add_all([orig, dup])
        db.session.commit()
        DuplicateDetectionService.check_report_for_duplicates(dup.id)
        match = DuplicateReportMatch.query.filter_by(source_report_id=dup.id, matched_report_id=orig.id).first()
        match_id = match.id

    # 1. Resident cannot review match -> 403
    res_forbidden = client.patch(f"/api/v1/duplicates/{match_id}/review", json={
        "review_status": "Confirmed Duplicate"
    }, headers={"Authorization": f"Bearer {res_token}"})
    assert res_forbidden.status_code == 403

    # 2. Admin confirms duplicate -> 200
    res_confirm = client.patch(f"/api/v1/duplicates/{match_id}/review", json={
        "review_status": "Confirmed Duplicate"
    }, headers={"Authorization": f"Bearer {admin_token}"})
    assert res_confirm.status_code == 200
    assert res_confirm.get_json()["data"]["review_status"] == "Confirmed Duplicate"

    # Check that source report was flagged as confirmed_duplicate
    with app.app_context():
        rep = db.session.get(WasteReport, dup.id)
        assert rep.duplicate_status == "confirmed_duplicate"

    # 3. Admin marks as Not Duplicate -> 200
    res_dismiss = client.patch(f"/api/v1/duplicates/{match_id}/review", json={
        "review_status": "Not Duplicate"
    }, headers={"Authorization": f"Bearer {admin_token}"})
    assert res_dismiss.status_code == 200
    assert res_dismiss.get_json()["data"]["review_status"] == "Not Duplicate"


def test_similar_descriptions_nearby_locations_are_possible_matches(app):
    with app.app_context():
        now = datetime.now(timezone.utc)
        first = WasteReport(
            resident_id=2,
            title="Overflowing bin with plastic bottles",
            description="Plastic bottles scattered beside the public bin",
            waste_category="Plastic",
            latitude=19.1136,
            longitude=72.8697,
            created_at=now - timedelta(hours=1),
        )
        second = WasteReport(
            resident_id=3,
            title="Plastic bottle bin is overflowing",
            description="Bottles around a full street waste container",
            waste_category="Plastic",
            latitude=19.1137,
            longitude=72.8697,
            created_at=now,
        )
        db.session.add_all([first, second])
        db.session.commit()

        scores = DuplicateDetectionService.calculate_match_scores(second, first)
        assert 0 < scores["text_similarity"] < 1
        assert scores["geo_similarity"] == 1.0
        assert scores["overall_score"] >= 60


def test_admin_pending_queue_requires_admin_and_supports_search(app, client):
    with app.app_context():
        now = datetime.now(timezone.utc)
        first = WasteReport(
            resident_id=2,
            title="Roadside plastic pile",
            waste_category="Plastic",
            latitude=19.11,
            longitude=72.86,
            created_at=now,
        )
        second = WasteReport(
            resident_id=3,
            title="Roadside plastic pile",
            waste_category="Plastic",
            latitude=19.1101,
            longitude=72.8601,
            created_at=now,
        )
        db.session.add_all([first, second])
        db.session.commit()
        DuplicateDetectionService.check_report_for_duplicates(second.id)

    resident_token = get_token(app, user_id=2, role="resident")
    admin_token = get_token(app, user_id=1, role="admin")
    denied = client.get(
        "/api/v1/duplicates/pending",
        headers={"Authorization": f"Bearer {resident_token}"},
    )
    assert denied.status_code == 403

    response = client.get(
        "/api/v1/duplicates/pending?search=Roadside",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    assert response.get_json()["data"]["total"] == 1


# Test 14: Report creation succeeds even if duplicate detection service has a simulated failure
def test_resilience_on_duplicate_detection_failure(app, client, monkeypatch):
    token = get_token(app, user_id=2, role="resident")

    # Monkeypatch DuplicateDetectionService to throw an exception
    def failing_check(*args, **kwargs):
        raise RuntimeError("Simulated duplicate detection failure")

    monkeypatch.setattr(DuplicateDetectionService, "check_report_for_duplicates", failing_check)

    # Submitting a report should still succeed (HTTP 201) and not crash
    res = client.post("/api/v1/reports", data={
        "title": "Report with failing duplicate checker",
        "waste_category": "Plastic",
        "latitude": 19.1136,
        "longitude": 72.8697
    }, headers={"Authorization": f"Bearer {token}"})

    assert res.status_code == 201
    assert res.get_json()["status"] == "success"
    response_data = res.get_json()["data"]
    assert response_data["duplicate_detection"]["status"] == "unavailable"
    with app.app_context():
        assert WasteReport.query.filter_by(
            title="Report with failing duplicate checker"
        ).count() == 1
