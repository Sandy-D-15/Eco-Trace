from datetime import datetime, timezone
from app.extensions import db

class DuplicateReportMatch(db.Model):
    __tablename__ = "duplicate_report_matches"

    id = db.Column(db.Integer, primary_key=True)
    source_report_id = db.Column(db.Integer, db.ForeignKey("waste_reports.id", ondelete="CASCADE"), nullable=False, index=True)
    matched_report_id = db.Column(db.Integer, db.ForeignKey("waste_reports.id", ondelete="CASCADE"), nullable=False, index=True)
    pair_key = db.Column(db.String(50), nullable=True)
    
    # Component scores (0.0 to 1.0)
    text_similarity = db.Column(db.Float, nullable=False, default=0.0)
    geo_similarity = db.Column(db.Float, nullable=False, default=0.0)
    category_similarity = db.Column(db.Float, nullable=False, default=0.0)
    time_similarity = db.Column(db.Float, nullable=False, default=0.0)
    
    # Distance in meters
    distance_meters = db.Column(db.Float, nullable=True)
    
    # Weighted composite score (0.0 to 100.0)
    overall_score = db.Column(db.Float, nullable=False, index=True)
    
    # Review workflow: 'Pending Review', 'Confirmed Duplicate', 'Not Duplicate', 'Resolved'
    review_status = db.Column(db.String(40), nullable=False, default="Pending Review", index=True)
    
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    reviewed_at = db.Column(db.DateTime(timezone=True), nullable=True)
    reviewed_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    # Relationships
    source_report = db.relationship("WasteReport", foreign_keys=[source_report_id], backref=db.backref("duplicate_matches_as_source", cascade="all, delete-orphan", lazy="dynamic"))
    matched_report = db.relationship("WasteReport", foreign_keys=[matched_report_id], backref=db.backref("duplicate_matches_as_target", cascade="all, delete-orphan", lazy="dynamic"))
    reviewer = db.relationship("User", foreign_keys=[reviewed_by])

    __table_args__ = (
        db.UniqueConstraint("source_report_id", "matched_report_id", name="uq_report_duplicate_pair"),
        db.UniqueConstraint("pair_key", name="uq_duplicate_report_pair_key"),
    )

    def to_dict(self, include_reports=True):
        data = {
            "id": self.id,
            "source_report_id": self.source_report_id,
            "matched_report_id": self.matched_report_id,
            "text_similarity": round(self.text_similarity, 4),
            "geo_similarity": round(self.geo_similarity, 4),
            "category_similarity": round(self.category_similarity, 4),
            "time_similarity": round(self.time_similarity, 4),
            "distance_meters": round(self.distance_meters, 1) if self.distance_meters is not None else None,
            "overall_score": round(self.overall_score, 1),
            "review_status": self.review_status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "reviewed_at": self.reviewed_at.isoformat() if self.reviewed_at else None,
            "reviewed_by": self.reviewed_by,
            "reviewer_name": self.reviewer.full_name if self.reviewer else None
        }

        if include_reports:
            data["source_report"] = self.source_report.to_dict() if self.source_report else None
            data["matched_report"] = self.matched_report.to_dict() if self.matched_report else None

        return data
