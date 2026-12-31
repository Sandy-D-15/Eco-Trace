from datetime import datetime, timezone

from app.extensions import db


class WorkerProfile(db.Model):
    __tablename__ = "worker_profiles"

    AVAILABILITY_STATUSES = {
        "Available",
        "Assigned",
        "On Duty",
        "On Leave",
        "Inactive",
    }

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        unique=True,
    )
    employee_code = db.Column(db.String(30), nullable=False, unique=True)
    department = db.Column(db.String(100), nullable=True)
    designation = db.Column(db.String(100), nullable=True)
    joining_date = db.Column(db.Date, nullable=True)
    availability_status = db.Column(
        db.String(20),
        nullable=False,
        default="Available",
        server_default="Available",
        index=True,
    )
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=db.func.current_timestamp(),
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        server_default=db.func.current_timestamp(),
    )

    user = db.relationship(
        "User",
        foreign_keys=[user_id],
        backref=db.backref("worker_profile", uselist=False),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "employee_code": self.employee_code,
            "department": self.department,
            "designation": self.designation,
            "joining_date": self.joining_date.isoformat() if self.joining_date else None,
            "availability_status": self.availability_status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "user": self.user.to_dict() if self.user else None,
        }
