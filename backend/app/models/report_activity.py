from datetime import datetime, timezone

from app.extensions import db


class ReportActivity(db.Model):
    __tablename__ = "report_activities"

    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(
        db.Integer,
        db.ForeignKey("waste_reports.id", ondelete="CASCADE"),
        nullable=False,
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
    new_status = db.Column(db.String(30), nullable=False)
    reason = db.Column(db.Text, nullable=True)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        index=True,
    )

    report = db.relationship(
        "WasteReport",
        backref=db.backref(
            "activity_entries",
            lazy="dynamic",
            cascade="all, delete-orphan",
        ),
    )
    actor = db.relationship("User", foreign_keys=[actor_id])
