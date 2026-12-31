from datetime import datetime, timezone

from app.extensions import db


class CollectionEvidence(db.Model):
    __tablename__ = "collection_evidence"

    id = db.Column(db.Integer, primary_key=True)
    assignment_id = db.Column(
        db.Integer,
        db.ForeignKey("assignments.id", ondelete="RESTRICT"),
        nullable=False,
        unique=True,
    )
    before_image_path = db.Column(db.String(512), nullable=False)
    after_image_path = db.Column(db.String(512), nullable=False)
    collected_quantity = db.Column(db.Numeric(10, 2), nullable=False)
    quantity_unit = db.Column(db.String(20), nullable=False)
    notes = db.Column(db.Text, nullable=True)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    submitted_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=db.func.current_timestamp(),
        index=True,
    )
    verified_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    verification_status = db.Column(
        db.String(20),
        nullable=False,
        default="Pending",
        server_default="Pending",
        index=True,
    )
    verification_reason = db.Column(db.Text, nullable=True)

    assignment = db.relationship(
        "Assignment",
        backref=db.backref("evidence", uselist=False),
    )
    verifier = db.relationship("User", foreign_keys=[verified_by])

    def to_dict(self):
        return {
            "id": self.id,
            "assignment_id": self.assignment_id,
            "before_image_path": self.before_image_path,
            "after_image_path": self.after_image_path,
            "collected_quantity": float(self.collected_quantity),
            "quantity_unit": self.quantity_unit,
            "notes": self.notes,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "submitted_at": self.submitted_at.isoformat() if self.submitted_at else None,
            "verified_by": self.verified_by,
            "verifier_name": self.verifier.full_name if self.verifier else None,
            "verification_status": self.verification_status,
            "verification_reason": self.verification_reason,
        }
