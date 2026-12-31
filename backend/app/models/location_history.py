from datetime import datetime, timezone
from app.extensions import db


class LocationHistory(db.Model):
    """
    Stores historical GPS breadcrumbs from workers and collection vehicles
    for operational monitoring, trajectory visualization, and route verification.
    """
    __tablename__ = "location_history"

    id = db.Column(db.Integer, primary_key=True)

    # Associated vehicle (optional if worker is on foot / pre-dispatch)
    vehicle_id = db.Column(
        db.Integer,
        db.ForeignKey("vehicles.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Worker reporting the coordinates
    worker_id = db.Column(
        db.Integer,
        db.ForeignKey("worker_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Specific assignment context (optional)
    assignment_id = db.Column(
        db.Integer,
        db.ForeignKey("assignments.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Geographic coordinates
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)

    # Sensor metrics
    accuracy = db.Column(db.Float, nullable=True)  # in meters
    speed = db.Column(db.Float, nullable=True)     # in meters/sec or km/h
    heading = db.Column(db.Float, nullable=True)   # in degrees (0 - 360)

    # Timestamp recorded
    recorded_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=db.func.current_timestamp(),
        index=True,
    )

    # Relationships
    vehicle = db.relationship("Vehicle", backref=db.backref("location_history", lazy="dynamic"))
    worker = db.relationship("WorkerProfile", backref=db.backref("location_history", lazy="dynamic"))
    assignment = db.relationship("Assignment", backref=db.backref("location_history", lazy="dynamic"))

    def to_dict(self):
        return {
            "id": self.id,
            "vehicle_id": self.vehicle_id,
            "vehicle_registration": self.vehicle.registration_number if self.vehicle else None,
            "worker_id": self.worker_id,
            "worker_name": self.worker.user.full_name if self.worker and self.worker.user else None,
            "employee_code": self.worker.employee_code if self.worker else None,
            "assignment_id": self.assignment_id,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "accuracy": self.accuracy,
            "speed": self.speed,
            "heading": self.heading,
            "recorded_at": self.recorded_at.isoformat() if self.recorded_at else None,
        }

