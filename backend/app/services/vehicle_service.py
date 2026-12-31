from datetime import datetime, timezone

from sqlalchemy import or_

from app.extensions import db
from app.models.assignment import Assignment
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.worker_profile import WorkerProfile


class VehicleService:
    """Fleet operations that preserve the existing vehicle table and API fields."""

    VALID_STATUSES = {
        "Available",
        "Assigned",
        "On Route",
        "Idle",
        "Under Maintenance",
        "Offline",
        "On Duty",
        "Inactive",
    }
    VALID_TYPES = {
        "Mini Truck",
        "Garbage Truck",
        "Compactor Truck",
        "Electric Waste Vehicle",
        "Collection Van",
        "Truck",
        "Pickup",
        "Auto",
        "Van",
        "Compactor",
    }
    VALID_FUEL_TYPES = {"Diesel", "Petrol", "CNG", "Electric", "Hybrid", "Other"}

    @staticmethod
    def _serialize(vehicle):
        data = vehicle.to_dict()
        profile = WorkerProfile.query.filter_by(
            user_id=vehicle.assigned_worker_id
        ).first()
        data["capacity_unit"] = vehicle.capacity_unit
        data["fuel_type"] = vehicle.fuel_type
        data["assigned_worker_profile_id"] = profile.id if profile else None
        return data

    @classmethod
    def create_vehicle(cls, data, admin_id=None):
        registration = str(data.get("registration_number", "")).strip().upper()
        vehicle_type = data.get("vehicle_type", "Garbage Truck")
        if not registration or len(registration) > 30:
            return False, "A registration number of at most 30 characters is required.", 400
        if vehicle_type not in cls.VALID_TYPES:
            return False, "Invalid vehicle type.", 400
        if Vehicle.query.filter_by(registration_number=registration).first():
            return False, "A vehicle with this registration already exists.", 409

        capacity = data.get("capacity_kg")
        try:
            capacity = float(capacity) if capacity not in (None, "") else None
        except (TypeError, ValueError):
            return False, "Vehicle capacity must be a positive number.", 400
        if capacity is not None and capacity <= 0:
            return False, "Vehicle capacity must be a positive number.", 400
        unit = str(data.get("capacity_unit", "kg")).strip()
        fuel = data.get("fuel_type")
        if not unit or len(unit) > 20:
            return False, "Capacity unit is required and must be at most 20 characters.", 400
        if fuel and fuel not in cls.VALID_FUEL_TYPES:
            return False, "Invalid fuel type.", 400

        vehicle = Vehicle(
            registration_number=registration,
            vehicle_type=vehicle_type,
            capacity_kg=capacity,
            capacity_unit=unit,
            fuel_type=fuel,
            status="Available",
            notes=str(data.get("notes", "")).strip() or None,
        )
        db.session.add(vehicle)
        db.session.commit()
        return True, cls._serialize(vehicle), 201

    @classmethod
    def list_vehicles(
        cls,
        status_filter="all",
        page=1,
        per_page=20,
        vehicle_type="all",
        search="",
    ):
        query = Vehicle.query
        if status_filter and status_filter != "all":
            if status_filter not in cls.VALID_STATUSES:
                raise ValueError("Invalid vehicle status.")
            query = query.filter(Vehicle.status == status_filter)
        if vehicle_type and vehicle_type != "all":
            if vehicle_type not in cls.VALID_TYPES:
                raise ValueError("Invalid vehicle type.")
            query = query.filter(Vehicle.vehicle_type == vehicle_type)
        if search:
            query = query.filter(
                Vehicle.registration_number.ilike(f"%{search.strip()}%")
            )
        pagination = query.order_by(Vehicle.registration_number).paginate(
            page=page,
            per_page=per_page,
            error_out=False,
        )
        return {
            "vehicles": [cls._serialize(vehicle) for vehicle in pagination.items],
            "total": pagination.total,
            "page": pagination.page,
            "per_page": pagination.per_page,
            "pages": pagination.pages,
        }

    @classmethod
    def get_vehicle(cls, vehicle_id):
        vehicle = db.session.get(Vehicle, vehicle_id)
        if not vehicle:
            return None, "Vehicle not found.", 404
        return cls._serialize(vehicle), None, 200

    @classmethod
    def update_vehicle(cls, vehicle_id, data):
        vehicle = db.session.get(Vehicle, vehicle_id)
        if not vehicle:
            return False, "Vehicle not found.", 404
        if "registration_number" in data:
            registration = str(data["registration_number"]).strip().upper()
            duplicate = Vehicle.query.filter(
                Vehicle.registration_number == registration,
                Vehicle.id != vehicle.id,
            ).first()
            if not registration or len(registration) > 30 or duplicate:
                return False, "Registration number is invalid or already registered.", 409
            vehicle.registration_number = registration
        if "vehicle_type" in data:
            if data["vehicle_type"] not in cls.VALID_TYPES:
                return False, "Invalid vehicle type.", 400
            vehicle.vehicle_type = data["vehicle_type"]
        if "capacity_kg" in data:
            try:
                capacity = float(data["capacity_kg"]) if data["capacity_kg"] not in (None, "") else None
            except (TypeError, ValueError):
                return False, "Vehicle capacity must be a positive number.", 400
            if capacity is not None and capacity <= 0:
                return False, "Vehicle capacity must be a positive number.", 400
            vehicle.capacity_kg = capacity
        if "capacity_unit" in data:
            unit = str(data["capacity_unit"]).strip()
            if not unit or len(unit) > 20:
                return False, "Capacity unit is required and must be at most 20 characters.", 400
            vehicle.capacity_unit = unit
        if "fuel_type" in data:
            fuel = data["fuel_type"]
            if fuel and fuel not in cls.VALID_FUEL_TYPES:
                return False, "Invalid fuel type.", 400
            vehicle.fuel_type = fuel
        if "notes" in data:
            vehicle.notes = str(data["notes"] or "").strip() or None
        if "assigned_worker_id" in data:
            worker_id = data["assigned_worker_id"]
            if worker_id is None:
                if Assignment.query.filter(
                    Assignment.vehicle_id == vehicle.id,
                    Assignment.assignment_status.in_(Assignment.ACTIVE_STATUSES),
                ).first():
                    return False, "Vehicle has an active assignment.", 409
                vehicle.assigned_worker_id = None
            else:
                try:
                    worker_id = int(worker_id)
                except (TypeError, ValueError):
                    return False, "assigned_worker_id must reference a worker.", 400
                profile = db.session.get(WorkerProfile, worker_id)
                user = profile.user if profile else db.session.get(User, worker_id)
                if not user or user.role != "worker" or not user.is_active:
                    return False, "assigned_worker_id must reference an active worker.", 400
                vehicle.assigned_worker_id = user.id
        vehicle.updated_at = datetime.now(timezone.utc)
        db.session.commit()
        return True, cls._serialize(vehicle), 200

    @classmethod
    def update_status(cls, vehicle_id, status):
        vehicle = db.session.get(Vehicle, vehicle_id)
        if not vehicle:
            return False, "Vehicle not found.", 404
        if status not in cls.VALID_STATUSES:
            return False, "Invalid vehicle status.", 400
        active = Assignment.query.filter(
            Assignment.vehicle_id == vehicle.id,
            Assignment.assignment_status.in_(Assignment.ACTIVE_STATUSES),
        ).first()
        if active and status in {"Under Maintenance", "Offline", "Idle", "Available", "Inactive"}:
            return False, "Vehicle has an active assignment and cannot change to that status.", 409
        vehicle.status = status
        vehicle.updated_at = datetime.now(timezone.utc)
        db.session.commit()
        return True, cls._serialize(vehicle), 200

    @classmethod
    def delete_vehicle(cls, vehicle_id):
        """Compatibility method: safely deactivate, never physically delete."""
        vehicle = db.session.get(Vehicle, vehicle_id)
        if not vehicle:
            return False, "Vehicle not found.", 404
        if Assignment.query.filter(
            Assignment.vehicle_id == vehicle.id,
            Assignment.assignment_status.in_(Assignment.ACTIVE_STATUSES),
        ).first():
            return False, "Cannot deactivate a vehicle with active assignments.", 409
        vehicle.status = "Offline"
        vehicle.assigned_worker_id = None
        vehicle.updated_at = datetime.now(timezone.utc)
        db.session.commit()
        return True, cls._serialize(vehicle), 200

    @classmethod
    def list_available_workers(cls):
        profiles = WorkerProfile.query.join(WorkerProfile.user).filter(
            User.role == "worker",
            User.is_active.is_(True),
            WorkerProfile.availability_status == "Available",
        ).all()
        return [
            {
                **profile.to_dict(),
                "is_available": not Assignment.query.filter(
                    Assignment.worker_id == profile.id,
                    Assignment.assignment_status.in_(Assignment.ACTIVE_STATUSES),
                ).first(),
            }
            for profile in profiles
        ]
