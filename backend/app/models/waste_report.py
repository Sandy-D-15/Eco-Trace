from datetime import datetime, timezone
import random
import string
from app.extensions import db

def generate_report_code():
    """Generates a human-readable unique code like RPT-20261102-7K2X."""
    date_str = datetime.now(timezone.utc).strftime("%Y%m%d")
    random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"RPT-{date_str}-{random_suffix}"

class WasteReport(db.Model):
    __tablename__ = "waste_reports"

    id = db.Column(db.Integer, primary_key=True)
    report_code = db.Column(db.String(30), unique=True, nullable=False, index=True, default=generate_report_code)
    resident_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    waste_category = db.Column(db.String(50), nullable=False, index=True)
    
    ai_predicted_category = db.Column(db.String(50), nullable=True)
    ai_confidence = db.Column(db.Float, nullable=True)
    
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    address = db.Column(db.String(255), nullable=True)
    
    priority = db.Column(db.String(20), nullable=False, default="medium")
    status = db.Column(db.String(30), nullable=False, default="Pending", index=True)
    reviewed_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    reviewed_at = db.Column(db.DateTime(timezone=True), nullable=True)
    rejection_reason = db.Column(db.Text, nullable=True)
    
    # Duplicate detection fields
    duplicate_status = db.Column(db.String(40), nullable=True, default=None, index=True)
    possible_duplicate_of = db.Column(db.Integer, db.ForeignKey("waste_reports.id", ondelete="SET NULL"), nullable=True)
    duplicate_checked_at = db.Column(db.DateTime(timezone=True), nullable=True)
    
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    resident = db.relationship(
        "User",
        foreign_keys=[resident_id],
        backref=db.backref("waste_reports", lazy="dynamic", cascade="all, delete-orphan"),
    )
    media = db.relationship("WasteMedia", backref="report", cascade="all, delete-orphan", lazy="joined")
    prediction = db.relationship("AIPrediction", uselist=False, backref="report", cascade="all, delete-orphan", lazy="joined")
    parent_duplicate_report = db.relationship("WasteReport", remote_side=[id], backref="child_duplicates")
    reviewer = db.relationship("User", foreign_keys=[reviewed_by])

    def to_dict(self):
        return {
            "id": self.id,
            "report_code": self.report_code,
            "resident_id": self.resident_id,
            "resident_name": self.resident.full_name if self.resident else None,
            "title": self.title,
            "description": self.description,
            "waste_category": self.waste_category,
            "ai_predicted_category": self.ai_predicted_category,
            "ai_confidence": round(self.ai_confidence, 4) if self.ai_confidence is not None else None,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "address": self.address,
            "priority": self.priority,
            "status": self.status,
            "reviewed_at": self.reviewed_at.isoformat() if self.reviewed_at else None,
            "rejection_reason": self.rejection_reason,
            "duplicate_status": self.duplicate_status,
            "possible_duplicate_of": self.possible_duplicate_of,
            "duplicate_checked_at": self.duplicate_checked_at.isoformat() if self.duplicate_checked_at else None,
            "media": [m.to_dict() for m in self.media] if self.media else [],
            "ai_prediction": self.prediction.to_dict() if self.prediction else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
