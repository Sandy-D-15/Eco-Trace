from datetime import datetime, timezone
from app.extensions import db


class Notification(db.Model):
    """
    Stores system, operational, and transactional notifications for
    residents, workers, and administrators.
    """
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)

    recipient_user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    role = db.Column(
        db.String(30),
        nullable=False,
        index=True,
    )  # "resident", "worker", "admin", "recycler"

    notification_type = db.Column(
        db.String(50),
        nullable=False,
        index=True,
    )  # e.g. "report_submitted", "assignment_dispatched", "reward_credited", "critical_alert"

    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.String(500), nullable=False)

    related_entity_type = db.Column(db.String(40), nullable=True)  # "waste_report", "assignment", "reward_transaction"
    related_entity_id = db.Column(db.Integer, nullable=True)

    is_read = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
        server_default=db.false(),
        index=True,
    )

    delivery_channel = db.Column(
        db.String(30),
        nullable=False,
        default="in_app",
        server_default="in_app",
    )  # "in_app", "socket", "email"

    # Idempotent deduplication key to eliminate repeated notification spam
    event_key = db.Column(
        db.String(140),
        unique=True,
        nullable=True,
        index=True,
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=db.func.current_timestamp(),
        index=True,
    )
    read_at = db.Column(db.DateTime(timezone=True), nullable=True)

    # Relationships
    recipient = db.relationship("User", backref=db.backref("notifications", lazy="dynamic"))

    def to_dict(self):
        return {
            "id": self.id,
            "recipient_user_id": self.recipient_user_id,
            "role": self.role,
            "notification_type": self.notification_type,
            "title": self.title,
            "message": self.message,
            "related_entity_type": self.related_entity_type,
            "related_entity_id": self.related_entity_id,
            "is_read": self.is_read,
            "delivery_channel": self.delivery_channel,
            "event_key": self.event_key,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "read_at": self.read_at.isoformat() if self.read_at else None,
        }

