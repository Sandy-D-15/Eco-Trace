from datetime import datetime, timezone

from app.extensions import db


class CollectionActivity(db.Model):
    __tablename__ = "collection_activities"

    id = db.Column(db.Integer, primary_key=True)
    collection_request_id = db.Column(
        db.Integer,
        db.ForeignKey("collection_tasks.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    assignment_id = db.Column(
        db.Integer,
        db.ForeignKey("assignments.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    actor_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    action = db.Column(db.String(40), nullable=False, index=True)
    previous_status = db.Column(db.String(30), nullable=True)
    new_status = db.Column(db.String(30), nullable=True)
    reason = db.Column(db.Text, nullable=True)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=db.func.current_timestamp(),
        index=True,
    )

    collection_request = db.relationship("CollectionTask")
    assignment = db.relationship("Assignment")
    actor = db.relationship("User", foreign_keys=[actor_id])
