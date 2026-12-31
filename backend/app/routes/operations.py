from flask import Blueprint, current_app, g, request, send_from_directory
from flask_jwt_extended import jwt_required
from werkzeug.utils import safe_join

from app.extensions import db
from app.models.assignment import Assignment
from app.models.collection_evidence import CollectionEvidence
from app.models.worker_profile import WorkerProfile
from app.services.assignment_service import AssignmentService
from app.services.collection_service import CollectionService
from app.services.evidence_service import EvidenceService
from app.services.vehicle_service import VehicleService
from app.services.worker_service import WorkerService
from app.utils.permissions import admin_required, worker_required
from app.utils.response import error_response, success_response


admin_operations_bp = Blueprint(
    "admin_operations",
    __name__,
    url_prefix="/api/v1/admin",
)
worker_bp = Blueprint("worker", __name__, url_prefix="/api/v1/worker")


def _body():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return None, error_response(message="A JSON object is required.", status_code=400)
    return body, None


def _page_args():
    try:
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 20))
    except (TypeError, ValueError):
        raise ValueError("page and per_page must be integers.") from None
    if page < 1 or per_page < 1 or per_page > 100:
        raise ValueError("page must be positive and per_page must be between 1 and 100.")
    return page, per_page


def _result(success, data, status_code, message):
    if not success:
        return error_response(message=data, status_code=status_code)
    return success_response(data=data, message=message, status_code=status_code)


@admin_operations_bp.get("/workers")
@jwt_required()
@admin_required
def list_workers():
    try:
        page, per_page = _page_args()
        data = WorkerService.list_workers(
            search=request.args.get("search", "").strip(),
            status=request.args.get("status", "all"),
            page=page,
            per_page=per_page,
        )
    except ValueError as error:
        return error_response(message=str(error), status_code=400)
    return success_response(data=data, message="Workers retrieved.")


@admin_operations_bp.get("/workers/available")
@jwt_required()
@admin_required
def available_workers():
    return success_response(
        data=VehicleService.list_available_workers(),
        message="Available workers retrieved.",
    )


@admin_operations_bp.get("/workers/unprofiled")
@jwt_required()
@admin_required
def unprofiled_workers():
    return success_response(
        data=WorkerService.list_unprofiled_workers(),
        message="Worker accounts without profiles retrieved.",
    )


@admin_operations_bp.post("/workers")
@jwt_required()
@admin_required
def create_worker():
    body, error = _body()
    if error:
        return error
    success, data, status_code = WorkerService.create_worker(body)
    return _result(success, data, status_code, "Worker created.")


@admin_operations_bp.post("/workers/<int:user_id>/profile")
@jwt_required()
@admin_required
def create_existing_worker_profile(user_id):
    body, error = _body()
    if error:
        return error
    success, data, status_code = WorkerService.create_profile_for_existing_user(
        user_id,
        body,
    )
    return _result(success, data, status_code, "Worker profile created.")


@admin_operations_bp.get("/workers/<int:worker_id>")
@jwt_required()
@admin_required
def get_worker(worker_id):
    data = WorkerService.get_worker(worker_id)
    if data is None:
        return error_response(message="Worker not found.", status_code=404)
    return success_response(data=data, message="Worker retrieved.")


@admin_operations_bp.patch("/workers/<int:worker_id>")
@jwt_required()
@admin_required
def update_worker(worker_id):
    body, error = _body()
    if error:
        return error
    success, data, status_code = WorkerService.update_worker(worker_id, body)
    return _result(success, data, status_code, "Worker updated.")


@admin_operations_bp.patch("/workers/<int:worker_id>/status")
@jwt_required()
@admin_required
def update_worker_status(worker_id):
    body, error = _body()
    if error:
        return error
    success, data, status_code = WorkerService.update_status(
        worker_id,
        body.get("availability_status"),
    )
    return _result(success, data, status_code, "Worker status updated.")


@admin_operations_bp.get("/vehicles")
@jwt_required()
@admin_required
def list_vehicles():
    try:
        page, per_page = _page_args()
        data = VehicleService.list_vehicles(
            status_filter=request.args.get("status", "all"),
            vehicle_type=request.args.get("vehicle_type", "all"),
            search=request.args.get("search", "").strip(),
            page=page,
            per_page=per_page,
        )
    except ValueError as error:
        return error_response(message=str(error), status_code=400)
    return success_response(data=data, message="Vehicles retrieved.")


@admin_operations_bp.post("/vehicles")
@jwt_required()
@admin_required
def create_vehicle():
    body, error = _body()
    if error:
        return error
    success, data, status_code = VehicleService.create_vehicle(body, g.admin_user.id)
    return _result(success, data, status_code, "Vehicle created.")


