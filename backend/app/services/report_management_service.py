from datetime import datetime, timezone

from sqlalchemy import or_

from app.ai.classifier import WASTE_CATEGORIES
from app.extensions import db
from app.models.report_activity import ReportActivity
from app.models.waste_report import WasteReport
from app.services.duplicate_detection_service import DuplicateDetectionService


class ReportManagementService:
    ALLOWED_STATUSES = {
        "Pending",
        "Under Review",
        "Approved",
        "Rejected",
        "Assigned",
        "Collected",
        "Resolved",
    }
    TRANSITIONS = {
        "Pending": {"Under Review", "Approved", "Rejected"},
        "Under Review": {"Approved", "Rejected"},
        "Approved": {"Assigned"},
        "Assigned": {"Collected"},
        "Collected": {"Resolved"},
        "Rejected": set(),
        "Resolved": set(),
    }
    PRIORITIES = {"low", "medium", "high", "urgent"}

    @staticmethod
    def _serialize(report, include_private=False):
        data = report.to_dict()
        data["reviewed_by"] = report.reviewed_by
        data["reviewer_name"] = report.reviewer.full_name if report.reviewer else None
        if include_private:
            data["resident"] = {
                "id": report.resident.id,
                "full_name": report.resident.full_name,
                "email": report.resident.email,
                "phone": report.resident.phone,
            } if report.resident else None
        else:
            data.pop("resident_name", None)
        return data

    @classmethod
    def list_reports(
        cls,
        page=1,
        per_page=20,
        search=None,
        category=None,
        status=None,
        priority=None,
        date_from=None,
        date_to=None,
    ):
        query = WasteReport.query
        if search:
            pattern = f"%{search.strip()}%"
            query = query.filter(
                or_(
                    WasteReport.report_code.ilike(pattern),
                    WasteReport.title.ilike(pattern),
                    WasteReport.description.ilike(pattern),
                )
            )
        if category and category != "all":
            query = query.filter(WasteReport.waste_category == category)
        if status and status != "all":
            query = query.filter(WasteReport.status == status)
        if priority and priority != "all":
            query = query.filter(WasteReport.priority == priority)
        if date_from:
            query = query.filter(WasteReport.created_at >= date_from)
        if date_to:
            query = query.filter(WasteReport.created_at < date_to)

        pagination = query.order_by(WasteReport.created_at.desc(), WasteReport.id.desc()).paginate(
            page=page,
            per_page=per_page,
            error_out=False,
        )
        return {
            "reports": [cls._serialize(report) for report in pagination.items],
            "total": pagination.total,
            "page": pagination.page,
            "pages": pagination.pages,
            "per_page": pagination.per_page,
        }

    @classmethod
    def get_report(cls, report_id):
        report = db.session.get(WasteReport, report_id)
        if not report:
            return None, "Waste report not found.", 404

        data = cls._serialize(report, include_private=True)
        matches, error, _ = DuplicateDetectionService.get_matches_for_report(
            report_id=report.id,
            user_id=report.resident_id,
            user_role="admin",
        )
        if error:
            return None, error, 500
        data["duplicate_matches"] = matches
        data["activity"] = [
            {
                "id": event.id,
                "action": event.action,
                "previous_status": event.previous_status,
                "new_status": event.new_status,
                "reason": event.reason,
                "actor": event.actor.full_name if event.actor else None,
                "created_at": event.created_at.isoformat() if event.created_at else None,
            }
            for event in report.activity_entries.order_by(ReportActivity.created_at.desc()).all()
        ]
        return data, None, 200

    @classmethod
    def _transition(cls, report_id, admin_id, new_status, reason=None, action=None):
        if new_status not in cls.ALLOWED_STATUSES:
            return False, "Invalid report status.", 400
        report = db.session.get(WasteReport, report_id)
        if not report:
            return False, "Waste report not found.", 404
        previous_status = report.status
        if new_status not in cls.TRANSITIONS.get(previous_status, set()):
            return (
                False,
                f"Cannot change report status from '{previous_status}' to '{new_status}'.",
                409,
            )
        if new_status == "Rejected" and (not isinstance(reason, str) or not reason.strip()):
            return False, "A rejection reason is required.", 400
        if reason and len(reason.strip()) > 2000:
            return False, "Reason cannot exceed 2000 characters.", 400

        now = datetime.now(timezone.utc)
        report.status = new_status
        report.reviewed_by = admin_id
        report.reviewed_at = now
        report.rejection_reason = reason.strip() if new_status == "Rejected" else None
        event_action = action or {
            "Approved": "Report approved",
            "Rejected": "Report rejected",
        }.get(new_status, "Report status changed")
        db.session.add(
            ReportActivity(
                report_id=report.id,
                actor_id=admin_id,
                action=event_action,
                previous_status=previous_status,
                new_status=new_status,
                reason=reason.strip() if reason and reason.strip() else None,
            )
        )
        try:
            db.session.commit()
            try:
                from app.services.notification_service import NotificationService
                msg = (
                    f"Your report #{report.report_code} has been approved by the municipal operations team."
                    if new_status == "Approved"
                    else f"Your report #{report.report_code} was marked as {new_status}. Reason: {reason or 'N/A'}"
                )
                NotificationService.create_notification(
                    recipient_user_id=report.resident_id,
                    role="resident",
                    notification_type=f"report_{new_status.lower()}",
                    title=f"Waste Report {new_status}",
                    message=msg,
                    related_entity_type="waste_report",
                    related_entity_id=report.id,
                    event_key=f"report_status_{report.id}_{new_status.lower()}",
                )
            except Exception:
                pass
        except Exception:
            db.session.rollback()
            return False, "Could not save report status and activity.", 500
        return True, cls._serialize(report), 200

    @classmethod
    def approve_report(cls, report_id, admin_id):
        return cls._transition(
            report_id,
            admin_id,
            "Approved",
            action="Report approved",
        )

    @classmethod
    def reject_report(cls, report_id, admin_id, reason):
        return cls._transition(
            report_id,
            admin_id,
            "Rejected",
            reason=reason,
            action="Report rejected",
        )

    @classmethod
    def update_status(cls, report_id, admin_id, new_status, reason=None):
        return cls._transition(
            report_id,
            admin_id,
            new_status,
            reason=reason,
        )

    @classmethod
    def map_reports(cls, category=None, status=None, limit=500):
        query = WasteReport.query.filter(
            WasteReport.latitude.isnot(None),
            WasteReport.longitude.isnot(None),
        )
        if category and category != "all":
            query = query.filter(WasteReport.waste_category == category)
        if status and status != "all":
            query = query.filter(WasteReport.status == status)

        total = query.count()
        reports = query.order_by(WasteReport.created_at.desc()).limit(limit).all()
        return {
            "reports": [
                {
                    "id": report.id,
                    "report_code": report.report_code,
                    "title": report.title,
                    "waste_category": report.waste_category,
                    "status": report.status,
                    "priority": report.priority,
                    "latitude": report.latitude,
                    "longitude": report.longitude,
                    "created_at": report.created_at.isoformat() if report.created_at else None,
                }
                for report in reports
            ],
            "total": total,
            "returned": len(reports),
            "truncated": total > len(reports),
        }


def parse_filter_date(value, end_of_day=False):
    if not value:
        return None
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d")
    except (TypeError, ValueError):
        raise ValueError("Dates must use the YYYY-MM-DD format.") from None
    if end_of_day:
        from datetime import timedelta
        return parsed + timedelta(days=1)
    return parsed


def validate_filters(
    search=None,
    category=None,
    status=None,
    priority=None,
    date_from=None,
    date_to=None,
):
    if search is not None and len(search) > 100:
        raise ValueError("Search text cannot exceed 100 characters.")
    if category and category != "all" and category not in WASTE_CATEGORIES:
        raise ValueError("Invalid waste category.")
    if status and status != "all" and status not in ReportManagementService.ALLOWED_STATUSES:
        raise ValueError("Invalid report status.")
    if priority and priority != "all" and priority.lower() not in ReportManagementService.PRIORITIES:
        raise ValueError("Invalid priority.")
    if date_from and date_to and date_from >= date_to:
        raise ValueError("date_from must not be after date_to.")
    if date_from and date_to and (date_to - date_from).days > 366:
        raise ValueError("Date range cannot exceed 366 days.")
