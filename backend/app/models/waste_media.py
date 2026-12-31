from datetime import datetime, timezone
from app.extensions import db

class WasteMedia(db.Model):
    __tablename__ = "waste_media"

    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey("waste_reports.id", ondelete="CASCADE"), nullable=False, index=True)
    
    file_name = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(255), nullable=False)
    media_type = db.Column(db.String(50), nullable=False, default="image/jpeg")
    
    uploaded_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "report_id": self.report_id,
            "file_name": self.file_name,
            "file_path": self.file_path,
            "url": f"/api/v1/reports/media/{self.file_path}",
            "media_type": self.media_type,
            "uploaded_at": self.uploaded_at.isoformat() if self.uploaded_at else None
        }