@admin_operations_bp.get("/vehicles/<int:vehicle_id>")
@jwt_required()
@admin_required
def get_vehicle(vehicle_id):
    data, error, status_code = VehicleService.get_vehicle(vehicle_id)
    if error:
        return error_response(message=error, status_code=status_code)
    return success_response(data=data, message="Vehicle retrieved.")


@admin_operations_bp.patch("/vehicles/<int:vehicle_id>")
@jwt_required()
@admin_required
def update_vehicle(vehicle_id):
    body, error = _body()
    if error:
        return error
    success, data, status_code = VehicleService.update_vehicle(vehicle_id, body)
    return _result(success, data, status_code, "Vehicle updated.")


@admin_operations_bp.patch("/vehicles/<int:vehicle_id>/status")
@jwt_required()
@admin_required
def update_vehicle_status(vehicle_id):
    body, error = _body()
    if error:
        return error
    success, data, status_code = VehicleService.update_status(
        vehicle_id,
        body.get("status"),
    )
    return _result(success, data, status_code, "Vehicle status updated.")


@admin_operations_bp.delete("/vehicles/<int:vehicle_id>")
@jwt_required()
@admin_required
def deactivate_vehicle(vehicle_id):
    success, data, status_code = VehicleService.delete_vehicle(vehicle_id)
    return _result(success, data, status_code, "Vehicle deactivated.")


@admin_operations_bp.get("/collections/available-reports")
@jwt_required()
@admin_required
def available_collection_reports():
    return success_response(
        data=CollectionService.available_reports(),
        message="Approved reports available for collection retrieved.",
    )


@admin_operations_bp.get("/collections")
@jwt_required()
@admin_required
def list_collections():
    try:
        page, per_page = _page_args()
        data = CollectionService.list_requests(
            status=request.args.get("status", "all"),
            priority=request.args.get("priority", "all"),
            search=request.args.get("search", "").strip(),
            page=page,
            per_page=per_page,
        )
    except ValueError as error:
        return error_response(message=str(error), status_code=400)
    return success_response(data=data, message="Collection requests retrieved.")


@admin_operations_bp.post("/collections")
@jwt_required()
@admin_required
def create_collection():
    body, error = _body()
    if error:
        return error
    success, data, status_code = CollectionService.create_request(body, g.admin_user.id)
    return _result(success, data, status_code, "Collection request created.")


@admin_operations_bp.get("/collections/<int:request_id>")
@jwt_required()
@admin_required
def get_collection(request_id):
    data = CollectionService.get_request(request_id)
    if data is None:
        return error_response(message="Collection request not found.", status_code=404)
    return success_response(data=data, message="Collection request retrieved.")


@admin_operations_bp.patch("/collections/<int:request_id>/schedule")
@jwt_required()
@admin_required
def schedule_collection(request_id):
    body, error = _body()
    if error:
        return error
    success, data, status_code = CollectionService.schedule_request(
        request_id,
        g.admin_user.id,
        body,
    )
    return _result(success, data, status_code, "Collection scheduled.")


@admin_operations_bp.patch("/collections/<int:request_id>/cancel")
@jwt_required()
@admin_required
def cancel_collection(request_id):
    body, error = _body()
    if error:
        return error
    success, data, status_code = CollectionService.cancel_request(
        request_id,
        g.admin_user.id,
        body.get("reason"),
    )
    return _result(success, data, status_code, "Collection cancelled.")


@admin_operations_bp.get("/assignments")
@jwt_required()
@admin_required
def list_assignments():
    try:
        worker_id = request.args.get("worker_id")
        vehicle_id = request.args.get("vehicle_id")
        data = AssignmentService.list_assignments(
            status=request.args.get("status", "all"),
            worker_id=int(worker_id) if worker_id else None,
            vehicle_id=int(vehicle_id) if vehicle_id else None,
            search=request.args.get("search", "").strip(),
        )
    except (TypeError, ValueError) as error:
        return error_response(message=str(error) or "Invalid assignment filter.", status_code=400)
    return success_response(data=data, message="Assignments retrieved.")


@admin_operations_bp.post("/collections/<int:request_id>/assign")
@jwt_required()
@admin_required
def assign_collection(request_id):
    body, error = _body()
    if error:
        return error
    success, data, status_code = AssignmentService.assign(
        request_id,
        g.admin_user.id,
        body,
    )
    return _result(success, data, status_code, "Collection assigned.")


@admin_operations_bp.patch("/assignments/<int:assignment_id>/reassign")
@jwt_required()
@admin_required
def reassign_collection(assignment_id):
    body, error = _body()
    if error:
        return error
    success, data, status_code = AssignmentService.reassign(
        assignment_id,
        g.admin_user.id,
        body,
    )
    return _result(success, data, status_code, "Collection reassigned.")


