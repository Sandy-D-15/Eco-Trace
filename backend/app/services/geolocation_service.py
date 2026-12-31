import math

class GeolocationService:
    # Default radius thresholds in meters
    EXCELLENT_MATCH_RADIUS_M = 50.0   # <= 50m -> score 1.0
    POSSIBLE_MATCH_RADIUS_M = 150.0   # 50m - 150m -> score 0.4 - 1.0
    MAX_CONSIDERATION_RADIUS_M = 500.0 # > 500m -> score 0.0

    @staticmethod
    def haversine_distance(lat1, lon1, lat2, lon2):
        """
        Calculates the great circle distance between two points in meters using Haversine formula.
        Returns distance in meters (float).
        """
        try:
            lat1, lon1, lat2, lon2 = float(lat1), float(lon1), float(lat2), float(lon2)
        except (TypeError, ValueError):
            return float('inf')

        # Validate bounds
        if not (-90.0 <= lat1 <= 90.0 and -180.0 <= lon1 <= 180.0 and
                -90.0 <= lat2 <= 90.0 and -180.0 <= lon2 <= 180.0):
            return float('inf')

        # Earth radius in meters
        R = 6371000.0

        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)

        a = (math.sin(delta_phi / 2.0) ** 2 +
             math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2)
        
        # Clamp value to avoid numerical precision errors outside [-1, 1]
        a = min(1.0, max(0.0, a))
        c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))

        return R * c

    @classmethod
    def calculate_geo_similarity(
        cls,
        lat1,
        lon1,
        lat2,
        lon2,
        strong_radius_m=None,
        possible_radius_m=None,
        max_radius_m=None,
    ):
        """
        Calculates normalized geographic proximity score between 0.0 and 1.0.
        Returns (score: float, distance_meters: float).
        """
        strong_radius_m = (
            cls.EXCELLENT_MATCH_RADIUS_M if strong_radius_m is None else float(strong_radius_m)
        )
        possible_radius_m = (
            cls.POSSIBLE_MATCH_RADIUS_M if possible_radius_m is None else float(possible_radius_m)
        )
        max_radius_m = (
            cls.MAX_CONSIDERATION_RADIUS_M if max_radius_m is None else float(max_radius_m)
        )
        if not 0 <= strong_radius_m < possible_radius_m < max_radius_m:
            raise ValueError("Geographic similarity radii must be non-negative and increasing.")
        dist_m = cls.haversine_distance(lat1, lon1, lat2, lon2)

        if math.isinf(dist_m):
            return 0.0, float('inf')

        if dist_m <= strong_radius_m:
            return 1.0, dist_m
        elif dist_m <= possible_radius_m:
            # Linear decay from 1.0 down to 0.4
            ratio = (dist_m - strong_radius_m) / (possible_radius_m - strong_radius_m)
            score = 1.0 - (0.6 * ratio)
            return round(score, 4), round(dist_m, 1)
        elif dist_m <= max_radius_m:
            # Linear decay from 0.4 down to 0.0
            ratio = (dist_m - possible_radius_m) / (max_radius_m - possible_radius_m)
            score = 0.4 * (1.0 - ratio)
            return round(score, 4), round(dist_m, 1)
        else:
            return 0.0, round(dist_m, 1)
