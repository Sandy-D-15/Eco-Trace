from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app.services.analytics_service import AnalyticsService
from app.services.hotspot_service import HotspotService
from app.services.prediction_service import PredictionService
from app.utils.permissions import admin_required

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api/v1/analytics")


@analytics_bp.route("/overview", methods=["GET"])
@jwt_required()
@admin_required
def get_analytics_overview():
    """Returns overview KPIs, trends, and distributions for admin dashboard."""
    range_key = request.args.get("range", "30d")
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")

    data = AnalyticsService.get_full_dashboard_analytics(
        range_key=range_key,
        start_date_str=start_date,
        end_date_str=end_date,
    )
    return jsonify({"status": "success", "data": data}), 200


@analytics_bp.route("/hotspots", methods=["GET"])
@jwt_required()
@admin_required
def get_hotspots():
    """Returns spatial clusters of waste reports."""
    cluster_radius = request.args.get("radius", default=400.0, type=float)
    min_reports = request.args.get("min_reports", default=2, type=int)
    unresolved_only = request.args.get("unresolved_only", default="false").lower() in ["true", "1"]

    hotspots = HotspotService.detect_hotspots(
        cluster_radius=cluster_radius,
        min_reports=min_reports,
        unresolved_only=unresolved_only,
    )
    return jsonify({
        "status": "success",
        "count": len(hotspots),
        "hotspots": hotspots,
    }), 200


@analytics_bp.route("/predictions", methods=["GET"])
@jwt_required()
@admin_required
def get_predictions():
    """Returns statistical forecast and accumulation predictions across geographic zones."""
    cluster_radius = request.args.get("radius", default=500.0, type=float)
    predictions = PredictionService.generate_zone_predictions(cluster_radius=cluster_radius)

    return jsonify({
        "status": "success",
        "count": len(predictions),
        "disclaimer": "Statistical Estimate – Based on historical patterns. Not a confirmed field report.",
        "predictions": predictions,
    }), 200

