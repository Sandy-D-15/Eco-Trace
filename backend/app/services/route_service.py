import json
from datetime import datetime, timezone
from flask import current_app
from app.extensions import db, socketio
from app.models.assignment import Assignment
from app.models.collection_task import CollectionTask
from app.models.optimized_route import OptimizedRoute, OptimizedRouteStop
from app.models.vehicle import Vehicle
from app.models.worker_profile import WorkerProfile
from app.services.route_optimizer import RouteOptimizer


class RouteService:
    """
    Business logic for route optimization, persistence, assignment dispatching,
    and worker route progress tracking.
    """

    MUMBAI_CENTRAL_DEPOT = (19.0760, 72.8777)

    @classmethod
    def calculate_optimal_route(
        cls,
        vehicle_id,
        task_ids,
        start_lat=None,
        start_lon=None,
        apply_capacity_constraint=True,
    ):
        if isinstance(vehicle_id, bool):
            return False, "vehicle_id must be a positive integer.", 400
        try:
            clean_vehicle_id = int(vehicle_id)
        except (ValueError, TypeError):
            return False, "vehicle_id must be a positive integer.", 400

        vehicle = db.session.get(Vehicle, clean_vehicle_id)
        if not vehicle:
            return False, "Vehicle not found.", 404

        if not task_ids or not isinstance(task_ids, list):
            return False, "task_ids must be a non-empty list of task IDs.", 400

        try:
            if any(isinstance(tid, bool) for tid in task_ids):
                raise ValueError
            clean_task_ids = [int(tid) for tid in task_ids]
        except (ValueError, TypeError):
            return False, "All task_ids must be valid integers.", 400

        tasks = CollectionTask.query.filter(CollectionTask.id.in_(clean_task_ids)).all()
        if not tasks:
            return False, "No valid collection tasks found for the provided IDs.", 404

        # Determine start location: custom > live vehicle GPS > default municipal depot
        if start_lat is not None and start_lon is not None:
            try:
                f_lat = float(start_lat)
                f_lon = float(start_lon)
                if not (-90.0 <= f_lat <= 90.0 and -180.0 <= f_lon <= 180.0):
                    return False, "start_latitude and start_longitude are out of geographic range.", 400
                start_location = (f_lat, f_lon)
            except (ValueError, TypeError):
                return False, "start_latitude and start_longitude must be valid numbers.", 400
        elif vehicle.current_latitude is not None and vehicle.current_longitude is not None:
            start_location = (vehicle.current_latitude, vehicle.current_longitude)
        else:
            start_location = cls.MUMBAI_CENTRAL_DEPOT

        solution = RouteOptimizer.optimize(
            start_location=start_location,
            tasks=tasks,
            vehicle=vehicle,
            apply_capacity_constraint=apply_capacity_constraint,
        )

        solution["vehicle_id"] = vehicle.id
        solution["vehicle_registration"] = vehicle.registration_number
        solution["vehicle_capacity_kg"] = vehicle.capacity_kg
        solution["start_location"] = {
            "latitude": start_location[0],
            "longitude": start_location[1],
            "is_live_vehicle_gps": bool(
                vehicle.current_latitude is not None and start_location[0] == vehicle.current_latitude
            ),
        }

        return True, solution, 200

    @classmethod
    def create_route(cls, admin_id, payload):
        vehicle_id = payload.get("vehicle_id")
        task_ids = payload.get("task_ids", [])
        worker_id = payload.get("worker_id")

        success, solution, status = cls.calculate_optimal_route(
            vehicle_id=vehicle_id,
            task_ids=task_ids,
            start_lat=payload.get("start_latitude"),
            start_lon=payload.get("start_longitude"),
            apply_capacity_constraint=payload.get("apply_capacity_constraint", True),
        )
        if not success:
            return False, solution, status

        vehicle = db.session.get(Vehicle, int(vehicle_id))
        worker = None
        if worker_id not in (None, ""):
            if isinstance(worker_id, bool):
                return False, "worker_id must be an integer.", 400
            try:
                clean_worker_id = int(worker_id)
            except (ValueError, TypeError):
                return False, "worker_id must be an integer.", 400
            worker = db.session.get(WorkerProfile, clean_worker_id)
            if (
                not worker
                or not worker.user
                or worker.user.role != "worker"
                or not worker.user.is_active
                or worker.availability_status in {"On Leave", "Inactive"}
            ):
                return False, "Valid active worker profile required.", 404

        route = OptimizedRoute(
            vehicle_id=vehicle.id,
            worker_id=worker.id if worker else None,
            created_by=admin_id,
            status="Assigned" if worker else "Planned",
            start_latitude=solution["start_location"]["latitude"],
            start_longitude=solution["start_location"]["longitude"],
            total_distance_km=solution["total_distance_km"],
            total_duration_minutes=solution["total_duration_minutes"],
            original_distance_km=solution["original_distance_km"],
            distance_saved_km=solution["distance_saved_km"],
            distance_saved_percent=solution["distance_saved_percent"],
            total_waste_kg=solution["total_waste_kg"],
            optimization_algorithm=solution["optimization_algorithm"],
            routing_engine=solution["routing_engine"],
            geometry_geojson=solution["geometry_geojson"],
            notes=payload.get("notes"),
        )
        db.session.add(route)
        db.session.flush()

        # Add stops
        for s in solution["ordered_stops"]:
            stop = OptimizedRouteStop(
                route_id=route.id,
                collection_task_id=s["collection_task_id"],
                stop_order=s["stop_order"],
                latitude=s["latitude"],
                longitude=s["longitude"],
                address=s["address"],
                waste_category=s["waste_category"],
                priority=s["priority"],
                estimated_quantity=s["estimated_quantity"],
                quantity_unit=s["quantity_unit"],
                distance_from_prev_km=s["distance_from_prev_km"],
                duration_from_prev_mins=s["duration_from_prev_mins"],
                status="Pending",
            )
            db.session.add(stop)

            # Update collection tasks if worker assigned
            if worker:
                task = db.session.get(CollectionTask, s["collection_task_id"])
                if task:
                    task.status = "Scheduled"
                    task.assigned_worker_id = worker.user_id
                    task.vehicle_id = vehicle.id
                    if task.report:
                        task.report.status = "Assigned"

                    # Ensure Assignment record exists
                    existing_assignment = Assignment.query.filter_by(
                        collection_request_id=task.id,
                        worker_id=worker.id,
                        vehicle_id=vehicle.id,
                    ).first()
                    if not existing_assignment:
                        db.session.add(
                            Assignment(
                                collection_request_id=task.id,
                                worker_id=worker.id,
                                vehicle_id=vehicle.id,
                                assigned_by=admin_id,
                                assignment_status="Assigned",
                            )
                        )

        if worker:
            worker.availability_status = "Assigned"
            vehicle.status = "On Duty"
            vehicle.assigned_worker_id = worker.user_id

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Failed to save optimized route")
            return False, "Optimized route could not be saved.", 500

        if worker and worker.user_id:
            try:
                from app.services.notification_service import NotificationService
                stop_count = len(solution.get("ordered_stops", []))
                NotificationService.create_notification(
                    recipient_user_id=worker.user_id,
                    role="worker",
                    notification_type="route_dispatched",
                    title="Optimized Collection Route Assigned",
                    message=f"Optimized Route #{route.route_code} with {stop_count} stops ({route.total_distance_km} km) has been assigned to you.",
                    related_entity_type="optimized_route",
                    related_entity_id=route.id,
                    event_key=f"route_assigned_{route.id}_{worker.id}",
                )
            except Exception as notif_err:
                current_app.logger.warning("Failed to send route dispatch notification: %s", notif_err)

        return True, route.to_dict(), 201

    @classmethod
    def list_routes(cls, status=None, vehicle_id=None):
        query = OptimizedRoute.query
        if status and status != "all":
            query = query.filter(OptimizedRoute.status == status)
        if vehicle_id:
            query = query.filter(OptimizedRoute.vehicle_id == vehicle_id)

        routes = query.order_by(OptimizedRoute.created_at.desc()).all()
        return [r.to_dict(include_stops=False) for r in routes]

    @classmethod
    def get_route(cls, route_id):
        route = db.session.get(OptimizedRoute, route_id)
        if not route:
            return None
        return route.to_dict(include_stops=True)

    @classmethod
    def assign_route(cls, route_id, admin_id, payload):
        route = db.session.get(OptimizedRoute, route_id)
        if not route:
            return False, "Optimized route not found.", 404

        worker_id = payload.get("worker_id")
        if worker_id in (None, "") or isinstance(worker_id, bool):
            return False, "worker_id is required.", 400
        try:
            clean_worker_id = int(worker_id)
        except (ValueError, TypeError):
            return False, "worker_id must be an integer.", 400

        worker = db.session.get(WorkerProfile, clean_worker_id)
        if (
            not worker
            or not worker.user
            or worker.user.role != "worker"
            or not worker.user.is_active
            or worker.availability_status in {"On Leave", "Inactive"}
        ):
            return False, "Active worker profile required.", 404

        vehicle = route.vehicle
        route.worker_id = worker.id
        route.status = "Assigned"
        route.updated_at = datetime.now(timezone.utc)

        worker.availability_status = "Assigned"
        if vehicle:
            vehicle.status = "On Duty"
            vehicle.assigned_worker_id = worker.user_id

        # Update each task in the route stops
        for stop in route.stops:
            task = stop.collection_task
            if task:
                task.status = "Scheduled"
                task.assigned_worker_id = worker.user_id
                task.vehicle_id = route.vehicle_id
                if task.report:
                    task.report.status = "Assigned"

                existing_assignment = Assignment.query.filter_by(
                    collection_request_id=task.id,
                    worker_id=worker.id,
                    vehicle_id=route.vehicle_id,
                ).first()
                if not existing_assignment:
                    db.session.add(
                        Assignment(
                            collection_request_id=task.id,
                            worker_id=worker.id,
                            vehicle_id=route.vehicle_id,
                            assigned_by=admin_id,
                            assignment_status="Assigned",
                        )
                    )

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Failed to assign route %s", route_id)
            return False, "Route assignment could not be saved.", 500
        try:
            socketio.emit(
                "route_assigned",
                {
                    "route_id": route.id,
                    "route_code": route.route_code,
                    "worker_id": worker.id,
                    "worker_name": worker.user.full_name,
                    "vehicle_registration": vehicle.registration_number if vehicle else None,
                    "stops_count": len(route.stops),
                },
                to="admin_fleet",
            )
        except Exception:
            pass

        return True, route.to_dict(), 200

    @classmethod
    def update_route_status(cls, route_id, new_status):
        route = db.session.get(OptimizedRoute, route_id)
        if not route:
            return False, "Route not found.", 404

        if new_status not in OptimizedRoute.STATUSES:
            return False, f"Invalid status. Must be one of: {', '.join(sorted(OptimizedRoute.STATUSES))}", 400

        valid_transitions = {
            "Draft": {"Planned", "Assigned", "Cancelled"},
            "Planned": {"Assigned", "Cancelled"},
            "Assigned": {"In Progress", "Cancelled"},
            "In Progress": {"Completed", "Cancelled"},
            "Completed": set(),
            "Cancelled": set(),
        }

        if new_status not in valid_transitions.get(route.status, set()):
            return False, f"Cannot transition route from {route.status} to {new_status}.", 409

        route.status = new_status
        route.updated_at = datetime.now(timezone.utc)
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Failed to update status for route %s", route_id)
            return False, "Route status could not be updated.", 500
        return True, route.to_dict(), 200

    @classmethod
    def get_worker_current_route(cls, worker_profile_id):
        route = (
            OptimizedRoute.query.filter(
                OptimizedRoute.worker_id == worker_profile_id,
                OptimizedRoute.status.in_(["Assigned", "In Progress"]),
            )
            .order_by(OptimizedRoute.updated_at.desc())
            .first()
        )
        if not route:
            return None
        return route.to_dict(include_stops=True)

    @classmethod
    def get_worker_route(cls, route_id, worker_profile_id):
        route = db.session.get(OptimizedRoute, route_id)
        if not route or route.worker_id != worker_profile_id:
            return None
        return route.to_dict(include_stops=True)

