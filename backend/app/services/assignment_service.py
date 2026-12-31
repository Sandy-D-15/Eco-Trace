from datetime import datetime, timezone
from decimal import Decimal

from flask import current_app
from sqlalchemy import or_

from app.extensions import db
from app.models.assignment import Assignment
from app.models.collection_activity import CollectionActivity
from app.models.collection_evidence import CollectionEvidence
from app.models.collection_task import CollectionTask
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.waste_report import WasteReport
from app.models.worker_profile import WorkerProfile
from app.services.collection_service import CollectionService


class AssignmentService:
    @staticmethod
    def _active_assignment(query):
        return query.filter(
            Assignment.assignment_status.in_(Assignment.ACTIVE_STATUSES)
        )

    @classmethod
    def _release_resources(cls, assignment):
        worker = assignment.worker
        vehicle = assignment.vehicle
        active_worker = cls._active_assignment(
            Assignment.query.filter(
                Assignment.worker_id == assignment.worker_id,
                Assignment.id != assignment.id,
            )
        ).first()
        if worker and not active_worker and worker.availability_status == "Assigned":
            worker.availability_status = "Available"
            worker.updated_at = datetime.now(timezone.utc)

        active_vehicle = cls._active_assignment(
            Assignment.query.filter(
                Assignment.vehicle_id == assignment.vehicle_id,
                Assignment.id != assignment.id,
            )
        ).first()
        if vehicle and not active_vehicle and vehicle.status == "On Duty":
            vehicle.status = "Available"
            vehicle.assigned_worker_id = None
            vehicle.updated_at = datetime.now(timezone.utc)
        elif (
            vehicle
            and not active_vehicle
            and vehicle.assigned_worker_id == (worker.user_id if worker else None)
        ):
            vehicle.assigned_worker_id = None

    @classmethod
    def _validate_resources(cls, task, worker_id, vehicle_id, exclude_assignment=None):
        worker = WorkerProfile.query.filter_by(id=worker_id).with_for_update().first()
        if not worker or worker.user.role != "worker" or not worker.user.is_active:
            return None, None, "A valid active worker profile is required.", 404
        if worker.availability_status not in {"Available", "Assigned"}:
            return None, None, "Worker is not available for assignment.", 409

        vehicle = Vehicle.query.filter_by(id=vehicle_id).with_for_update().first()
        if not vehicle:
            return None, None, "Vehicle not found.", 404
        held_by_this_assignment = False
        if exclude_assignment is not None:
            held_by_this_assignment = Assignment.query.filter_by(
                id=exclude_assignment,
                vehicle_id=vehicle.id,
            ).filter(
                Assignment.assignment_status.in_(Assignment.ACTIVE_STATUSES)
            ).first() is not None
        if vehicle.status != "Available" and not (
            held_by_this_assignment and vehicle.status == "On Duty"
        ):
            return None, None, "Vehicle is not available for assignment.", 409

        worker_conflict = cls._active_assignment(
            Assignment.query.filter(Assignment.worker_id == worker.id)
        )
        vehicle_conflict = cls._active_assignment(
            Assignment.query.filter(Assignment.vehicle_id == vehicle.id)
        )
        if exclude_assignment is not None:
            worker_conflict = worker_conflict.filter(Assignment.id != exclude_assignment)
            vehicle_conflict = vehicle_conflict.filter(Assignment.id != exclude_assignment)
        if worker_conflict.first():
            return None, None, "Worker already has an active assignment.", 409
        if vehicle_conflict.first():
            return None, None, "Vehicle already has an active assignment.", 409

        quantity = task.estimated_waste_quantity
        if quantity is not None and vehicle.capacity_kg is not None:
            unit = (task.quantity_unit or "kg").strip().lower()
            capacity_unit = (vehicle.capacity_unit or "kg").strip().lower()
            if unit not in {"kg", "kilogram", "kilograms"} or capacity_unit not in {
                "kg",
                "kilogram",
                "kilograms",
            }:
                return None, None, "Vehicle capacity and collection quantity units are incompatible.", 409
            if Decimal(str(vehicle.capacity_kg)) < Decimal(str(quantity)):
                return None, None, "Vehicle capacity is below the estimated collection quantity.", 409
        return worker, vehicle, None, None

    @classmethod
    def list_assignments(cls, status="all", worker_id=None, vehicle_id=None, search=""):
        query = Assignment.query.join(CollectionTask).join(WasteReport)
        if status != "all":
            if status not in Assignment.STATUSES:
                raise ValueError("Invalid assignment status.")
            query = query.filter(Assignment.assignment_status == status)
        if worker_id is not None:
            query = query.filter(Assignment.worker_id == worker_id)
        if vehicle_id is not None:
            query = query.filter(Assignment.vehicle_id == vehicle_id)
        if search:
            pattern = f"%{search.strip()}%"
            query = query.join(WorkerProfile).join(User).filter(
                or_(
                    CollectionTask.task_code.ilike(pattern),
                    WasteReport.report_code.ilike(pattern),
                    User.full_name.ilike(pattern),
                    WorkerProfile.employee_code.ilike(pattern),
                )
            )
        return [
            cls._serialize(item, include_request=True)
            for item in query.order_by(Assignment.assigned_at.desc()).all()
        ]

    @staticmethod
    def _serialize(assignment, include_request=False):
        result = assignment.to_dict(include_request=include_request)
        if include_request and assignment.collection_request:
            result["collection_request"] = CollectionService.serialize(
                assignment.collection_request
            )
        if assignment.evidence:
            result["evidence"] = assignment.evidence.to_dict()
        return result

    @classmethod
    def get_assignment(cls, assignment_id, worker_user_id=None):
        query = Assignment.query.filter_by(id=assignment_id)
        if worker_user_id is not None:
            query = query.join(WorkerProfile).filter(
                WorkerProfile.user_id == worker_user_id
            )
        assignment = query.first()
        return cls._serialize(assignment, include_request=True) if assignment else None

    @classmethod
    def worker_assignments(cls, worker_profile_id, status="all"):
        query = Assignment.query.filter_by(worker_id=worker_profile_id)
        if status != "all":
            if status not in Assignment.STATUSES:
                raise ValueError("Invalid assignment status.")
            query = query.filter(Assignment.assignment_status == status)
        return [
            cls._serialize(item, include_request=True)
            for item in query.order_by(Assignment.assigned_at.desc()).all()
        ]

    @classmethod
    def assign(cls, request_id, admin_id, payload):
        try:
            worker_id = int(payload.get("worker_id"))
            vehicle_id = int(payload.get("vehicle_id"))
        except (TypeError, ValueError):
            return False, "worker_id and vehicle_id must be integers.", 400
        task = CollectionTask.query.filter_by(id=request_id).with_for_update().first()
        if not task:
            return False, "Collection request not found.", 404
        if task.status not in {"Queued", "Scheduled"}:
            return False, "Only pending collection requests can be assigned.", 409
        if cls._active_assignment(
            Assignment.query.filter(Assignment.collection_request_id == task.id)
        ).first():
            return False, "Collection already has an active assignment; use reassignment.", 409
        worker, vehicle, error, status_code = cls._validate_resources(
            task,
            worker_id,
            vehicle_id,
        )
        if error:
            return False, error, status_code

        assignment = Assignment(
            collection_request_id=task.id,
            worker_id=worker.id,
            vehicle_id=vehicle.id,
            assigned_by=admin_id,
            assignment_status="Assigned",
            admin_notes=str(payload.get("admin_notes", "")).strip() or None,
        )
        previous_task_status = task.status
        task.status = "Scheduled"
        task.assigned_by = admin_id
        task.assigned_worker_id = worker.user_id
        task.vehicle_id = vehicle.id
        task.dispatch_notes = assignment.admin_notes
        worker.availability_status = "Assigned"
        vehicle.status = "On Duty"
        vehicle.assigned_worker_id = worker.user_id
        if task.report:
            task.report.status = "Assigned"
        db.session.add(assignment)
        try:
            db.session.flush()
            db.session.add(
                CollectionActivity(
                    collection_request_id=task.id,
                    assignment_id=assignment.id,
                    actor_id=admin_id,
                    action="Assignment created",
                    previous_status=previous_task_status,
                    new_status=task.status,
                )
            )
            db.session.commit()
            try:
                from app.services.notification_service import NotificationService
                NotificationService.create_notification(
                    recipient_user_id=worker.user_id,
                    role="worker",
                    notification_type="assignment_dispatched",
                    title="New Waste Collection Assignment",
                    message=f"Collection task #{task.task_code} has been assigned to you with vehicle {vehicle.registration_number}.",
                    related_entity_type="assignment",
                    related_entity_id=assignment.id,
                    event_key=f"assignment_dispatched_{assignment.id}",
                )
                if task.report and task.report.resident_id:
                    NotificationService.create_notification(
                        recipient_user_id=task.report.resident_id,
                        role="resident",
                        notification_type="collection_scheduled",
                        title="Collection Scheduled",
                        message=f"A collection worker has been dispatched for your report #{task.report.report_code}.",
                        related_entity_type="waste_report",
                        related_entity_id=task.report.id,
                        event_key=f"report_scheduled_{task.report.id}_{assignment.id}",
                    )
            except Exception as notif_err:
                current_app.logger.warning("Assignment notification failed: %s", notif_err)
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Failed to assign collection request %s", request_id)
            return False, "Assignment could not be saved.", 500
        return True, cls._serialize(assignment, include_request=True), 201

    @classmethod
    def reassign(cls, assignment_id, admin_id, payload):
        try:
            worker_id = int(payload.get("worker_id"))
            vehicle_id = int(payload.get("vehicle_id"))
        except (TypeError, ValueError):
            return False, "worker_id and vehicle_id must be integers.", 400
        reason = payload.get("reason")
        if not isinstance(reason, str) or not reason.strip():
            return False, "A reassignment reason is required.", 400
        old = Assignment.query.filter_by(id=assignment_id).with_for_update().first()
        if not old:
            return False, "Assignment not found.", 404
        if old.assignment_status not in {"Assigned", "Accepted"}:
            return False, "Only unstarted assignments can be reassigned.", 409
        task = CollectionTask.query.filter_by(id=old.collection_request_id).with_for_update().first()
        worker, vehicle, error, status_code = cls._validate_resources(
            task,
            worker_id,
            vehicle_id,
            exclude_assignment=old.id,
        )
        if error:
            return False, error, status_code

        previous_task_status = task.status
        old.assignment_status = "Reassigned"
        old.reassignment_reason = reason.strip()
        cls._release_resources(old)
        replacement = Assignment(
            collection_request_id=task.id,
            worker_id=worker.id,
            vehicle_id=vehicle.id,
            assigned_by=admin_id,
            assignment_status="Assigned",
            admin_notes=str(payload.get("admin_notes", "")).strip() or None,
            reassignment_reason=reason.strip(),
        )
        task.status = "Scheduled"
        task.assigned_by = admin_id
        task.assigned_worker_id = worker.user_id
        task.vehicle_id = vehicle.id
        task.dispatch_notes = replacement.admin_notes
        worker.availability_status = "Assigned"
        vehicle.status = "On Duty"
        vehicle.assigned_worker_id = worker.user_id
        db.session.add(replacement)
        try:
            db.session.flush()
            db.session.add_all(
                [
                    CollectionActivity(
                        collection_request_id=task.id,
                        assignment_id=old.id,
                        actor_id=admin_id,
                        action="Assignment reassigned",
                        previous_status=previous_task_status,
                        new_status=task.status,
                        reason=reason.strip(),
                    ),
                    CollectionActivity(
                        collection_request_id=task.id,
                        assignment_id=replacement.id,
                        actor_id=admin_id,
                        action="Replacement assignment created",
                        previous_status=previous_task_status,
                        new_status=task.status,
                        reason=reason.strip(),
                    ),
                ]
            )
            db.session.commit()
            try:
                from app.services.notification_service import NotificationService
                NotificationService.create_notification(
                    recipient_user_id=worker.user_id,
                    role="worker",
                    notification_type="assignment_dispatched",
                    title="New Waste Collection Assignment",
                    message=f"Collection task #{task.task_code} has been reassigned to you with vehicle {vehicle.registration_number}.",
                    related_entity_type="assignment",
                    related_entity_id=replacement.id,
                    event_key=f"assignment_dispatched_{replacement.id}",
                )
                if task.report and task.report.resident_id:
                    NotificationService.create_notification(
                        recipient_user_id=task.report.resident_id,
                        role="resident",
                        notification_type="collection_scheduled",
                        title="Collection Reassigned",
                        message=f"A new collection worker has been dispatched for your report #{task.report.report_code}.",
                        related_entity_type="waste_report",
                        related_entity_id=task.report.id,
                        event_key=f"report_scheduled_{task.report.id}_{replacement.id}",
                    )
            except Exception as notif_err:
                current_app.logger.warning("Reassignment notification failed: %s", notif_err)
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Failed to reassign collection assignment %s", assignment_id)
            return False, "Assignment could not be reassigned.", 500
        return True, cls._serialize(replacement, include_request=True), 201

    @classmethod
    def _worker_transition(cls, assignment_id, worker_profile_id, action, payload=None):
        assignment = Assignment.query.filter_by(
            id=assignment_id,
            worker_id=worker_profile_id,
        ).with_for_update().first()
        if not assignment:
            return False, "Assignment not found.", 404

        transitions = {
            "accept": ("Assigned", "Accepted", "Assignment accepted"),
            "start": ("Accepted", "In Progress", "Collection started"),
            "complete": ("Collected", "Completed", "Collection completed"),
        }
        expected, new_status, event = transitions[action]
        if assignment.assignment_status != expected:
            return False, f"Assignment must be {expected} before it can be {action}ed.", 409
        task = assignment.collection_request
        evidence = CollectionEvidence.query.filter_by(assignment_id=assignment.id).first()
        if action == "complete" and not evidence:
            return False, "Collection evidence must be submitted before completion.", 409

        now = datetime.now(timezone.utc)
        previous_task_status = task.status
        assignment.assignment_status = new_status
        if action == "accept":
            assignment.accepted_at = now
            task.accepted_at = now
            task.status = "Accepted"
        elif action == "start":
            assignment.started_at = now
            task.started_at = now
            task.status = "In Progress"
            task.report.status = "In Progress"
        else:
            assignment.completed_at = now
            task.completed_at = now
            task.status = "Completed"
            if task.report:
                task.report.status = "Resolved"
            cls._release_resources(assignment)
        db.session.add(
            CollectionActivity(
                collection_request_id=task.id,
                assignment_id=assignment.id,
                actor_id=assignment.worker.user_id,
                action=event,
                previous_status=previous_task_status,
                new_status=task.status,
            )
        )
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Failed to %s assignment %s", action, assignment_id)
            labels = {
                "accept": "accepted",
                "start": "started",
                "complete": "completed",
            }
            return False, f"Assignment could not be {labels[action]}.", 500

        if action == "complete" and task.report_id:
            try:
                from app.services.reward_service import RewardService
                RewardService.award_points_for_report(task.report_id)
            except Exception:
                current_app.logger.exception("Reward awarding skipped for completed task %s", task.id)

        try:
            from app.services.notification_service import NotificationService
            if task.report and task.report.resident_id and action in {"start", "complete"}:
                title = "Collection In Progress" if action == "start" else "Waste Collection Completed"
                msg = (
                    f"A collection team has started pickup for your report #{task.report.report_code}."
                    if action == "start"
                    else f"Your waste report #{task.report.report_code} has been collected and resolved."
                )
                NotificationService.create_notification(
                    recipient_user_id=task.report.resident_id,
                    role="resident",
                    notification_type=f"collection_{action}",
                    title=title,
                    message=msg,
                    related_entity_type="waste_report",
                    related_entity_id=task.report.id,
                    event_key=f"report_{action}_{task.report.id}_{assignment.id}",
                )
            if action == "complete":
                NotificationService.notify_admins(
                    notification_type="collection_completed",
                    title="Collection Task Completed",
                    message=f"Task #{task.task_code} completed by {assignment.worker.user.full_name}.",
                    related_entity_type="assignment",
                    related_entity_id=assignment.id,
                    base_event_key=f"assignment_completed_{assignment.id}",
                )
        except Exception as notif_err:
            current_app.logger.warning("Transition notification failed for assignment %s: %s", assignment.id, notif_err)
        return True, cls._serialize(assignment, include_request=True), 200

    @classmethod
    def worker_accept(cls, assignment_id, worker_profile_id):
        return cls._worker_transition(assignment_id, worker_profile_id, "accept")

    @classmethod
    def worker_start(cls, assignment_id, worker_profile_id):
        return cls._worker_transition(assignment_id, worker_profile_id, "start")

    @classmethod
    def worker_complete(cls, assignment_id, worker_profile_id):
        return cls._worker_transition(assignment_id, worker_profile_id, "complete")
