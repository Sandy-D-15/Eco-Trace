import json
from decimal import Decimal
from app.services.route_engine import RouteEngine


class RouteOptimizer:
    """
    Intelligently optimizes waste collection routes using Nearest Neighbour
    heuristics enhanced by 2-Opt local search edge reversals.
    Enforces vehicle carrying capacity, priority weighting, and coordinate validation.
    """

    PRIORITY_RANKS = {
        "critical": 4,
        "urgent": 4,
        "high": 3,
        "normal": 2,
        "medium": 2,
        "low": 1,
    }

    @classmethod
    def optimize(
        cls,
        start_location,
        tasks,
        vehicle,
        apply_capacity_constraint=True,
        max_2opt_iterations=100,
    ):
        """
        Calculates an optimized sequence of collection stops.
        
        Args:
            start_location: (lat, lon) tuple for start point (depot or live vehicle GPS).
            tasks: list of CollectionTask models.
            vehicle: Vehicle model.
            apply_capacity_constraint: bool.
            max_2opt_iterations: int.
            
        Returns:
            dict containing ordered stops, metrics, geometry, and excluded tasks.
        """
        start_lat, start_lon = start_location
        excluded_stops = []
        eligible_tasks = []

        # 1. Coordinate and validity filtering
        for task in tasks:
            report = task.report
            if not report:
                excluded_stops.append({
                    "task_id": task.id,
                    "task_code": task.task_code,
                    "reason": "Missing linked waste report record",
                })
                continue

            lat = report.latitude
            lon = report.longitude
            if lat is None or lon is None:
                excluded_stops.append({
                    "task_id": task.id,
                    "task_code": task.task_code,
                    "reason": "Missing GPS coordinates on waste report",
                })
                continue

            try:
                f_lat = float(lat)
                f_lon = float(lon)
                if not (-90.0 <= f_lat <= 90.0 and -180.0 <= f_lon <= 180.0):
                    raise ValueError("Coordinates out of range")
            except (ValueError, TypeError):
                excluded_stops.append({
                    "task_id": task.id,
                    "task_code": task.task_code,
                    "reason": f"Invalid coordinates ({lat}, {lon})",
                })
                continue

            eligible_tasks.append(task)

        # 2. Vehicle Capacity Constraint
        if apply_capacity_constraint and vehicle and vehicle.capacity_kg:
            vehicle_cap = float(vehicle.capacity_kg)

            # Sort tasks by priority rank (highest priority retained first)
            eligible_tasks.sort(
                key=lambda t: cls.PRIORITY_RANKS.get(str(t.priority or t.report.priority).lower(), 2),
                reverse=True,
            )

            current_weight = 0.0
            retained_tasks = []
            for task in eligible_tasks:
                qty = (
                    float(task.estimated_waste_quantity)
                    if task.estimated_waste_quantity is not None
                    else 15.0  # Default nominal weight if unset
                )
                if current_weight + qty <= vehicle_cap or len(retained_tasks) == 0:
                    current_weight += qty
                    retained_tasks.append((task, qty))
                else:
                    excluded_stops.append({
                        "task_id": task.id,
                        "task_code": task.task_code,
                        "reason": f"Exceeds vehicle capacity of {vehicle_cap:.0f} kg (would reach {current_weight + qty:.0f} kg)",
                    })

            tasks_to_route = [t[0] for t in retained_tasks]
            task_weights = {t[0].id: t[1] for t in retained_tasks}
        else:
            tasks_to_route = eligible_tasks
            task_weights = {
                t.id: (float(t.estimated_waste_quantity) if t.estimated_waste_quantity is not None else 15.0)
                for t in eligible_tasks
            }

        total_waste_kg = sum(task_weights.values())

        # Edge case: No eligible tasks
        if len(tasks_to_route) == 0:
            return {
                "ordered_stops": [],
                "total_distance_km": 0.0,
                "total_duration_minutes": 0.0,
                "original_distance_km": 0.0,
                "distance_saved_km": 0.0,
                "distance_saved_percent": 0.0,
                "total_waste_kg": 0.0,
                "geometry_geojson": None,
                "optimization_algorithm": "Nearest Neighbour + 2-Opt",
                "routing_engine": "None",
                "excluded_stops": excluded_stops,
            }

        # 3. Build Distance Matrix
        # Node 0 is start_location, Nodes 1..N are tasks_to_route
        waypoints = [(start_lat, start_lon)] + [
            (float(t.report.latitude), float(t.report.longitude))
            for t in tasks_to_route
        ]

        dist_matrix, dur_matrix, is_fallback, engine_name = RouteEngine.calculate_distance_matrix(waypoints)
        n_nodes = len(waypoints)

        # Calculate original (unoptimized) distance
        # Order: 0 -> 1 -> 2 -> ... -> N
        orig_dist_m = 0.0
        for i in range(n_nodes - 1):
            orig_dist_m += dist_matrix[i][i + 1]
        orig_dist_km = orig_dist_m / 1000.0

        # 4. Algorithm A: Nearest Neighbour Heuristic
        # Fixed start node: 0
        unvisited = set(range(1, n_nodes))
        current_node = 0
        nn_tour = [current_node]

        while unvisited:
            next_node = min(unvisited, key=lambda node: dist_matrix[current_node][node])
            nn_tour.append(next_node)
            unvisited.remove(next_node)
            current_node = next_node

        # 5. Algorithm B: 2-Opt Tour Improvement
        # nn_tour is [0, stop_1, stop_2, ..., stop_N]
        # Start node 0 is fixed; we reverse sub-segments of collection stops
        best_tour = list(nn_tour)
        improved = True
        iteration = 0

        def tour_distance_m(tour):
            dist = 0.0
            for i in range(len(tour) - 1):
                dist += dist_matrix[tour[i]][tour[i + 1]]
            return dist

        best_distance_m = tour_distance_m(best_tour)

        while improved and iteration < max_2opt_iterations:
            improved = False
            iteration += 1

            for i in range(1, len(best_tour) - 1):
                for j in range(i + 1, len(best_tour)):
                    # New tour with segment i..j reversed
                    new_tour = best_tour[:i] + best_tour[i : j + 1][::-1] + best_tour[j + 1:]
                    new_distance_m = tour_distance_m(new_tour)

                    if new_distance_m < best_distance_m - 0.5:  # At least 0.5m improvement
                        best_tour = new_tour
                        best_distance_m = new_distance_m
                        improved = True
                        break
                if improved:
                    break

        optimized_dist_km = best_distance_m / 1000.0
        dist_saved_km = max(0.0, orig_dist_km - optimized_dist_km)
        dist_saved_pct = (
            (dist_saved_km / orig_dist_km * 100.0) if orig_dist_km > 0.0 else 0.0
        )

        # 6. Extract Ordered Stops and Cumulative Metrics
        ordered_stops = []
        ordered_coords = [(start_lat, start_lon)]
        total_duration_s = 0.0

        for stop_idx in range(1, len(best_tour)):
            node_id = best_tour[stop_idx]
            task = tasks_to_route[node_id - 1]
            report = task.report

            prev_node = best_tour[stop_idx - 1]
            leg_dist_m = dist_matrix[prev_node][node_id]
            leg_dur_s = dur_matrix[prev_node][node_id] if dur_matrix else (leg_dist_m / 6.94)
            total_duration_s += leg_dur_s

            task_lat = float(report.latitude)
            task_lon = float(report.longitude)
            ordered_coords.append((task_lat, task_lon))

            ordered_stops.append({
                "stop_order": stop_idx,
                "collection_task_id": task.id,
                "task_code": task.task_code,
                "report_code": report.report_code,
                "report_title": report.title,
                "address": report.address,
                "latitude": task_lat,
                "longitude": task_lon,
                "waste_category": report.waste_category,
                "priority": task.priority or report.priority or "Normal",
                "estimated_quantity": task_weights.get(task.id, 0.0),
                "quantity_unit": task.quantity_unit or "kg",
                "distance_from_prev_km": round(leg_dist_m / 1000.0, 2),
                "duration_from_prev_mins": round(leg_dur_s / 60.0, 1),
            })

        # 7. Route Geometry from OSRM
        geometry_geojson, route_road_m, route_road_s, _ = RouteEngine.get_route_geometry(ordered_coords)

        # If OSRM route provided real driving distance and duration, reflect them
        if route_road_m > 0 and not is_fallback:
            total_distance_km = round(route_road_m / 1000.0, 2)
            total_duration_mins = round(route_road_s / 60.0, 1)
        else:
            total_distance_km = round(optimized_dist_km, 2)
            total_duration_mins = round(total_duration_s / 60.0, 1)

        return {
            "ordered_stops": ordered_stops,
            "total_distance_km": total_distance_km,
            "total_duration_minutes": total_duration_mins,
            "original_distance_km": round(orig_dist_km, 2),
            "distance_saved_km": round(dist_saved_km, 2),
            "distance_saved_percent": round(dist_saved_pct, 1),
            "total_waste_kg": round(total_waste_kg, 2),
            "geometry_geojson": json.dumps(geometry_geojson) if geometry_geojson else None,
            "optimization_algorithm": f"Nearest Neighbour + 2-Opt ({iteration} iterations)",
            "routing_engine": engine_name,
            "excluded_stops": excluded_stops,
        }

