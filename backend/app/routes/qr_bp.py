from flask import Blueprint, g, request
from flask_jwt_extended import jwt_required

from app.services.qr_service import QRService
from app.utils.permissions import admin_required, worker_required
from app.utils.response import error_response, success_response


qr_bp = Blueprint("qr", __name__, url_prefix="/api/v1")


# =========================================================================
# Worker QR Verification
# =========================================================================

@qr_bp.post("/worker/qr/verify")
@jwt_required()
@worker_required
def worker_verify_qr():
    """
    Validates that a collection worker has arrived on-site at the assigned
    collection point, checking assignment authorization, QR active status,
    and optional GPS proximity.
    """
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return error_response(message="A JSON body is required.", status_code=400)

    success, result, status_code = QRService.verify_worker_qr(
        worker_profile_id=g.worker_profile.id,
        payload=body,
    )

    if not success:
        return error_response(message=result, status_code=status_code)

    return success_response(
        data=result,
        message=result.get("message", "QR verification processed."),
        status_code=status_code,
    )


# =========================================================================
# Admin QR Code Management
# =========================================================================

@qr_bp.post("/admin/qr/generate")
@jwt_required()
@admin_required
def admin_generate_qr():
    """Generates and registers a new secure QR code for a collection point or bin."""
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return error_response(message="A JSON body is required.", status_code=400)

    success, result, status_code = QRService.create_qr_code(
        admin_id=g.admin_user.id,
        payload=body,
    )

    if not success:
        return error_response(message=result, status_code=status_code)

    return success_response(
        data=result,
        message="QR code generated and registered successfully.",
        status_code=status_code,
    )


@qr_bp.get("/admin/qr")
@jwt_required()
@admin_required
def admin_list_qr():
    """Lists registered QR codes with search, type filter, and pagination."""
    search = request.args.get("search", "").strip() or None
    qr_type = request.args.get("type", "").strip() or None
    active_str = request.args.get("is_active")

    is_active = None
    if active_str is not None and active_str != "":
        is_active = active_str.lower() in ("true", "1")

    try:
        page = max(1, int(request.args.get("page", 1)))
        per_page = min(100, max(1, int(request.args.get("per_page", 20))))
    except (ValueError, TypeError):
        return error_response(message="page and per_page must be valid integers.", status_code=400)

    data = QRService.list_qr_codes(
        search=search,
        qr_type=qr_type,
        is_active=is_active,
        page=page,
        per_page=per_page,
    )
    return success_response(data=data, message="QR codes retrieved.")


@qr_bp.get("/admin/qr/<int:qr_id>")
@jwt_required()
@admin_required
def admin_get_qr(qr_id):
    """Retrieves full details for a registered QR code."""
    data = QRService.get_qr_code(qr_id)
    if not data:
        return error_response(message="QR code not found.", status_code=404)
    return success_response(data=data, message="QR code details retrieved.")


@qr_bp.patch("/admin/qr/<int:qr_id>/status")
@jwt_required()
@admin_required
def admin_update_qr_status(qr_id):
    """Activates or deactivates a QR code."""
    body = request.get_json(silent=True)
    if not isinstance(body, dict) or "is_active" not in body:
        return error_response(message="is_active boolean field is required.", status_code=400)

    success, result, status_code = QRService.update_qr_status(
        qr_id=qr_id,
        is_active=body["is_active"],
    )
    if not success:
        return error_response(message=result, status_code=status_code)

    status_str = "activated" if body["is_active"] else "deactivated"
    return success_response(data=result, message=f"QR code {status_str} successfully.", status_code=status_code)


@qr_bp.post("/admin/qr/<int:qr_id>/regenerate")
@jwt_required()
@admin_required
def admin_regenerate_qr(qr_id):
    """Regenerates a fresh secure token for an existing QR location record."""
    success, result, status_code = QRService.regenerate_qr_code(
        qr_id=qr_id,
        admin_id=g.admin_user.id,
    )
    if not success:
        return error_response(message=result, status_code=status_code)

    return success_response(
        data=result,
        message="QR code identifier regenerated successfully.",
        status_code=status_code,
    )


@qr_bp.get("/admin/qr/verifications")
@jwt_required()
@admin_required
def admin_list_verifications():
    """Lists audit logs of all worker QR scan and manual verification attempts."""
    try:
        page = max(1, int(request.args.get("page", 1)))
        per_page = min(100, max(1, int(request.args.get("per_page", 20))))
    except (ValueError, TypeError):
        return error_response(message="page and per_page must be valid integers.", status_code=400)

    status = request.args.get("status", "").strip() or None
    worker_id = request.args.get("worker_id")
    if worker_id not in (None, ""):
        try:
            w_id = int(worker_id)
        except (ValueError, TypeError):
            return error_response(message="worker_id must be an integer.", status_code=400)
    else:
        w_id = None

    data = QRService.list_verifications(page=page, per_page=per_page, status=status, worker_id=w_id)
    return success_response(data=data, message="QR verification logs retrieved.")

