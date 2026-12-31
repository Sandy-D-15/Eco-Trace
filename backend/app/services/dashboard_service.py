from datetime import date, datetime, time, timedelta, timezone

from flask import current_app
from sqlalchemy import func

from app.ai.classifier import WASTE_CATEGORIES
from app.extensions import db
from app.models.collection_task import CollectionTask
from app.models.duplicate_report_match import DuplicateReportMatch
from app.models.report_activity import ReportActivity
from app.models.waste_report import WasteReport


class DashboardService:
    REPORT_STATUSES = [
        "Pending",
        "Under Review",
        "Approved",
        "Rejected",
        "Assigned",
        "Collected",
        "Resolved",
    ]

    @classmethod
    def duplicate_counts(cls):
        high = float(current_app.config.get("DUPLICATE_THRESHOLD_HIGH", 80))
        possible = float(current_app.config.get("DUPLICATE_THRESHOLD_POSSIBLE", 60))
        grouped = dict(
            db.session.query(
                DuplicateReportMatch.review_status,
                func.count(DuplicateReportMatch.id),
            )
            .group_by(DuplicateReportMatch.review_status)
            .all()
        )
        return {
            "high_likelihood": DuplicateReportMatch.query.filter(
                DuplicateReportMatch.overall_score >= high
            ).count(),
            "possible": DuplicateReportMatch.query.filter(
                DuplicateReportMatch.overall_score >= possible,
                DuplicateReportMatch.overall_score < high,
            ).count(),
            "pending_review": grouped.get("Pending Review", 0),
            "confirmed": grouped.get("Confirmed Duplicate", 0),
            "not_duplicate": grouped.get("Not Duplicate", 0),
        }

    @classmethod
    def overview(cls):
        status_counts = dict(
            db.session.query(WasteReport.status, func.count(WasteReport.id))
            .group_by(WasteReport.status)
            .all()
        )
        duplicate_counts = cls.duplicate_counts()
        completed_collections = CollectionTask.query.filter(
            CollectionTask.status.in_(["Collected", "Completed"])
        ).count()
        return {
            "total_reports": sum(status_counts.values()),
            "pending_reviews": status_counts.get("Pending", 0),
            "approved_reports": status_counts.get("Approved", 0),
            "under_review": status_counts.get("Under Review", 0),
            "completed_collections": completed_collections,
            "potential_duplicates": duplicate_counts["pending_review"],
            "duplicates": duplicate_counts,
        }

    @staticmethod
    def _date_range(date_from=None, date_to=None, default_days=30):
        today = datetime.now(timezone.utc).date()
        start = date.fromisoformat(date_from) if date_from else today - timedelta(days=default_days - 1)
        end = date.fromisoformat(date_to) if date_to else today
        if start > end:
            raise ValueError("date_from must not be after date_to.")
        if (end - start).days > 365:
            raise ValueError("Date range cannot exceed 366 days.")
        return datetime.combine(start, time.min), datetime.combine(end + timedelta(days=1), time.min)

    @classmethod
    def trends(cls, interval="day", date_from=None, date_to=None):
        if interval not in {"day", "week", "month"}:
            raise ValueError("interval must be day, week, or month.")
        start, end = cls._date_range(date_from, date_to)
        dialect = db.engine.dialect.name
        created_at = WasteReport.created_at
        if interval == "month":
            bucket = (
                func.date_format(created_at, "%Y-%m")
                if dialect == "mysql"
                else func.strftime("%Y-%m", created_at)
            )
        elif interval == "week":
            bucket = (
                func.date_format(created_at, "%x-%v")
                if dialect == "mysql"
                else func.strftime("%Y-%W", created_at)
            )
        else:
            bucket = func.date(created_at)

        rows = (
            db.session.query(bucket.label("period"), func.count(WasteReport.id))
            .filter(created_at >= start, created_at < end)
            .group_by(bucket)
            .order_by(bucket)
            .all()
        )
        return {
            "interval": interval,
            "date_from": start.date().isoformat(),
            "date_to": (end.date() - timedelta(days=1)).isoformat(),
            "points": [{"period": str(period), "count": count} for period, count in rows],
        }

    @staticmethod
    def categories():
        counts = dict(
            db.session.query(WasteReport.waste_category, func.count(WasteReport.id))
            .group_by(WasteReport.waste_category)
            .all()
        )
        ordered = [{"category": category, "count": counts.pop(category, 0)} for category in WASTE_CATEGORIES]
        ordered.extend(
            {"category": category, "count": count}
            for category, count in sorted(counts.items())
        )
        return ordered

    @classmethod
    def statuses(cls):
        counts = dict(
            db.session.query(WasteReport.status, func.count(WasteReport.id))
            .group_by(WasteReport.status)
            .all()
        )
        statuses = [
            {"status": status, "count": counts.pop(status, 0)}
            for status in cls.REPORT_STATUSES
        ]
        statuses.extend(
            {"status": status, "count": count}
            for status, count in sorted(counts.items())
        )
        return statuses

    @staticmethod
    def _timestamp_key(value):
        if value is None:
            return 0
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.timestamp()

    @classmethod
    def activity(cls, limit=20):
        activities = []
        recent_reports = WasteReport.query.order_by(WasteReport.created_at.desc()).limit(limit).all()
        report_ids = [report.id for report in recent_reports]
        submission_events = (
            ReportActivity.query.filter(
                ReportActivity.report_id.in_(report_ids),
                ReportActivity.action == "New report submitted",
            ).all()
            if report_ids
            else []
        )
        reports_with_submission_events = {event.report_id for event in submission_events}
        for report in recent_reports:
            if report.id in reports_with_submission_events:
                continue
            activities.append({
                "id": f"report-{report.id}",
                "report_id": report.id,
                "report_code": report.report_code,
                "title": report.title,
                "event": "New report submitted",
                "actor": report.resident.full_name if report.resident else None,
                "status": report.status,
                "reason": None,
                "created_at": report.created_at.isoformat() if report.created_at else None,
                "_sort": report.created_at,
            })

        events = submission_events + (
            ReportActivity.query.order_by(ReportActivity.created_at.desc())
            .filter(ReportActivity.action != "New report submitted")
            .limit(limit)
            .all()
        )
        for event in events:
            report = event.report
            activities.append({
                "id": f"activity-{event.id}",
                "report_id": event.report_id,
                "report_code": report.report_code if report else None,
                "title": report.title if report else None,
                "event": event.action,
                "actor": event.actor.full_name if event.actor else None,
                "status": event.new_status,
                "reason": event.reason,
                "created_at": event.created_at.isoformat() if event.created_at else None,
                "_sort": event.created_at,
            })

        reviewed_matches = (
            DuplicateReportMatch.query.filter(
                DuplicateReportMatch.review_status.in_(
                    ["Confirmed Duplicate", "Not Duplicate", "Resolved"]
                ),
                DuplicateReportMatch.reviewed_at.isnot(None),
            )
            .order_by(DuplicateReportMatch.reviewed_at.desc())
            .limit(limit)
            .all()
        )
        for match in reviewed_matches:
            report = match.source_report
            activities.append({
                "id": f"duplicate-{match.id}",
                "report_id": match.source_report_id,
                "report_code": report.report_code if report else None,
                "title": report.title if report else None,
                "event": f"Duplicate review: {match.review_status}",
                "actor": match.reviewer.full_name if match.reviewer else None,
                "status": match.review_status,
                "reason": None,
                "created_at": match.reviewed_at.isoformat(),
                "_sort": match.reviewed_at,
            })

        activities.sort(key=lambda item: cls._timestamp_key(item["_sort"]), reverse=True)
        result = activities[:limit]
        for item in result:
            item.pop("_sort", None)
        return result
