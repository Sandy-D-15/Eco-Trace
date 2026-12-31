from datetime import datetime, timezone
import random
import string
from app.extensions import db


def generate_task_code():
    """Generates a human-readable unique code like TASK-20261102-A3B9."""
    date_str = datetime.now(timezone.utc).strftime("%Y%m%d")
    suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"TASK-{date_str}-{suffix}"


class CollectionTask(db.Model):
    """
    Represents a collection dispatch task assigned to a worker and vehicle.
    Links one waste report to a worker+vehicle dispatch.
    """
    __tablename__ = "collection_tasks"

    id = db.Column(db.Integer, primary_key=True)
    task_code = db.Column(
        db.String(30),
        unique=True,
        nullable=False,
        index=True,
        default=generate_task_code
    )

    # The waste report this task is dispatched for
    report_id = db.Column(
        db.Integer,
        db.ForeignKey("waste_reports.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    estimated_waste_quantity = db.Column(db.Numeric(10, 2), nullable=True)
    quantity_unit = db.Column(db.String(20), nullable=True)
    priority = db.Column(
        db.String(20),
        nullable=False,
        default="Normal",
        server_default="Normal",
    )

    # Admin who created the dispatch
    assigned_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    created_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Worker assigned to this task
    assigned_worker_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    # Vehicle dispatched
    vehicle_id = db.Column(
        db.Integer,
        db.ForeignKey("vehicles.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    # Task lifecycle status
    # Queued → Scheduled → Accepted → In Progress → Collected → Completed | Cancelled
    status = db.Column(db.String(30), nullable=False, default="Queued", index=True)

    # Admin notes on the task
    dispatch_notes = db.Column(db.Text, nullable=True)

    # Worker response
    worker_notes = db.Column(db.Text, nullable=True)

    # Evidence upload after collection
    evidence_photo_path = db.Column(db.String(512), nullable=True)

    # Timestamps for key lifecycle transitions
    scheduled_at = db.Column(db.DateTime(timezone=True), nullable=True)
    accepted_at = db.Column(db.DateTime(timezone=True), nullable=True)
    started_at = db.Column(db.DateTime(timezone=True), nullable=True)
    collected_at = db.Column(db.DateTime(timezone=True), nullable=True)
    completed_at = db.Column(db.DateTime(timezone=True), nullable=True)
    cancelled_at = db.Column(db.DateTime(timezone=True), nullable=True)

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
    report = db.relationship(
        "WasteReport",
        backref=db.backref("collection_tasks", lazy="dynamic")
    )
    dispatcher = db.relationship(
        "User",
        foreign_keys=[assigned_by],
        backref=db.backref("dispatched_tasks", lazy="dynamic")
    )
    creator = db.relationship("User", foreign_keys=[created_by])
    worker = db.relationship(
        "User",
        foreign_keys=[assigned_worker_id],
        backref=db.backref("assigned_tasks", lazy="dynamic")
    )
    vehicle = db.relationship(
        "Vehicle",
        backref=db.backref("collection_tasks", lazy="dynamic")
    )

    def to_dict(self, include_report=False):
        data = {
            "id": self.id,
            "task_code": self.task_code,
            "report_id": self.report_id,
            "assigned_by": self.assigned_by,
            "dispatcher_name": self.dispatcher.full_name if self.dispatcher else None,
            "assigned_worker_id": self.assigned_worker_id,
            "worker_name": self.worker.full_name if self.worker else None,
            "vehicle_id": self.vehicle_id,
            "vehicle_reg": self.vehicle.registration_number if self.vehicle else None,
            "vehicle_type": self.vehicle.vehicle_type if self.vehicle else None,
            "status": self.status,
            "dispatch_notes": self.dispatch_notes,
            "worker_notes": self.worker_notes,
            "evidence_photo_path": self.evidence_photo_path,
            "scheduled_at": self.scheduled_at.isoformat() if self.scheduled_at else None,
            "accepted_at": self.accepted_at.isoformat() if self.accepted_at else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "collected_at": self.collected_at.isoformat() if self.collected_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "cancelled_at": self.cancelled_at.isoformat() if self.cancelled_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_report and self.report:
            data["report"] = {
                "report_code": self.report.report_code,
                "title": self.report.title,
                "waste_category": self.report.waste_category,
                "priority": self.report.priority,
                "status": self.report.status,
                "latitude": self.report.latitude,
                "longitude": self.report.longitude,
                "address": self.report.address,
                "resident_name": self.report.resident.full_name if self.report.resident else None,
            }
        return data
