import json
import math
import os
import requests
from flask import current_app


class RouteEngine:
    """
    Interfaces with OpenStreetMap's OSRM routing service to compute real-road
    driving distances, travel durations, and GeoJSON polyline geometries.
    Provides graceful, transparent fallback to urban-adjusted Haversine calculations
    when OSRM is offline or unreachable.
    """

    OSRM_DEFAULT_URL = "https://router.project-osrm.org"
    EARTH_RADIUS_KM = 6371.0
    URBAN_TORTUOSITY_FACTOR = 1.35  # Urban road distance vs straight-line
    URBAN_AVG_SPEED_KMH = 25.0       # Average municipal collection vehicle speed (km/h)

    @classmethod
    def get_base_url(cls):
        try:
            return current_app.config.get("OSRM_BASE_URL") or os.getenv("OSRM_BASE_URL", cls.OSRM_DEFAULT_URL)
        except RuntimeError:
            return os.getenv("OSRM_BASE_URL", cls.OSRM_DEFAULT_URL)

    @classmethod
    def haversine_distance_meters(cls, lat1, lon1, lat2, lon2):
        """Calculates straight-line great-circle distance in meters."""
        if lat1 == lat2 and lon1 == lon2:
            return 0.0

        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)

        a = (
            math.sin(delta_phi / 2.0) ** 2
            + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2
        )
        c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
        return cls.EARTH_RADIUS_KM * c * 1000.0

    @classmethod
    def calculate_distance_matrix(cls, coordinates):
        """
        Computes 2D distance (meters) and duration (seconds) matrices between all coordinates.
        coordinates: list of (lat, lon) tuples.
        Returns:
            distances: list of lists (meters)
            durations: list of lists (seconds)
            is_fallback: bool (True if OSRM was unreachable)
            engine_name: str
        """
        n = len(coordinates)
        if n == 0:
            return [], [], False, "Empty"
        if n == 1:
            return [[0.0]], [[0.0]], False, "Single Node"

        # Try OSRM Table Service
        # OSRM expects coordinates formatted as lon,lat;lon,lat;...
        coord_str = ";".join(f"{lon:.6f},{lat:.6f}" for lat, lon in coordinates)
        url = f"{cls.get_base_url().rstrip('/')}/table/v1/driving/{coord_str}?annotations=distance,duration"

        try:
            resp = requests.get(url, timeout=3.5)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("code") == "Ok" and "distances" in data:
                    distances = data["distances"]
                    durations = data.get("durations")
                    if durations is None:
                        # Estimate durations from distance
                        durations = [
                            [
                                (d / (cls.URBAN_AVG_SPEED_KMH * 1000.0 / 3600.0)) if d is not None else 0.0
                                for d in row
                            ]
                            for row in distances
                        ]
                    return distances, durations, False, "OSRM Driving Engine"
        except Exception:
            # Fall through to graceful Haversine Urban Approximation
            pass

        # Fallback: Haversine distance with urban tortuosity
        distances = []
        durations = []
        speed_mps = (cls.URBAN_AVG_SPEED_KMH * 1000.0) / 3600.0

        for i in range(n):
            dist_row = []
            dur_row = []
            lat1, lon1 = coordinates[i]
            for j in range(n):
                if i == j:
                    dist_row.append(0.0)
                    dur_row.append(0.0)
                else:
                    lat2, lon2 = coordinates[j]
                    straight_m = cls.haversine_distance_meters(lat1, lon1, lat2, lon2)
                    road_m = straight_m * cls.URBAN_TORTUOSITY_FACTOR
                    dist_row.append(road_m)
                    dur_row.append(road_m / speed_mps)
            distances.append(dist_row)
            durations.append(dur_row)

        return distances, durations, True, "Haversine Urban Approximation (OSRM Offline)"

    @classmethod
    def get_route_geometry(cls, ordered_coordinates):
        """
        Retrieves real road-following geometry GeoJSON LineString for ordered coordinates.
        ordered_coordinates: list of (lat, lon) tuples in tour sequence.
        Returns:
            geojson_line: dict {"type": "LineString", "coordinates": [[lon, lat], ...]}
            total_distance_m: float
            total_duration_s: float
            is_fallback: bool
        """
        if len(ordered_coordinates) < 2:
            return None, 0.0, 0.0, False

        coord_str = ";".join(f"{lon:.6f},{lat:.6f}" for lat, lon in ordered_coordinates)
        url = f"{cls.get_base_url().rstrip('/')}/route/v1/driving/{coord_str}?overview=full&geometries=geojson"

        try:
            resp = requests.get(url, timeout=3.5)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("code") == "Ok" and data.get("routes"):
                    primary_route = data["routes"][0]
                    geometry = primary_route.get("geometry")
                    dist_m = float(primary_route.get("distance", 0.0))
                    dur_s = float(primary_route.get("duration", 0.0))
                    return geometry, dist_m, dur_s, False
        except Exception:
            pass

        # Fallback: connect ordered waypoints linearly in GeoJSON
        geojson = {
            "type": "LineString",
            "coordinates": [[lon, lat] for lat, lon in ordered_coordinates],
        }
        total_m = 0.0
        for i in range(len(ordered_coordinates) - 1):
            lat1, lon1 = ordered_coordinates[i]
            lat2, lon2 = ordered_coordinates[i + 1]
            total_m += cls.haversine_distance_meters(lat1, lon1, lat2, lon2) * cls.URBAN_TORTUOSITY_FACTOR

        dur_s = total_m / ((cls.URBAN_AVG_SPEED_KMH * 1000.0) / 3600.0)
        return geojson, total_m, dur_s, True

