from flask import Blueprint, g, request
from flask_jwt_extended import jwt_required

from app.services.tracking_service import TrackingService
from app.utils.permissions import admin_required, worker_required
from app.utils.response import error_response, success_response


tracking_bp = Blueprint("tracking", __name__, url_prefix="/api/v1")


@tracking_bp.post("/worker/location/update")
@jwt_required()
@worker_required
def worker_location_update():
    """
    Ingests authenticated real-time GPS coordinates from an on-duty worker.
    Updates the active vehicle's location, logs historical breadcrumbs,
    and broadcasts updates to admin fleet monitors via Socket.IO.
    """
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return error_response(message="A JSON body is required.", status_code=400)

    success, result, status_code = TrackingService.record_location(
        worker_user_id=g.worker_user.id,
        worker_profile_id=g.worker_profile.id,
        data=body,
    )

    if not success:
        return error_response(message=result, status_code=status_code)

    return success_response(
        data=result,
        message="Location updated successfully.",
        status_code=status_code,
    )


@tracking_bp.get("/admin/fleet/live")
@jwt_required()
@admin_required
def admin_fleet_live():
    """
    Returns real-time GPS positions, active drivers, assignments,
    and operational status for all vehicles in the collection fleet.
    """
    fleet = TrackingService.get_live_fleet()
    return success_response(
        data=fleet,
        message="Live fleet locations retrieved.",
    )


@tracking_bp.get("/admin/fleet/history")
@jwt_required()
@admin_required
def admin_fleet_history():
    """
    Retrieves chronological GPS breadcrumbs for a vehicle, worker, or assignment
    to visualize the historical route trail on the admin map.
    """
    vehicle_id = request.args.get("vehicle_id")
    worker_id = request.args.get("worker_id")
    assignment_id = request.args.get("assignment_id")
    date_str = request.args.get("date")
    limit_str = request.args.get("limit", 200)

    try:
        v_id = int(vehicle_id) if vehicle_id else None
        w_id = int(worker_id) if worker_id else None
        a_id = int(assignment_id) if assignment_id else None
        limit = int(limit_str) if limit_str else 200
    except (ValueError, TypeError):
        return error_response(message="Query parameters vehicle_id, worker_id, assignment_id, and limit must be integers.", status_code=400)

    history = TrackingService.get_location_history(
        vehicle_id=v_id,
        worker_id=w_id,
        assignment_id=a_id,
        date_str=date_str,
        limit=limit,
    )

    return success_response(
        data=history,
        message="Fleet location history retrieved.",
    )

