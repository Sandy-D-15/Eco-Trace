import logging
from app.models.waste_report import WasteReport
from app.services.hotspot_service import HotspotService
from app.ml.hotspot_predictor import HotspotPredictor

logger = logging.getLogger(__name__)


class PredictionService:
    """
    Coordinates predictive forecasting across urban geographic clusters.
    All outputs are explicitly labeled as statistical forecasts with uncertainty bounds.
    """

    _predictor = HotspotPredictor()

    @classmethod
    def generate_zone_predictions(cls, cluster_radius=500.0):
        """
        Runs the predictive accumulation model across geographic hotspots.
        """
        # Get all confirmed hotspots as baseline cluster centers
        hotspots = HotspotService.detect_hotspots(cluster_radius=cluster_radius, min_reports=1)

        forecasts = []
        for hs in hotspots:
            # Query actual reports in this cluster for historical feature extraction
            report_ids = hs.get("report_ids", [])
            reports = WasteReport.query.filter(WasteReport.id.in_(report_ids)).all() if report_ids else []

            pred = cls._predictor.predict_zone(reports, zone_info=hs)

            forecasts.append({
                "forecast_id": f"FC-{hs['hotspot_id']}",
                "hotspot_id": hs["hotspot_id"],
                "is_prediction": True,
                "disclaimer": "Statistical Estimate – Based on historical patterns. Not a confirmed field report.",
                "latitude": hs["latitude"],
                "longitude": hs["longitude"],
                "location_name": hs["location_name"],
                "historical_report_count": hs["total_reports"],
                "predicted_reports_next_7d": pred["predicted_reports_next_7d"],
                "predicted_waste_volume_kg": pred["predicted_waste_volume_kg"],
                "confidence_score": pred["confidence_score"],
                "confidence_level": pred["confidence_level"],
                "confidence_interval": pred["confidence_interval"],
                "dominant_predicted_category": pred["dominant_predicted_category"],
                "category_likelihoods": pred["category_likelihoods"],
                "recommended_frequency": pred["recommended_frequency"],
                "model_type": pred["model_type"],
            })

        # Sort forecasts by expected reports descending
        forecasts.sort(key=lambda x: x["predicted_reports_next_7d"], reverse=True)
        return forecasts

