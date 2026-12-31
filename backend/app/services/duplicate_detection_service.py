import logging
from datetime import datetime, timedelta, timezone

from flask import current_app, has_app_context
from sqlalchemy import or_
from sqlalchemy.orm import aliased

from app.extensions import db
from app.models.duplicate_report_match import DuplicateReportMatch
from app.models.waste_report import WasteReport
from app.services.geolocation_service import GeolocationService
from app.utils.similarity import (
    calculate_category_similarity,
    calculate_text_similarity,
    calculate_time_similarity,
)

logger = logging.getLogger(__name__)


class DuplicateDetectionService:
    WEIGHTS = {
        "text": 0.40,
        "geo": 0.35,
        "category": 0.15,
        "time": 0.10,
    }
    THRESHOLD_POSSIBLE = 60.0
    THRESHOLD_HIGH = 80.0
    DEFAULT_TIME_WINDOW_DAYS = 7
    INACTIVE_REPORT_STATUSES = {
        "rejected",
        "cancelled",
        "canceled",
        "resolved",
        "completed",
        "collected",
        "closed",
    }

    @staticmethod
    def _setting(name, default):
        return current_app.config.get(name, default) if has_app_context() else default

    @classmethod
    def _weights(cls):
        configured = {
            "text": float(cls._setting("DUPLICATE_WEIGHT_TEXT", cls.WEIGHTS["text"])),
            "geo": float(cls._setting("DUPLICATE_WEIGHT_GEO", cls.WEIGHTS["geo"])),
            "category": float(cls._setting("DUPLICATE_WEIGHT_CATEGORY", cls.WEIGHTS["category"])),
            "time": float(cls._setting("DUPLICATE_WEIGHT_TIME", cls.WEIGHTS["time"])),
        }
        total = sum(max(0.0, value) for value in configured.values())
        if total <= 0:
            return cls.WEIGHTS
        return {key: max(0.0, value) / total for key, value in configured.items()}

    @classmethod
    def _thresholds(cls):
        possible = float(
            cls._setting("DUPLICATE_THRESHOLD_POSSIBLE", cls.THRESHOLD_POSSIBLE)
        )
        high = float(cls._setting("DUPLICATE_THRESHOLD_HIGH", cls.THRESHOLD_HIGH))
        if not 0 <= possible <= high <= 100:
            raise ValueError("Duplicate score thresholds must satisfy 0 <= possible <= high <= 100.")
        return possible, high

    @classmethod
    def calculate_match_scores(cls, source_report, candidate_report, time_window_days=None):
        """Return explainable signal scores and the weighted score from 0 to 100."""
        time_window_days = time_window_days or int(
            cls._setting("DUPLICATE_TIME_WINDOW_DAYS", cls.DEFAULT_TIME_WINDOW_DAYS)
        )
        text_similarity = calculate_text_similarity(
            source_report.title,
            source_report.description,
            candidate_report.title,
            candidate_report.description,
        )
        geo_similarity, distance_meters = GeolocationService.calculate_geo_similarity(
            source_report.latitude,
            source_report.longitude,
            candidate_report.latitude,
            candidate_report.longitude,
            strong_radius_m=float(cls._setting("DUPLICATE_GEO_STRONG_RADIUS_METERS", 50)),
            possible_radius_m=float(cls._setting("DUPLICATE_GEO_POSSIBLE_RADIUS_METERS", 150)),
            max_radius_m=float(cls._setting("DUPLICATE_GEO_MAX_RADIUS_METERS", 500)),
        )
        category_similarity = calculate_category_similarity(
            source_report.waste_category,
            candidate_report.waste_category,
            cls._setting("DUPLICATE_RELATED_CATEGORIES", None),
        )
        time_similarity = calculate_time_similarity(
            source_report.created_at,
            candidate_report.created_at,
            max_window_days=time_window_days,
        )

        weights = cls._weights()
        overall_score = 100.0 * (
            text_similarity * weights["text"]
            + geo_similarity * weights["geo"]
            + category_similarity * weights["category"]
            + time_similarity * weights["time"]
        )
        return {
            "text_similarity": text_similarity,
            "geo_similarity": geo_similarity,
            "category_similarity": category_similarity,
            "time_similarity": time_similarity,
            "distance_meters": distance_meters,
            "overall_score": round(overall_score, 1),
        }

    @classmethod
    def check_report_for_duplicates(
        cls,
        report_id,
        time_window_days=None,
        db_commit=True,
    ):
        """Compare a report to recent active reports without deleting or rejecting either."""
        try:
            source_report = db.session.get(WasteReport, report_id)
            if not source_report:
                return False, "Report not found.", 404
            if source_report.status.strip().lower() in cls.INACTIVE_REPORT_STATUSES:
                return False, "Duplicate detection is not available for an inactive report.", 409

            if time_window_days is None:
                time_window_days = int(
                    cls._setting("DUPLICATE_TIME_WINDOW_DAYS", cls.DEFAULT_TIME_WINDOW_DAYS)
                )
            time_window_days = max(1, time_window_days)
            possible_threshold, high_threshold = cls._thresholds()

            now_utc = datetime.now(timezone.utc)
            cutoff_date = now_utc - timedelta(days=time_window_days)
            source_created_at = source_report.created_at or now_utc
            if source_created_at.tzinfo is None:
                source_created_at = source_created_at.replace(tzinfo=timezone.utc)
            candidate_start = max(
                cutoff_date,
                source_created_at - timedelta(days=time_window_days),
            )
            candidate_end = min(
                now_utc,
                source_created_at + timedelta(days=time_window_days),
            )
            candidates = []
            if candidate_start <= candidate_end:
                candidates = WasteReport.query.filter(
                    WasteReport.id != source_report.id,
                    WasteReport.created_at >= candidate_start,
                    WasteReport.created_at <= candidate_end,
                    ~db.func.lower(WasteReport.status).in_(cls.INACTIVE_REPORT_STATUSES),
                ).all()

            matches_found = []
            highest_score = 0.0
            best_match_id = None

            for candidate in candidates:
                scores = cls.calculate_match_scores(
                    source_report,
                    candidate,
                    time_window_days=time_window_days,
                )
                if scores["overall_score"] < possible_threshold:
                    continue
                matches_found.append((candidate, scores))
                if scores["overall_score"] > highest_score:
                    highest_score = scores["overall_score"]
                    best_match_id = candidate.id

            saved_matches = []
            for candidate, scores in matches_found:
                pair_key = f"{min(source_report.id, candidate.id)}:{max(source_report.id, candidate.id)}"
                existing_match = DuplicateReportMatch.query.filter_by(
                    pair_key=pair_key
                ).first()
                if existing_match is None:
                    existing_match = DuplicateReportMatch.query.filter(
                        or_(
                            db.and_(
                                DuplicateReportMatch.source_report_id == source_report.id,
                                DuplicateReportMatch.matched_report_id == candidate.id,
                            ),
                            db.and_(
                                DuplicateReportMatch.source_report_id == candidate.id,
                                DuplicateReportMatch.matched_report_id == source_report.id,
                            ),
                        )
                    ).first()

                if existing_match is None:
                    existing_match = DuplicateReportMatch(
                        source_report_id=source_report.id,
                        matched_report_id=candidate.id,
                        pair_key=pair_key,
                        review_status="Pending Review",
                    )
                    db.session.add(existing_match)
                elif existing_match.pair_key is None:
                    existing_match.pair_key = pair_key

                existing_match.text_similarity = scores["text_similarity"]
                existing_match.geo_similarity = scores["geo_similarity"]
                existing_match.category_similarity = scores["category_similarity"]
                existing_match.time_similarity = scores["time_similarity"]
                existing_match.distance_meters = scores["distance_meters"]
                existing_match.overall_score = scores["overall_score"]
                saved_matches.append(existing_match)

            source_report.duplicate_checked_at = now_utc
            if highest_score >= high_threshold:
                source_report.duplicate_status = "high_likelihood"
                source_report.possible_duplicate_of = best_match_id
            elif highest_score >= possible_threshold:
                source_report.duplicate_status = "possible_duplicate"
                source_report.possible_duplicate_of = best_match_id
            else:
                source_report.duplicate_status = "clean"
                source_report.possible_duplicate_of = None

            if db_commit:
                db.session.commit()

            return True, {
                "report_id": source_report.id,
                "duplicate_status": source_report.duplicate_status,
                "detection_status": "completed",
                "matches_count": len(matches_found),
                "highest_score": highest_score,
                "best_match_id": best_match_id,
                "matches": [match.to_dict(include_reports=False) for match in saved_matches],
            }, 200
        except Exception:
            db.session.rollback()
            logger.exception("Duplicate detection failed for report %s", report_id)
            return False, "Duplicate detection could not be completed.", 500

    @staticmethod
    def get_matches_for_report(report_id, user_id, user_role):
        report = db.session.get(WasteReport, report_id)
        if not report:
            return None, "Waste report not found.", 404
        if user_role != "admin" and report.resident_id != user_id:
            return None, "You do not have permission to view matches for this report.", 403

        matches = DuplicateReportMatch.query.filter(
            or_(
                DuplicateReportMatch.source_report_id == report_id,
                DuplicateReportMatch.matched_report_id == report_id,
            )
        ).order_by(DuplicateReportMatch.overall_score.desc()).all()
        return [match.to_dict(include_reports=True) for match in matches], None, 200

    @classmethod
    def get_pending_reviews(
        cls,
        page=1,
        per_page=20,
        status="Pending Review",
        search=None,
        date_from=None,
        date_to=None,
        likelihood=None,
    ):
        query = DuplicateReportMatch.query
        if status and status.lower() != "all":
            query = query.filter(DuplicateReportMatch.review_status == status)
        if search:
            pattern = f"%{search.strip()}%"
            source_report = aliased(WasteReport)
            matched_report = aliased(WasteReport)
            query = query.join(
                source_report,
                DuplicateReportMatch.source_report_id == source_report.id,
            ).join(
                matched_report,
                DuplicateReportMatch.matched_report_id == matched_report.id,
            ).filter(
                or_(
                    source_report.report_code.ilike(pattern),
                    source_report.title.ilike(pattern),
                    source_report.waste_category.ilike(pattern),
                    matched_report.report_code.ilike(pattern),
                    matched_report.title.ilike(pattern),
                    matched_report.waste_category.ilike(pattern),
                )
            )
        if date_from:
            query = query.filter(DuplicateReportMatch.created_at >= date_from)
        if date_to:
            query = query.filter(DuplicateReportMatch.created_at < date_to)
        possible_threshold, high_threshold = cls._thresholds()
        if likelihood == "high":
            query = query.filter(DuplicateReportMatch.overall_score >= high_threshold)
        elif likelihood == "possible":
            query = query.filter(
                DuplicateReportMatch.overall_score >= possible_threshold,
                DuplicateReportMatch.overall_score < high_threshold,
            )

        pagination = query.order_by(
            DuplicateReportMatch.overall_score.desc(),
            DuplicateReportMatch.created_at.desc(),
        ).paginate(page=page, per_page=per_page, error_out=False)
        return {
            "matches": [match.to_dict(include_reports=True) for match in pagination.items],
            "total": pagination.total,
            "page": pagination.page,
            "pages": pagination.pages,
            "per_page": pagination.per_page,
            "thresholds": {
                "possible": possible_threshold,
                "high": high_threshold,
            },
        }

    @staticmethod
    def get_match_by_id(match_id, user_id, user_role):
        match = db.session.get(DuplicateReportMatch, match_id)
        if not match:
            return None, "Duplicate match record not found.", 404
        if user_role != "admin" and (
            match.source_report.resident_id != user_id
            and match.matched_report.resident_id != user_id
        ):
            return None, "Access denied.", 403
        return match.to_dict(include_reports=True), None, 200

    @staticmethod
    def review_match(match_id, admin_id, new_status, notes=None):
        valid_statuses = {
            "Confirmed Duplicate",
            "Not Duplicate",
            "Resolved",
            "Pending Review",
        }
        if not isinstance(new_status, str) or new_status not in valid_statuses:
            return False, "Invalid review status.", 400

        match = db.session.get(DuplicateReportMatch, match_id)
        if not match:
            return False, "Duplicate match record not found.", 404

        match.review_status = new_status
        match.reviewed_at = datetime.now(timezone.utc)
        match.reviewed_by = admin_id
        source_report, matched_report = match.source_report, match.matched_report
        if (matched_report.created_at, matched_report.id) > (
            source_report.created_at,
            source_report.id,
        ):
            source_report, matched_report = matched_report, source_report
        if new_status == "Confirmed Duplicate":
            source_report.duplicate_status = "confirmed_duplicate"
            source_report.possible_duplicate_of = matched_report.id
        elif new_status == "Resolved":
            source_report.duplicate_status = "resolved"
        elif new_status == "Not Duplicate":
            other_active_match = DuplicateReportMatch.query.filter(
                or_(
                    DuplicateReportMatch.source_report_id == source_report.id,
                    DuplicateReportMatch.matched_report_id == source_report.id,
                ),
                DuplicateReportMatch.id != match.id,
                DuplicateReportMatch.review_status.in_(
                    ["Pending Review", "Confirmed Duplicate"]
                ),
            ).first()
            if not other_active_match:
                source_report.duplicate_status = "not_duplicate"
                source_report.possible_duplicate_of = None

        try:
            db.session.commit()
            return True, match.to_dict(include_reports=True), 200
        except Exception:
            db.session.rollback()
            logger.exception("Failed to save duplicate review %s", match_id)
            return False, "Failed to save duplicate review.", 500
