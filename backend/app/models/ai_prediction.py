from datetime import datetime, timezone
from app.extensions import db

class AIPrediction(db.Model):
    __tablename__ = "ai_predictions"

    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey("waste_reports.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    
    predicted_category = db.Column(db.String(50), nullable=True)
    confidence = db.Column(db.Float, nullable=True)
    model_name = db.Column(db.String(100), nullable=False, default="MobileNetV2")
    model_version = db.Column(db.String(50), nullable=False, default="v1.0")
    prediction_status = db.Column(db.String(50), nullable=False, default="completed")
    
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "report_id": self.report_id,
            "predicted_category": self.predicted_category,
            "confidence": round(self.confidence, 4) if self.confidence is not None else None,
            "model_name": self.model_name,
            "model_version": self.model_version,
            "prediction_status": self.prediction_status,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }

