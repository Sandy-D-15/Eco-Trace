from datetime import datetime, time, timezone
from decimal import Decimal, InvalidOperation

from flask import current_app
from sqlalchemy import or_

from app.extensions import db
from app.models.assignment import Assignment
from app.models.collection_activity import CollectionActivity
from app.models.collection_task import CollectionTask
from app.models.waste_report import WasteReport


class CollectionService:
    PRIORITIES = {"Low", "Normal", "High", "Urgent"}
    API_STATUSES = {
        "Pending Assignment": "Queued",
        "Pending": "Pending",
        "Assigned": "Scheduled",
        "Accepted": "Accepted",
        "In Progress": "In Progress",
        "Collected": "Collected",
        "Completed": "Completed",
        "Cancelled": "Cancelled",
    }
    ACTIVE_TASK_STATUSES = {
        "Queued",
        "Pending",
        "Scheduled",
        "Assigned",
        "Accepted",
        "In Progress",
        "Collected",
    }

    @classmethod
    def _parse_schedule(cls, payload, optional=True):
        raw = payload.get("scheduled_at")
        if raw:
            try:
                scheduled = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
            except ValueError:
                raise ValueError("scheduled_at must be a valid ISO-8601 datetime.") from None
            if scheduled.tzinfo is None:
                scheduled = scheduled.replace(tzinfo=timezone.utc)
            scheduled = scheduled.astimezone(timezone.utc)
        else:
            date_value = payload.get("scheduled_date")
            time_value = payload.get("scheduled_time")
            if not date_value and not time_value and optional:
                return None
            try:
                scheduled_date = datetime.strptime(date_value, "%Y-%m-%d").date()
                scheduled_time = time.fromisoformat(time_value or "00:00")
                scheduled = datetime.combine(
                    scheduled_date,
                    scheduled_time,
                    tzinfo=timezone.utc,
                )
            except (TypeError, ValueError):
                raise ValueError("A valid scheduled_date and scheduled_time are required.") from None
        if scheduled < datetime.now(timezone.utc):
            raise ValueError("Collection schedule cannot be in the past.")
        return scheduled

    @classmethod
    def serialize(cls, task, details=False):
        report = task.report
        schedule = task.scheduled_at
        data = {
            "id": task.id,
            "request_code": task.task_code,
            "task_code": task.task_code,
            "report_id": task.report_id,
            "report_code": report.report_code if report else None,
            "report_title": report.title if report else None,
            "waste_category": report.waste_category if report else None,
            "report_description": report.description if report else None,
            "address": report.address if report else None,
            "latitude": report.latitude if report else None,
            "longitude": report.longitude if report else None,
            "priority": task.priority,
            "scheduled_at": schedule.isoformat() if schedule else None,
            "scheduled_date": schedule.date().isoformat() if schedule else None,
            "scheduled_time": schedule.time().isoformat(timespec="minutes") if schedule else None,
            "estimated_waste_quantity": (
                float(task.estimated_waste_quantity)
                if task.estimated_waste_quantity is not None
                else None
            ),
            "quantity_unit": task.quantity_unit,
            "status": cls._api_status(task.status),
            "stored_status": task.status,
            "created_by": task.created_by,
            "assigned_worker_id": task.assigned_worker_id,
            "worker_name": task.worker.full_name if task.worker else None,
            "vehicle_id": task.vehicle_id,
            "vehicle_registration": task.vehicle.registration_number if task.vehicle else None,
            "created_at": task.created_at.isoformat() if task.created_at else None,
            "updated_at": task.updated_at.isoformat() if task.updated_at else None,
        }
        assignments = task.assignments.order_by(Assignment.assigned_at.desc()).all()
        data["active_assignment"] = next(
            (
                assignment.to_dict()
                for assignment in assignments
                if assignment.assignment_status in Assignment.ACTIVE_STATUSES
            ),
            None,
        )
        data["evidence"] = [
            assignment.evidence.to_dict()
            for assignment in assignments
            if assignment.evidence
        ]
        if details:
            data["assignments"] = [assignment.to_dict() for assignment in assignments]
            data["activity"] = [
                {
                    "id": entry.id,
                    "action": entry.action,
                    "previous_status": entry.previous_status,
                    "new_status": entry.new_status,
                    "reason": entry.reason,
                    "actor": entry.actor.full_name if entry.actor else None,
                    "created_at": entry.created_at.isoformat() if entry.created_at else None,
                }
                for entry in CollectionActivity.query.filter_by(
                    collection_request_id=task.id
                ).order_by(CollectionActivity.created_at.desc()).all()
            ]
        return data

    @classmethod
    def _api_status(cls, status):
        return {
            "Queued": "Pending Assignment",
            "Pending": "Pending Assignment",
            "Scheduled": "Assigned",
        }.get(status, status)

    @classmethod
    def list_requests(
        cls,
        status="all",
        priority="all",
        search="",
        page=1,
        per_page=20,
    ):
        query = CollectionTask.query.join(WasteReport)
        if status != "all":
            stored_status = cls.API_STATUSES.get(status)
            if not stored_status:
                raise ValueError("Invalid collection request status.")
            if status == "Assigned":
                query = query.filter(CollectionTask.status.in_(["Scheduled", "Assigned"]))
            elif status == "Pending Assignment":
                query = query.filter(CollectionTask.status.in_(["Queued", "Pending"]))
            else:
                query = query.filter(CollectionTask.status == stored_status)
        if priority != "all":
            if priority not in cls.PRIORITIES:
                raise ValueError("Invalid collection priority.")
            query = query.filter(CollectionTask.priority == priority)
        if search:
            pattern = f"%{search.strip()}%"
            query = query.filter(
                or_(
                    CollectionTask.task_code.ilike(pattern),
                    WasteReport.report_code.ilike(pattern),
                    WasteReport.title.ilike(pattern),
                )
            )
        pagination = query.order_by(CollectionTask.created_at.desc()).paginate(
            page=page,
            per_page=per_page,
            error_out=False,
        )
        return {
            "requests": [cls.serialize(task) for task in pagination.items],
            "total": pagination.total,
            "page": pagination.page,
            "pages": pagination.pages,
            "per_page": pagination.per_page,
        }

    @classmethod
    def get_request(cls, request_id):
        task = db.session.get(CollectionTask, request_id)
        return cls.serialize(task, details=True) if task else None

    @classmethod
    def create_request(cls, payload, admin_id):
        try:
            report_id = int(payload.get("report_id"))
        except (TypeError, ValueError):
            return False, "report_id must be an integer.", 400
        priority = payload.get("priority", "Normal")
        if priority not in cls.PRIORITIES:
            return False, "Invalid collection priority.", 400
        try:
            scheduled = cls._parse_schedule(payload)
        except ValueError as error:
            return False, str(error), 400
        try:
            quantity = payload.get("estimated_waste_quantity")
            quantity = Decimal(str(quantity)) if quantity not in (None, "") else None
            if quantity is not None and (not quantity.is_finite() or quantity <= 0):
                return False, "Estimated waste quantity must be a positive number.", 400
        except (InvalidOperation, ValueError):
            return False, "Estimated waste quantity must be a positive number.", 400
        unit = str(payload.get("quantity_unit", "")).strip() or None
        if quantity is not None and (not unit or len(unit) > 20):
            return False, "A quantity unit of at most 20 characters is required.", 400

        report = WasteReport.query.filter_by(id=report_id).with_for_update().first()
        if not report:
            return False, "Waste report not found.", 404
        if report.status == "Rejected":
            return False, "Rejected reports cannot be scheduled for collection.", 409
        if report.status != "Approved":
            return False, "Only approved reports can be scheduled for collection.", 409
        active = CollectionTask.query.filter(
            CollectionTask.report_id == report.id,
            CollectionTask.status.in_(cls.ACTIVE_TASK_STATUSES),
        ).first()
        if active:
            return False, "An active collection request already exists for this report.", 409

        task = CollectionTask(
            report_id=report.id,
            status="Queued",
            priority=priority,
            scheduled_at=scheduled,
            estimated_waste_quantity=quantity,
            quantity_unit=unit,
            created_by=admin_id,
        )
        db.session.add(task)
        try:
            db.session.flush()
            db.session.add(
                CollectionActivity(
                    collection_request_id=task.id,
                    actor_id=admin_id,
                    action="Collection request created",
                    new_status=task.status,
                )
            )
            db.session.commit()
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Failed to create collection request for report %s", report_id)
            return False, "Collection request could not be saved.", 500
        return True, cls.serialize(task, details=True), 201

    @classmethod
    def schedule_request(cls, request_id, admin_id, payload):
        task = db.session.get(CollectionTask, request_id)
        if not task:
            return False, "Collection request not found.", 404
        if task.status not in {"Queued", "Pending", "Scheduled", "Assigned"}:
            return False, "Only pending or assigned requests can be rescheduled.", 409
        try:
            scheduled = cls._parse_schedule(payload, optional=False)
        except ValueError as error:
            return False, str(error), 400
        previous = task.status
        task.scheduled_at = scheduled
        task.status = "Scheduled"
        db.session.add(
            CollectionActivity(
                collection_request_id=task.id,
                actor_id=admin_id,
                action="Collection scheduled",
                previous_status=previous,
                new_status=task.status,
            )
        )
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Failed to schedule collection request %s", request_id)
            return False, "Collection could not be scheduled.", 500
        return True, cls.serialize(task, details=True), 200

    @classmethod
    def cancel_request(cls, request_id, admin_id, reason):
        task = CollectionTask.query.filter_by(id=request_id).with_for_update().first()
        if not task:
            return False, "Collection request not found.", 404
        if task.status not in {"Queued", "Pending", "Scheduled", "Assigned", "Accepted"}:
            return False, "Collection request can no longer be cancelled.", 409
        if not isinstance(reason, str) or not reason.strip():
            return False, "A cancellation reason is required.", 400
        previous = task.status
        assignments = Assignment.query.filter(
            Assignment.collection_request_id == task.id,
            Assignment.assignment_status.in_(Assignment.ACTIVE_STATUSES),
        ).all()
        from app.services.assignment_service import AssignmentService

        for assignment in assignments:
            assignment.assignment_status = "Cancelled"
            AssignmentService._release_resources(assignment)
        task.status = "Cancelled"
        task.cancelled_at = datetime.now(timezone.utc)
        if task.report and task.report.status == "Assigned":
            task.report.status = "Approved"
        db.session.add(
            CollectionActivity(
                collection_request_id=task.id,
                actor_id=admin_id,
                action="Collection request cancelled",
                previous_status=previous,
                new_status=task.status,
                reason=reason.strip(),
            )
        )
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Failed to cancel collection request %s", request_id)
            return False, "Collection could not be cancelled.", 500
        return True, cls.serialize(task, details=True), 200

    @classmethod
    def available_reports(cls):
        active_reports = db.session.query(CollectionTask.report_id).filter(
            CollectionTask.status.in_(cls.ACTIVE_TASK_STATUSES)
        )
        reports = WasteReport.query.filter(
            WasteReport.status == "Approved",
            ~WasteReport.id.in_(active_reports),
        ).order_by(WasteReport.created_at.desc()).all()
        return [
            {
                "id": report.id,
                "report_code": report.report_code,
                "title": report.title,
                "description": report.description,
                "waste_category": report.waste_category,
                "priority": report.priority,
                "address": report.address,
                "latitude": report.latitude,
                "longitude": report.longitude,
                "created_at": report.created_at.isoformat() if report.created_at else None,
            }
            for report in reports
        ]
