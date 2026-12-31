import logging
from collections import Counter
from datetime import datetime, timedelta, timezone
import numpy as np

logger = logging.getLogger(__name__)


class HotspotPredictor:
    """
    Predictive machine learning and statistical model for forecasting
    waste accumulation volume, category likelihood, and recommended
    collection scheduling.
    """

    def __init__(self):
        self.model = None

    @staticmethod
    def extract_features(historical_reports):
        """
        Extracts temporal and volumetric features from historical reports in a zone.
        """
        if not historical_reports:
            return None

        now = datetime.now(timezone.utc)
        total = len(historical_reports)

        # Count by day of week
        dow_counts = [0] * 7
        past_7d_count = 0
        past_14d_count = 0
        past_30d_count = 0

        categories = []

        for r in historical_reports:
            if r.created_at:
                c_at = r.created_at
                if c_at.tzinfo is None:
                    c_at = c_at.replace(tzinfo=timezone.utc)
                dow_counts[c_at.weekday()] += 1
                days_ago = (now - c_at).total_seconds() / 86400.0
                if days_ago <= 7:
                    past_7d_count += 1
                if days_ago <= 14:
                    past_14d_count += 1
                if days_ago <= 30:
                    past_30d_count += 1

            if r.waste_category:
                categories.append(r.waste_category.lower())

        return {
            "total_samples": total,
            "dow_distribution": dow_counts,
            "past_7d_count": past_7d_count,
            "past_14d_count": past_14d_count,
            "past_30d_count": past_30d_count,
            "categories": categories,
        }

    def predict_zone(self, historical_reports, zone_info=None):
        """
        Produces statistical forecast for a given geographic cluster.
        Returns prediction dictionary with confidence metrics and uncertainty bounds.
        """
        feats = self.extract_features(historical_reports)
        if not feats or feats["total_samples"] == 0:
            return {
                "predicted_reports_next_7d": 0.0,
                "predicted_waste_volume_kg": 0.0,
                "confidence_score": 0.30,
                "confidence_interval": [0.0, 1.0],
                "confidence_level": "Low",
                "dominant_predicted_category": "General",
                "category_likelihoods": {},
                "recommended_frequency": "Standard Weekly",
                "model_type": "Statistical Baseline (Zero-Sample Fallback)",
            }

        total_samples = feats["total_samples"]
        past_7d = feats["past_7d_count"]
        past_14d = feats["past_14d_count"]
        past_30d = feats["past_30d_count"]

        # Weighted moving rate (7-day recency weighted 50%, 14-day 30%, 30-day 20%)
        rate_7d = past_7d
        rate_14d_wk = (past_14d / 2.0)
        rate_30d_wk = (past_30d / 30.0 * 7.0)

        expected_next_7d = (0.50 * rate_7d) + (0.30 * rate_14d_wk) + (0.20 * rate_30d_wk)
        # Avoid degenerate 0 if total samples exist
        if expected_next_7d <= 0.1 and total_samples > 0:
            expected_next_7d = max(0.5, round(total_samples / 4.0, 1))

        # Expected waste volume (approx 8.5 kg per urban waste report average)
        expected_volume_kg = round(expected_next_7d * 8.5, 1)

        # Confidence based on historical sample size and consistency
        if total_samples >= 15:
            confidence = min(0.92, 0.70 + (total_samples / 100.0))
            conf_level = "High"
            margin = max(1.0, round(expected_next_7d * 0.20, 1))
        elif total_samples >= 5:
            confidence = min(0.78, 0.55 + (total_samples / 50.0))
            conf_level = "Moderate"
            margin = max(1.5, round(expected_next_7d * 0.35, 1))
        else:
            confidence = 0.45
            conf_level = "Low (Sparse Data)"
            margin = max(2.0, round(expected_next_7d * 0.50, 1))

        lower_bound = max(0.0, round(expected_next_7d - margin, 1))
        upper_bound = round(expected_next_7d + margin, 1)

        # Category likelihoods
        cat_counts = Counter(feats["categories"])
        cat_total = sum(cat_counts.values()) or 1
        cat_likelihoods = {
            k.capitalize(): round((v / cat_total) * 100, 1)
            for k, v in cat_counts.most_common(5)
        }
        dominant_cat = cat_counts.most_common(1)[0][0].capitalize() if cat_counts else "General"

        # Scheduling recommendation
        if expected_next_7d >= 8.0:
            rec_freq = "High Demand – Daily / Alternate-Day Route"
        elif expected_next_7d >= 4.0:
            rec_freq = "Moderate Demand – Bi-Weekly Route"
        else:
            rec_freq = "Low Demand – Standard Weekly Route"

        return {
            "predicted_reports_next_7d": round(expected_next_7d, 1),
            "predicted_waste_volume_kg": expected_volume_kg,
            "confidence_score": round(confidence, 2),
            "confidence_level": conf_level,
            "confidence_interval": [lower_bound, upper_bound],
            "dominant_predicted_category": dominant_cat,
            "category_likelihoods": cat_likelihoods,
            "recommended_frequency": rec_freq,
            "model_type": "Recency-Weighted Moving Regression (Statistical ML)",
        }
