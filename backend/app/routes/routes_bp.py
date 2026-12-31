from flask import Blueprint, g, request
from flask_jwt_extended import jwt_required

from app.services.route_service import RouteService
from app.utils.permissions import admin_required, worker_required
from app.utils.response import error_response, success_response


routes_bp = Blueprint("routes", __name__, url_prefix="/api/v1")


@routes_bp.post("/admin/routes/optimize")
@jwt_required()
@admin_required
def admin_optimize_route():
    """
    Computes an optimized route sequence using Nearest Neighbour and 2-Opt
    heuristics against real-road OSRM distance matrices.
    """
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return error_response(message="A JSON body is required.", status_code=400)

    vehicle_id = body.get("vehicle_id")
    task_ids = body.get("task_ids")
    start_lat = body.get("start_latitude")
    start_lon = body.get("start_longitude")
    apply_capacity = body.get("apply_capacity_constraint", True)

    success, result, status_code = RouteService.calculate_optimal_route(
        vehicle_id=vehicle_id,
        task_ids=task_ids,
        start_lat=start_lat,
        start_lon=start_lon,
        apply_capacity_constraint=apply_capacity,
    )

    if not success:
        return error_response(message=result, status_code=status_code)

    return success_response(
        data=result,
        message="Route optimization computed successfully.",
        status_code=status_code,
    )


@routes_bp.post("/admin/routes")
@jwt_required()
@admin_required
def admin_create_route():
    """
    Persists an optimized route with ordered collection stops to the database.
    """
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return error_response(message="A JSON body is required.", status_code=400)

    success, result, status_code = RouteService.create_route(
        admin_id=g.admin_user.id,
        payload=body,
    )

    if not success:
        return error_response(message=result, status_code=status_code)

    return success_response(
        data=result,
        message="Optimized route saved successfully.",
        status_code=status_code,
    )


@routes_bp.get("/admin/routes")
@jwt_required()
@admin_required
def admin_list_routes():
    """Lists saved optimized routes."""
    status = request.args.get("status")
    vehicle_id = request.args.get("vehicle_id")
    v_id = int(vehicle_id) if vehicle_id and vehicle_id.isdigit() else None

    routes = RouteService.list_routes(status=status, vehicle_id=v_id)
    return success_response(data=routes, message="Optimized routes retrieved.")


@routes_bp.get("/admin/routes/<int:route_id>")
@jwt_required()
@admin_required
def admin_get_route(route_id):
    """Retrieves full details of an optimized route including ordered stops and geometry."""
    route = RouteService.get_route(route_id)
    if not route:
        return error_response(message="Optimized route not found.", status_code=404)
    return success_response(data=route, message="Route retrieved.")


@routes_bp.post("/admin/routes/<int:route_id>/assign")
@jwt_required()
@admin_required
def admin_assign_route(route_id):
    """Assigns an optimized route to a worker and dispatches its collection tasks."""
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return error_response(message="A JSON body is required.", status_code=400)

    success, result, status_code = RouteService.assign_route(
        route_id=route_id,
        admin_id=g.admin_user.id,
        payload=body,
    )

    if not success:
        return error_response(message=result, status_code=status_code)

    return success_response(
        data=result,
        message="Route assigned to worker successfully.",
        status_code=status_code,
    )


@routes_bp.patch("/admin/routes/<int:route_id>/status")
@jwt_required()
@admin_required
def admin_update_route_status(route_id):
    """Transitions route status through server-enforced lifecycle states."""
    body = request.get_json(silent=True)
    if not isinstance(body, dict) or not body.get("status"):
        return error_response(message="status field is required.", status_code=400)

    success, result, status_code = RouteService.update_route_status(
        route_id=route_id,
        new_status=body["status"],
    )

    if not success:
        return error_response(message=result, status_code=status_code)

    return success_response(
        data=result,
        message="Route status updated.",
        status_code=status_code,
    )


@routes_bp.get("/worker/routes/current")
@jwt_required()
@worker_required
def worker_current_route():
    """Retrieves the active assigned route for the authenticated collection worker."""
    route = RouteService.get_worker_current_route(g.worker_profile.id)
    if not route:
        return success_response(data=None, message="No active optimized route assigned.")
    return success_response(data=route, message="Current route retrieved.")


@routes_bp.get("/worker/routes/<int:route_id>")
@jwt_required()
@worker_required
def worker_get_route(route_id):
    """Retrieves route details for a worker's authorized route."""
    route = RouteService.get_worker_route(route_id, g.worker_profile.id)
    if not route:
        return error_response(message="Route not found or unauthorized.", status_code=404)
    return success_response(data=route, message="Route retrieved.")