@admin_operations_bp.post("/evidence/<int:evidence_id>/verify")
@jwt_required()
@admin_required
def verify_evidence(evidence_id):
    body, error = _body()
    if error:
        return error
    evidence = db.session.get(CollectionEvidence, evidence_id)
    if not evidence:
        return error_response(message="Collection evidence not found.", status_code=404)
    status = body.get("verification_status")
    if status not in {"Verified", "Rejected"}:
        return error_response(
            message="verification_status must be Verified or Rejected.",
            status_code=400,
        )
    reason = body.get("reason")
    if status == "Rejected" and (not isinstance(reason, str) or not reason.strip()):
        return error_response(message="A rejection reason is required.", status_code=400)
    evidence.verification_status = status
    evidence.verification_reason = str(reason).strip() if reason else None
    evidence.verified_by = g.admin_user.id
    db.session.commit()

    if status == "Verified" and evidence.assignment and evidence.assignment.collection_request:
        task = evidence.assignment.collection_request
        if task.report_id and task.status == "Completed":
            try:
                from app.services.reward_service import RewardService
                RewardService.award_points_for_report(task.report_id)
            except Exception:
                current_app.logger.exception("Reward awarding skipped during admin verification")

    return success_response(data=evidence.to_dict(), message="Collection evidence verified.")


@admin_operations_bp.get("/evidence/<int:evidence_id>/<kind>")
@jwt_required()
@admin_required
def admin_evidence_file(evidence_id, kind):
    return _send_evidence_file(evidence_id, kind)


@worker_bp.get("/me")
@jwt_required()
@worker_required
def worker_me():
    return success_response(
        data=WorkerService.worker_profile_for_user(g.worker_user.id),
        message="Worker profile retrieved.",
    )


@worker_bp.get("/assignments")
@jwt_required()
@worker_required
def worker_assignments():
    try:
        data = AssignmentService.worker_assignments(
            g.worker_profile.id,
            status=request.args.get("status", "all"),
        )
    except ValueError as error:
        return error_response(message=str(error), status_code=400)
    return success_response(data=data, message="Worker assignments retrieved.")


@worker_bp.get("/assignments/<int:assignment_id>")
@jwt_required()
@worker_required
def worker_assignment(assignment_id):
    data = AssignmentService.get_assignment(
        assignment_id,
        worker_user_id=g.worker_user.id,
    )
    if data is None:
        return error_response(message="Assignment not found.", status_code=404)
    return success_response(data=data, message="Assignment retrieved.")


@worker_bp.post("/assignments/<int:assignment_id>/accept")
@jwt_required()
@worker_required
def accept_assignment(assignment_id):
    success, data, status_code = AssignmentService.worker_accept(
        assignment_id,
        g.worker_profile.id,
    )
    return _result(success, data, status_code, "Assignment accepted.")


@worker_bp.post("/assignments/<int:assignment_id>/start")
@jwt_required()
@worker_required
def start_assignment(assignment_id):
    success, data, status_code = AssignmentService.worker_start(
        assignment_id,
        g.worker_profile.id,
    )
    return _result(success, data, status_code, "Collection started.")


@worker_bp.post("/assignments/<int:assignment_id>/evidence")
@jwt_required()
@worker_required
def submit_assignment_evidence(assignment_id):
    success, data, status_code = EvidenceService.submit(
        assignment_id,
        g.worker_profile.id,
        request.form,
        request.files,
    )
    return _result(success, data, status_code, "Collection evidence submitted.")


@worker_bp.post("/assignments/<int:assignment_id>/complete")
@jwt_required()
@worker_required
def complete_assignment(assignment_id):
    success, data, status_code = AssignmentService.worker_complete(
        assignment_id,
        g.worker_profile.id,
    )
    return _result(success, data, status_code, "Collection completed.")


@worker_bp.get("/evidence/<int:evidence_id>/<kind>")
@jwt_required()
@worker_required
def worker_evidence_file(evidence_id, kind):
    evidence = db.session.get(CollectionEvidence, evidence_id)
    if not evidence or evidence.assignment.worker_id != g.worker_profile.id:
        return error_response(message="Collection evidence not found.", status_code=404)
    return _send_evidence_file(evidence_id, kind, evidence=evidence)


def _send_evidence_file(evidence_id, kind, evidence=None):
    if kind not in {"before", "after"}:
        return error_response(message="Evidence image kind must be before or after.", status_code=400)
    evidence = evidence or db.session.get(CollectionEvidence, evidence_id)
    if not evidence:
        return error_response(message="Collection evidence not found.", status_code=404)
    path = (
        evidence.before_image_path
        if kind == "before"
        else evidence.after_image_path
    )
    upload_folder = current_app.config["UPLOAD_FOLDER"]
    safe_path = safe_join(upload_folder, path)
    if not safe_path:
        current_app.logger.error("Invalid evidence path stored for evidence %s", evidence_id)
        return error_response(message="Evidence image is unavailable.", status_code=404)
    return send_from_directory(upload_folder, path, as_attachment=False)
