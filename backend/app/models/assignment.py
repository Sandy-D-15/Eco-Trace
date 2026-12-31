from datetime import datetime, timezone

from app.extensions import db


class Assignment(db.Model):
    __tablename__ = "assignments"

    ACTIVE_STATUSES = {"Assigned", "Accepted", "In Progress", "Collected"}
    STATUSES = ACTIVE_STATUSES | {"Completed", "Cancelled", "Reassigned"}

    id = db.Column(db.Integer, primary_key=True)
    collection_request_id = db.Column(
        db.Integer,
        db.ForeignKey("collection_tasks.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    worker_id = db.Column(
        db.Integer,
        db.ForeignKey("worker_profiles.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    vehicle_id = db.Column(
        db.Integer,
        db.ForeignKey("vehicles.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    assigned_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    assigned_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=db.func.current_timestamp(),
    )
    accepted_at = db.Column(db.DateTime(timezone=True), nullable=True)
    started_at = db.Column(db.DateTime(timezone=True), nullable=True)
    completed_at = db.Column(db.DateTime(timezone=True), nullable=True)
    assignment_status = db.Column(
        db.String(30),
        nullable=False,
        default="Assigned",
        server_default="Assigned",
        index=True,
    )
    admin_notes = db.Column(db.Text, nullable=True)
    reassignment_reason = db.Column(db.Text, nullable=True)

    collection_request = db.relationship(
        "CollectionTask",
        backref=db.backref("assignments", lazy="dynamic"),
    )
    worker = db.relationship("WorkerProfile", backref="assignments")
    vehicle = db.relationship("Vehicle", backref="assignments")
    assigner = db.relationship("User", foreign_keys=[assigned_by])

    def to_dict(self, include_request=False):
        result = {
            "id": self.id,
            "collection_request_id": self.collection_request_id,
            "worker_id": self.worker_id,
            "worker_name": self.worker.user.full_name if self.worker and self.worker.user else None,
            "employee_code": self.worker.employee_code if self.worker else None,
            "vehicle_id": self.vehicle_id,
            "vehicle_registration": self.vehicle.registration_number if self.vehicle else None,
            "assigned_by": self.assigned_by,
            "assigner_name": self.assigner.full_name if self.assigner else None,
            "assigned_at": self.assigned_at.isoformat() if self.assigned_at else None,
            "accepted_at": self.accepted_at.isoformat() if self.accepted_at else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "assignment_status": self.assignment_status,
            "admin_notes": self.admin_notes,
            "reassignment_reason": self.reassignment_reason,
        }
        if include_request and self.collection_request:
            result["collection_request"] = self.collection_request.to_dict(include_report=True)
        return result
