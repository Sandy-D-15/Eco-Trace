from datetime import datetime, timezone
from app.extensions import db


class Vehicle(db.Model):
    """Represents a registered waste collection vehicle in the EcoTrace fleet."""
    __tablename__ = "vehicles"

    id = db.Column(db.Integer, primary_key=True)

    registration_number = db.Column(db.String(30), unique=True, nullable=False, index=True)
    vehicle_type = db.Column(db.String(50), nullable=False, default="Truck")  # Truck, Pickup, Auto, Van
    capacity_kg = db.Column(db.Float, nullable=True)
    capacity_unit = db.Column(db.String(20), nullable=False, default="kg", server_default="kg")
    fuel_type = db.Column(db.String(30), nullable=True)

    # Assignment state
    status = db.Column(db.String(30), nullable=False, default="Available", index=True)
    # Available | On Duty | Under Maintenance | Inactive

    # Current driver / worker assigned to this vehicle (soft link)
    assigned_worker_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    # Live GPS — updated periodically by worker app / SocketIO
    current_latitude = db.Column(db.Float, nullable=True)
    current_longitude = db.Column(db.Float, nullable=True)
    last_location_update = db.Column(db.DateTime(timezone=True), nullable=True)

    notes = db.Column(db.Text, nullable=True)

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    assigned_worker = db.relationship(
        "User",
        foreign_keys=[assigned_worker_id],
        backref=db.backref("assigned_vehicle", uselist=False)
    )

    def to_dict(self):
        return {
            "id": self.id,
            "registration_number": self.registration_number,
            "vehicle_type": self.vehicle_type,
            "capacity_kg": self.capacity_kg,
            "status": self.status,
            "assigned_worker_id": self.assigned_worker_id,
            "assigned_worker_name": self.assigned_worker.full_name if self.assigned_worker else None,
            "current_latitude": self.current_latitude,
            "current_longitude": self.current_longitude,
            "last_location_update": (
                self.last_location_update.isoformat()
                if self.last_location_update else None
            ),
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
