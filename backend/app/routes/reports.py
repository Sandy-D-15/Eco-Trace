import os
from flask import Blueprint, g, request, send_from_directory, current_app
from flask_jwt_extended import jwt_required
from werkzeug.utils import safe_join
from app.services.report_service import ReportService
from app.utils.permissions import active_user_required, role_required
from app.utils.response import success_response, error_response

reports_bp = Blueprint("reports", __name__, url_prefix="/api/v1/reports")

@reports_bp.route("/categories", methods=["GET"])
def get_categories():
    """Returns available waste categories."""
    categories = ReportService.get_categories()
    return success_response(data=categories, message="Categories retrieved successfully.")


@reports_bp.route("", methods=["POST"])
@jwt_required()
@role_required(
    "resident",
    "admin",
    denied_message="Only registered residents may submit waste reports.",
)
def create_report():
    """
    Submits a new citizen waste report.
    Accepts multipart/form-data with fields and optional image file.
    """
    if request.is_json:
        form_data = request.get_json(silent=True)
        if not isinstance(form_data, dict):
            return error_response(message="A JSON object is required.", status_code=400)
        file_storage = None
    else:
        form_data = request.form.to_dict()
        file_storage = request.files.get("image")

    success, result_or_err, status_code = ReportService.create_report(
        user_id=g.current_user.id,
        user_role=g.current_user.role,
        form_data=form_data,
        file_storage=file_storage
    )

    if not success:
        return error_response(message=result_or_err, status_code=status_code)

    return success_response(data=result_or_err, message="Waste report submitted successfully.", status_code=status_code)


@reports_bp.route("/my", methods=["GET"])
@jwt_required()
@active_user_required
def get_my_reports():
    """Retrieves all reports submitted by the logged-in resident."""
    status_filter = request.args.get("status", "all")
    try:
        page = max(1, int(request.args.get("page", 1)))
        per_page = min(100, max(1, int(request.args.get("per_page", 20))))
    except (TypeError, ValueError):
        return error_response(message="page and per_page must be valid integers.", status_code=400)

    data = ReportService.get_user_reports(
        user_id=g.current_user.id,
        user_role=g.current_user.role,
        status_filter=status_filter,
        page=page,
        per_page=per_page
    )

    return success_response(data=data, message="Reports retrieved successfully.")


@reports_bp.route("/<int:report_id>", methods=["GET"])
@jwt_required()
@active_user_required
def get_report_details(report_id):
    """Retrieves a single waste report by ID with ownership checks."""
    report, err, status_code = ReportService.get_report_by_id(
        report_id,
        g.current_user.id,
        g.current_user.role,
    )
    if err:
        return error_response(message=err, status_code=status_code)

    return success_response(data=report, message="Report details retrieved successfully.")


@reports_bp.route("/<int:report_id>", methods=["PUT"])
@jwt_required()
@active_user_required
def update_report(report_id):
    """Updates an eligible report (only while still Pending)."""
    update_data = request.get_json(silent=True)
    if not isinstance(update_data, dict):
        return error_response(message="A JSON object is required.", status_code=400)

    success, result_or_err, status_code = ReportService.update_report(
        report_id=report_id,
        user_id=g.current_user.id,
        user_role=g.current_user.role,
        update_data=update_data
    )

    if not success:
        return error_response(message=result_or_err, status_code=status_code)

    return success_response(data=result_or_err, message="Waste report updated successfully.", status_code=status_code)


@reports_bp.route("/<int:report_id>", methods=["DELETE"])
@jwt_required()
@active_user_required
def delete_report(report_id):
    """Deletes an eligible report (only while still Pending)."""
    success, msg, status_code = ReportService.delete_report(
        report_id=report_id,
        user_id=g.current_user.id,
        user_role=g.current_user.role,
    )

    if not success:
        return error_response(message=msg, status_code=status_code)

    return success_response(data=None, message=msg, status_code=status_code)


@reports_bp.route("/media/<path:filename>", methods=["GET"])
def serve_report_media(filename):
    """Safely serves uploaded report media under reports/ only (never collection evidence)."""
    normalized = filename.replace("\\", "/").lstrip("/")
    if not normalized.startswith("reports/"):
        normalized = f"reports/{normalized}"
    reports_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], "reports")
    rel_inside_reports = normalized[len("reports/"):]
    safe_path = safe_join(reports_dir, rel_inside_reports)
    if not safe_path or not os.path.isfile(safe_path):
        return error_response(message="Media file not found.", status_code=404)
    return send_from_directory(reports_dir, rel_inside_reports)

