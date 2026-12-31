from flask import Blueprint, jsonify, current_app
from datetime import datetime, timezone
from app.extensions import db

api_bp = Blueprint('api_v1', __name__, url_prefix='/api/v1')

@api_bp.route('/health', methods=['GET'])
def health_check():
    """System health check and diagnostic information endpoint."""
    db_status = "connected"
    db_type = "unknown"
    try:
        # Check active db connection
        with db.engine.connect() as conn:
            db_type = db.engine.name
            conn.execute(db.text("SELECT 1"))
    except Exception:
        current_app.logger.exception("Health check database probe failed")
        db_status = "error"

    return jsonify({
        "status": "success",
        "message": "EcoTrace API v1 is operational",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "version": "1.0.0",
        "database": {
            "status": db_status,
            "engine": db_type,
            "uri_scheme": current_app.config.get('SQLALCHEMY_DATABASE_URI', '').split('://')[0]
        },
        "modules": [
            "authentication",
            "waste_reporting",
            "ai_classification",
            "duplicate_detection",
            "collection_management",
            "vehicle_tracking",
            "route_optimization",
            "qr_verification",
            "recycling_ledger",
            "rewards",
            "analytics"
        ]
    }), 200
