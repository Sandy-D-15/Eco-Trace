from datetime import date, datetime, time, timedelta

from flask import Blueprint, g, request
from flask_jwt_extended import jwt_required
from app.services.duplicate_detection_service import DuplicateDetectionService
from app.utils.permissions import active_user_required, admin_required
from app.utils.response import success_response, error_response

duplicates_bp = Blueprint("duplicates", __name__, url_prefix="/api/v1/duplicates")

@duplicates_bp.route("/report/<int:report_id>", methods=["GET"])
@jwt_required()
@active_user_required
def get_report_duplicates(report_id):
    """
    Retrieves all duplicate matches associated with a specific report.
    Residents may view only their own reports; Admins may view any.
    """
    user_id = g.current_user.id
    user_role = g.current_user.role

    matches, err, status_code = DuplicateDetectionService.get_matches_for_report(
        report_id=report_id,
        user_id=user_id,
        user_role=user_role
    )

    if err:
        return error_response(message=err, status_code=status_code)

    return success_response(
        data=matches,
        message="Duplicate matches retrieved successfully.",
        count=len(matches)
    )


@duplicates_bp.route("/pending", methods=["GET"])
@jwt_required()
@admin_required
def get_pending_duplicate_reviews():
    """
    Admin-only review queue for flagged duplicate reports.
    """
    try:
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 20))
    except ValueError:
        return error_response(message="page and per_page must be integers.", status_code=400)
    if page < 1 or per_page < 1:
        return error_response(message="page and per_page must be positive.", status_code=400)

    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")
    try:
        parsed_date_from = (
            datetime.combine(date.fromisoformat(date_from), time.min) if date_from else None
        )
        parsed_date_to = (
            datetime.combine(date.fromisoformat(date_to), time.min) + timedelta(days=1)
            if date_to else None
        )
    except ValueError:
        return error_response(message="Dates must use the YYYY-MM-DD format.", status_code=400)

    status = request.args.get("status", "Pending Review")
    if status not in {
        "Pending Review",
        "Confirmed Duplicate",
        "Not Duplicate",
        "Resolved",
        "all",
    }:
        return error_response(message="Invalid review status filter.", status_code=400)
    search = request.args.get("search", "").strip()
    if len(search) > 100:
        return error_response(message="Search text cannot exceed 100 characters.", status_code=400)
    if parsed_date_from and parsed_date_to and parsed_date_from >= parsed_date_to:
        return error_response(message="date_from must not be after date_to.", status_code=400)
    likelihood = request.args.get("likelihood")
    if likelihood not in (None, "all", "high", "possible"):
        return error_response(message="likelihood must be all, high, or possible.", status_code=400)

    data = DuplicateDetectionService.get_pending_reviews(
        page=min(page, 100000),
        per_page=min(per_page, 100),
        status=status,
        search=search,
        date_from=parsed_date_from,
        date_to=parsed_date_to,
        likelihood=likelihood,
    )
    return success_response(data=data, message="Pending duplicate reviews retrieved successfully.")


@duplicates_bp.route("/<int:match_id>", methods=["GET"])
@jwt_required()
@active_user_required
def get_match_details(match_id):
    """
    Fetches full comparison details for a single duplicate match record.
    """
    match_dict, err, status_code = DuplicateDetectionService.get_match_by_id(
        match_id=match_id,
        user_id=g.current_user.id,
        user_role=g.current_user.role
    )

    if err:
        return error_response(message=err, status_code=status_code)

    return success_response(data=match_dict, message="Match details retrieved successfully.")


@duplicates_bp.route("/<int:match_id>/review", methods=["PATCH"])
@jwt_required()
@admin_required
def review_duplicate_match(match_id):
    """
    Municipal administrator review action.
    Accepts review_status: 'Confirmed Duplicate', 'Not Duplicate', or 'Resolved'.
    """
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return error_response(message="A JSON object is required.", status_code=400)
    new_status = body.get("review_status")

    if not new_status:
        return error_response(message="review_status is required ('Confirmed Duplicate', 'Not Duplicate', 'Resolved').", status_code=400)

    success, result_or_err, status_code = DuplicateDetectionService.review_match(
        match_id=match_id,
        admin_id=g.admin_user.id,
        new_status=new_status,
    )

    if not success:
        return error_response(message=result_or_err, status_code=status_code)

    return success_response(data=result_or_err, message=f"Duplicate review updated to '{new_status}'.", status_code=status_code)


@duplicates_bp.route("/check", methods=["POST"])
@jwt_required()
@active_user_required
def manually_check_report():
    """
    Triggers an on-demand duplicate check for a report.
    Admins can check any report; residents can check their own report.
    """
    user_id = g.current_user.id
    user_role = g.current_user.role

    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return error_response(message="A JSON object is required.", status_code=400)
    report_id = body.get("report_id")
    if isinstance(report_id, bool) or not isinstance(report_id, int) or report_id < 1:
        return error_response(message="report_id must be a positive integer.", status_code=400)

    # Ownership check
    from app.models.waste_report import WasteReport
    from app.extensions import db
    report = db.session.get(WasteReport, report_id)
    if not report:
        return error_response(message="Report not found.", status_code=404)

    if user_role != "admin" and report.resident_id != user_id:
        return error_response(message="Access denied.", status_code=403)

    success, result_or_err, status_code = DuplicateDetectionService.check_report_for_duplicates(report_id=report_id)
    if not success:
        return error_response(message=result_or_err, status_code=status_code)

    return success_response(data=result_or_err, message="Duplicate check completed.", status_code=status_code)
