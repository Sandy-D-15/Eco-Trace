from datetime import datetime, timedelta, timezone
import math
from flask import current_app
from app.extensions import db, socketio
from app.models.assignment import Assignment
from app.models.location_history import LocationHistory
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.worker_profile import WorkerProfile


class TrackingService:
    """
    Coordinates live worker GPS ingestion, vehicle location state updates,
    database location history recording, and real-time Socket.IO broadcasting.
    """

    @staticmethod
    def record_location(worker_user_id, worker_profile_id, data):
        if not isinstance(data, dict):
            return False, "Payload must be a JSON object.", 400

        # Validate coordinates
        raw_lat = data.get("latitude")
        raw_lon = data.get("longitude")

        if raw_lat is None or raw_lon is None:
            return False, "latitude and longitude are required.", 400

        try:
            latitude = float(raw_lat)
            longitude = float(raw_lon)
        except (ValueError, TypeError):
            return False, "latitude and longitude must be valid floating-point numbers.", 400

        if not (-90.0 <= latitude <= 90.0):
            return False, "latitude must be between -90.0 and 90.0 degrees.", 400

        if not (-180.0 <= longitude <= 180.0):
            return False, "longitude must be between -180.0 and 180.0 degrees.", 400

        # Optional sensor metrics
        accuracy = None
        if data.get("accuracy") is not None:
            try:
                accuracy = float(data["accuracy"])
                if not math.isfinite(accuracy) or accuracy < 0:
                    return False, "accuracy must be a finite non-negative number.", 400
            except (ValueError, TypeError):
                return False, "accuracy must be a number.", 400

        speed = None
        if data.get("speed") is not None:
            try:
                speed = float(data["speed"])
                if not math.isfinite(speed) or speed < 0:
                    return False, "speed must be a finite non-negative number.", 400
            except (ValueError, TypeError):
                return False, "speed must be a number.", 400

        heading = None
        if data.get("heading") is not None:
            try:
                heading = float(data["heading"])
                if not math.isfinite(heading) or not (0.0 <= heading <= 360.0):
                    return False, "heading must be between 0.0 and 360.0 degrees.", 400
            except (ValueError, TypeError):
                return False, "heading must be a number.", 400

        now = datetime.now(timezone.utc)
        worker_user = db.session.get(User, worker_user_id)
        worker_profile = db.session.get(WorkerProfile, worker_profile_id)

        # Assignment validation if provided
        assignment = None
        raw_assignment_id = data.get("assignment_id")
        if raw_assignment_id is not None:
            try:
                assignment_id = int(raw_assignment_id)
            except (ValueError, TypeError):
                return False, "assignment_id must be an integer.", 400
            assignment = db.session.get(Assignment, assignment_id)
            if not assignment or assignment.worker_id != worker_profile_id:
                return False, "Specified assignment was not found for this worker.", 404
        else:
            # Check for currently active assignment
            assignment = (
                Assignment.query.filter(
                    Assignment.worker_id == worker_profile_id,
                    Assignment.assignment_status.in_(["Assigned", "Accepted", "In Progress", "Collected"])
                )
                .order_by(Assignment.id.desc())
                .first()
            )

        # Vehicle determination & ownership verification
        vehicle = None
        raw_vehicle_id = data.get("vehicle_id")
        if raw_vehicle_id is not None:
            if isinstance(raw_vehicle_id, bool):
                return False, "vehicle_id must be an integer.", 400
            try:
                vehicle_id = int(raw_vehicle_id)
            except (ValueError, TypeError):
                return False, "vehicle_id must be an integer.", 400
            vehicle = db.session.get(Vehicle, vehicle_id)
            if not vehicle:
                return False, "Specified vehicle was not found.", 404
            has_assignment_for_vehicle = (
                assignment is not None and assignment.vehicle_id == vehicle.id
            ) or (
                Assignment.query.filter(
                    Assignment.worker_id == worker_profile_id,
                    Assignment.vehicle_id == vehicle.id,
                    Assignment.assignment_status.in_(["Assigned", "Accepted", "In Progress", "Collected"]),
                ).first()
                is not None
            )
            if vehicle.assigned_worker_id != worker_user_id and not has_assignment_for_vehicle:
                return False, "Forbidden: specified vehicle is not assigned to this worker.", 403
        elif assignment and assignment.vehicle_id:
            vehicle = db.session.get(Vehicle, assignment.vehicle_id)
        else:
            vehicle = Vehicle.query.filter_by(assigned_worker_id=worker_user_id).first()

        # Update Vehicle live state if vehicle resolved
        if vehicle:
            vehicle.current_latitude = latitude
            vehicle.current_longitude = longitude
            vehicle.last_location_update = now
            if vehicle.status == "Available":
                vehicle.status = "On Duty"

        # Record LocationHistory (with 3-second write throttle per worker for retention control)
        last_entry = (
            LocationHistory.query.filter_by(worker_id=worker_profile_id)
            .order_by(LocationHistory.id.desc())
            .first()
        )

        should_write_history = True
        if last_entry and last_entry.recorded_at:
            rec_time = last_entry.recorded_at
            if rec_time.tzinfo is None:
                rec_time = rec_time.replace(tzinfo=timezone.utc)
            delta = (now - rec_time).total_seconds()
            if delta < 3.0:
                should_write_history = False

        if should_write_history:
            history_record = LocationHistory(
                vehicle_id=vehicle.id if vehicle else None,
                worker_id=worker_profile_id,
                assignment_id=assignment.id if assignment else None,
                latitude=latitude,
                longitude=longitude,
                accuracy=accuracy,
                speed=speed,
                heading=heading,
                recorded_at=now,
            )
            db.session.add(history_record)

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Failed to persist location update for worker %s", worker_profile_id)
            return False, "Location update could not be saved.", 500

        # Prepare broadcast payload
        payload = {
            "vehicle_id": vehicle.id if vehicle else None,
            "vehicle_registration": vehicle.registration_number if vehicle else None,
            "vehicle_type": vehicle.vehicle_type if vehicle else None,
            "worker_id": worker_profile_id,
            "worker_name": worker_user.full_name if worker_user else None,
            "employee_code": worker_profile.employee_code if worker_profile else None,
            "assignment_id": assignment.id if assignment else None,
            "task_code": assignment.collection_request.task_code if assignment and assignment.collection_request else None,
            "latitude": latitude,
            "longitude": longitude,
            "accuracy": accuracy,
            "speed": speed,
            "heading": heading,
            "timestamp": now.isoformat(),
            "status": vehicle.status if vehicle else "On Duty",
        }

        # Real-time Socket.IO emission to admin fleet room
        try:
            socketio.emit("vehicle_location_update", payload, to="admin_fleet")
            socketio.emit("fleet_location_changed", payload, to="admin_fleet")
        except Exception:
            # Socket emit failures shouldn't fail HTTP API
            pass

        return True, payload, 200

    @staticmethod
    def get_live_fleet():
        vehicles = Vehicle.query.all()
        now = datetime.now(timezone.utc)
        results = []

        for v in vehicles:
            is_stale = False
            last_seen_seconds = None
            if v.last_location_update:
                last_update = v.last_location_update
                if last_update.tzinfo is None:
                    last_update = last_update.replace(tzinfo=timezone.utc)
                diff = (now - last_update).total_seconds()
                last_seen_seconds = round(diff, 1)
                if diff > 600:  # 10 minutes stale threshold
                    is_stale = True
            else:
                is_stale = True

            # Active assignment for this vehicle
            active_assignment = (
                Assignment.query.filter(
                    Assignment.vehicle_id == v.id,
                    Assignment.assignment_status.in_(["Assigned", "Accepted", "In Progress", "Collected"])
                )
                .order_by(Assignment.id.desc())
                .first()
            )

            worker_info = None
            if v.assigned_worker:
                worker_info = {
                    "user_id": v.assigned_worker.id,
                    "full_name": v.assigned_worker.full_name,
                    "email": v.assigned_worker.email,
                    "employee_code": (
                        v.assigned_worker.worker_profile.employee_code
                        if v.assigned_worker.worker_profile
                        else None
                    ),
                }

            results.append({
                "id": v.id,
                "registration_number": v.registration_number,
                "vehicle_type": v.vehicle_type,
                "capacity_kg": v.capacity_kg,
                "status": v.status,
                "current_latitude": v.current_latitude,
                "current_longitude": v.current_longitude,
                "last_location_update": v.last_location_update.isoformat() if v.last_location_update else None,
                "last_seen_seconds": last_seen_seconds,
                "is_stale": is_stale,
                "assigned_worker": worker_info,
                "active_assignment": {
                    "id": active_assignment.id,
                    "status": active_assignment.assignment_status,
                    "task_code": active_assignment.collection_request.task_code if active_assignment.collection_request else None,
                    "report_title": active_assignment.collection_request.report.title if active_assignment.collection_request and active_assignment.collection_request.report else None,
                    "address": active_assignment.collection_request.report.address if active_assignment.collection_request and active_assignment.collection_request.report else None,
                } if active_assignment else None,
            })

        return results

    @staticmethod
    def get_location_history(vehicle_id=None, worker_id=None, assignment_id=None, date_str=None, limit=200):
        query = LocationHistory.query

        if vehicle_id:
            query = query.filter(LocationHistory.vehicle_id == vehicle_id)
        if worker_id:
            query = query.filter(LocationHistory.worker_id == worker_id)
        if assignment_id:
            query = query.filter(LocationHistory.assignment_id == assignment_id)

        if date_str:
            try:
                target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                query = query.filter(db.func.date(LocationHistory.recorded_at) == target_date)
            except ValueError:
                pass

        query = query.order_by(LocationHistory.recorded_at.asc())

        if limit and limit > 0:
            query = query.limit(min(limit, 1000))

        records = query.all()
        return [r.to_dict() for r in records]
