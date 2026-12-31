import math
import logging
from collections import Counter
from datetime import datetime, timezone
from app.models.waste_report import WasteReport

logger = logging.getLogger(__name__)


def haversine_distance_meters(lat1, lon1, lat2, lon2):
    """
    Computes great-circle distance between two GPS coordinates in meters.
    """
    R = 6371000.0  # Earth radius in meters
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (math.sin(delta_phi / 2.0) ** 2 +
         math.cos(phi1) * math.cos(phi2) * (math.sin(delta_lambda / 2.0) ** 2))
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return R * c


class HotspotService:
    """
    Identifies geographic waste accumulation hotspots using spatial clustering,
    severity ranking, and dominant category classification.
    """

    DEFAULT_CLUSTER_RADIUS_METERS = 400.0  # 400 meter radius for municipal zone

    @staticmethod
    def calculate_severity(unresolved_count, total_count, urgent_count=0):
        """
        Determines cluster severity level:
        - Critical: >= 8 unresolved OR >= 3 urgent unresolved
        - High: 5-7 unresolved OR >= 2 urgent unresolved
        - Medium: 3-4 unresolved
        - Low: 1-2 unresolved
        """
        if unresolved_count >= 8 or urgent_count >= 3:
            return "Critical"
        elif unresolved_count >= 5 or urgent_count >= 2:
            return "High"
        elif unresolved_count >= 3:
            return "Medium"
        else:
            return "Low"

    @classmethod
    def detect_hotspots(cls, cluster_radius=None, min_reports=2, unresolved_only=False):
        """
        Performs spatial clustering on all geo-located waste reports.
        """
        radius = cluster_radius or cls.DEFAULT_CLUSTER_RADIUS_METERS

        query = WasteReport.query.filter(
            WasteReport.latitude.isnot(None),
            WasteReport.longitude.isnot(None)
        )
        unresolved_statuses = ["Pending", "Under Review", "Approved", "Verified", "Assigned", "In Progress", "Collected"]
        if unresolved_only:
            query = query.filter(WasteReport.status.in_(unresolved_statuses))

        reports = query.all()
        if not reports:
            return []

        # Simple greedy spatial clustering with centroid updates
        clusters = []

        for r in reports:
            lat = float(r.latitude)
            lon = float(r.longitude)
            assigned = False

            for c in clusters:
                dist = haversine_distance_meters(c["center_lat"], c["center_lon"], lat, lon)
                if dist <= radius:
                    c["reports"].append(r)
                    # Update center to centroid of all reports in cluster
                    n = len(c["reports"])
                    c["center_lat"] = ((c["center_lat"] * (n - 1)) + lat) / n
                    c["center_lon"] = ((c["center_lon"] * (n - 1)) + lon) / n
                    assigned = True
                    break

            if not assigned:
                clusters.append({
                    "center_lat": lat,
                    "center_lon": lon,
                    "reports": [r]
                })

        # Process cluster statistics
        hotspots = []
        cluster_idx = 1

        for c in clusters:
            all_reps = c["reports"]
            if len(all_reps) < min_reports:
                continue

            unresolved = [r for r in all_reps if r.status in unresolved_statuses]
            resolved = [r for r in all_reps if r.status in ["Completed", "Resolved"]]
            urgent = [r for r in unresolved if str(r.priority).lower() in ["high", "urgent", "critical"]]

            unresolved_count = len(unresolved)
            total_count = len(all_reps)
            severity = cls.calculate_severity(unresolved_count, total_count, len(urgent))

            # Dominant category
            categories = [r.waste_category for r in all_reps if r.waste_category]
            cat_counts = Counter(categories)
            dominant_cat = cat_counts.most_common(1)[0][0].capitalize() if cat_counts else "General"

            # Sample address
            addresses = [r.address for r in all_reps if r.address]
            sample_addr = addresses[0] if addresses else f"{round(c['center_lat'], 4)}, {round(c['center_lon'], 4)}"

            # Compute approximate max spread from center
            max_dist = max(
                (haversine_distance_meters(c["center_lat"], c["center_lon"], float(r.latitude), float(r.longitude))
                 for r in all_reps),
                default=100.0
            )

            hotspots.append({
                "hotspot_id": f"HS-{cluster_idx:03d}",
                "latitude": round(c["center_lat"], 6),
                "longitude": round(c["center_lon"], 6),
                "radius_meters": round(max(max_dist, 120.0), 1),
                "total_reports": total_count,
                "unresolved_reports": unresolved_count,
                "resolved_reports": len(resolved),
                "urgent_reports": len(urgent),
                "severity": severity,
                "dominant_category": dominant_cat,
                "location_name": sample_addr,
                "report_ids": [r.id for r in all_reps],
                "first_reported_at": min((r.created_at for r in all_reps if r.created_at), default=None).isoformat() if all_reps else None,
                "last_reported_at": max((r.created_at for r in all_reps if r.created_at), default=None).isoformat() if all_reps else None,
            })

            # Automated admin alert on Critical Hotspot
            if severity == "Critical":
                try:
                    from app.services.notification_service import NotificationService
                    today_str = datetime.now(timezone.utc).strftime("%Y%m%d")
                    NotificationService.notify_admins(
                        notification_type="critical_hotspot",
                        title="Critical Waste Hotspot Detected",
                        message=f"Critical accumulation detected near {sample_addr} with {unresolved_count} unresolved reports.",
                        related_entity_type="hotspot",
                        related_entity_id=None,
                        base_event_key=f"hotspot_critical_{round(c['center_lat'], 3)}_{round(c['center_lon'], 3)}_{today_str}",
                    )
                except Exception:
                    pass

            cluster_idx += 1

        # Sort by unresolved count desc, then total reports desc
        hotspots.sort(key=lambda h: (h["unresolved_reports"], h["total_reports"]), reverse=True)
        return hotspots
