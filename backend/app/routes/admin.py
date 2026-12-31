from datetime import date, datetime, time, timedelta

from flask import Blueprint, g, request
from flask_jwt_extended import jwt_required

from app.ai.classifier import WASTE_CATEGORIES
from app.services.dashboard_service import DashboardService
from app.services.report_management_service import (
    ReportManagementService,
    validate_filters,
)
from app.utils.permissions import admin_required
from app.utils.response import error_response, success_response


admin_bp = Blueprint("admin", __name__, url_prefix="/api/v1/admin")


def _integer_arg(name, default, minimum, maximum):
    raw = request.args.get(name)
    if raw is None:
        return default
    try:
        value = int(raw)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be an integer.") from None
    if not minimum <= value <= maximum:
        raise ValueError(f"{name} must be between {minimum} and {maximum}.")
    return value


def _date_range(date_from, date_to):
    try:
        start = datetime.combine(date.fromisoformat(date_from), time.min) if date_from else None
        end = (
            datetime.combine(date.fromisoformat(date_to), time.min) + timedelta(days=1)
            if date_to
            else None
        )
    except ValueError:
        raise ValueError("Dates must use the YYYY-MM-DD format.") from None
    validate_filters(date_from=start, date_to=end)
    return start, end


@admin_bp.get("/dashboard/overview")
@jwt_required()
@admin_required
def dashboard_overview():
    return success_response(
        data=DashboardService.overview(),
        message="Dashboard overview retrieved.",
    )


@admin_bp.get("/dashboard/trends")
@jwt_required()
@admin_required
def dashboard_trends():
    interval = request.args.get("interval", "day")
    try:
        start, end = _date_range(request.args.get("date_from"), request.args.get("date_to"))
        data = DashboardService.trends(
            interval=interval,
            date_from=start.date().isoformat() if start else None,
            date_to=(end.date() - timedelta(days=1)).isoformat() if end else None,
        )
    except ValueError as error:
        return error_response(message=str(error), status_code=400)
    return success_response(data=data, message="Report trends retrieved.")


@admin_bp.get("/dashboard/categories")
@jwt_required()
@admin_required
def dashboard_categories():
    return success_response(
        data=DashboardService.categories(),
        message="Waste category distribution retrieved.",
    )


@admin_bp.get("/dashboard/status")
@jwt_required()
@admin_required
def dashboard_status():
    return success_response(
        data=DashboardService.statuses(),
        message="Report status distribution retrieved.",
    )


@admin_bp.get("/dashboard/activity")
@jwt_required()
@admin_required
def dashboard_activity():
    try:
        limit = _integer_arg("limit", 20, 1, 100)
    except ValueError as error:
        return error_response(message=str(error), status_code=400)
    return success_response(
        data=DashboardService.activity(limit=limit),
        message="Recent report activity retrieved.",
    )


@admin_bp.get("/reports")
@jwt_required()
@admin_required
def list_reports():
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "all")
    status = request.args.get("status", "all")
    priority = request.args.get("priority", "all")
    try:
        page = _integer_arg("page", 1, 1, 1_000_000)
        per_page = _integer_arg("per_page", 20, 1, 100)
        start, end = _date_range(request.args.get("date_from"), request.args.get("date_to"))
        validate_filters(
            search=search,
            category=category,
            status=status,
            priority=priority,
            date_from=start,
            date_to=end,
        )
    except ValueError as error:
        return error_response(message=str(error), status_code=400)

    data = ReportManagementService.list_reports(
        page=page,
        per_page=per_page,
        search=search,
        category=category,
        status=status,
        priority=priority,
        date_from=start,
        date_to=end,
    )
    return success_response(data=data, message="Waste reports retrieved.")


@admin_bp.get("/reports/map")
@jwt_required()
@admin_required
def map_reports():
    category = request.args.get("category", "all")
    status = request.args.get("status", "all")
    try:
        limit = _integer_arg("limit", 500, 1, 1000)
        validate_filters(category=category, status=status)
    except ValueError as error:
        return error_response(message=str(error), status_code=400)
    return success_response(
        data=ReportManagementService.map_reports(category, status, limit),
        message="Report map locations retrieved.",
    )


@admin_bp.get("/reports/<int:report_id>")
@jwt_required()
@admin_required
def get_report(report_id):
    data, error, status_code = ReportManagementService.get_report(report_id)
    if error:
        return error_response(message=error, status_code=status_code)
    return success_response(data=data, message="Waste report details retrieved.")


@admin_bp.patch("/reports/<int:report_id>/approve")
@jwt_required()
@admin_required
def approve_report(report_id):
    success, data, status_code = ReportManagementService.approve_report(
        report_id,
        g.admin_user.id,
    )
    if not success:
        return error_response(message=data, status_code=status_code)
    return success_response(data=data, message="Report approved.")


@admin_bp.patch("/reports/<int:report_id>/reject")
@jwt_required()
@admin_required
def reject_report(report_id):
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return error_response(message="A JSON object is required.", status_code=400)
    reason = body.get("reason")
    if not isinstance(reason, str) or not reason.strip():
        return error_response(message="A rejection reason is required.", status_code=400)
    success, data, status_code = ReportManagementService.reject_report(
        report_id,
        g.admin_user.id,
        reason,
    )
    if not success:
        return error_response(message=data, status_code=status_code)
    return success_response(data=data, message="Report rejected.")


@admin_bp.patch("/reports/<int:report_id>/status")
@jwt_required()
@admin_required
def update_report_status(report_id):
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return error_response(message="A JSON object is required.", status_code=400)
    status = body.get("status")
    if not isinstance(status, str) or not status.strip():
        return error_response(message="A report status is required.", status_code=400)
    reason = body.get("reason")
    if reason is not None and not isinstance(reason, str):
        return error_response(message="reason must be text.", status_code=400)

    success, data, status_code = ReportManagementService.update_status(
        report_id,
        g.admin_user.id,
        status.strip(),
        reason,
    )
    if not success:
        return error_response(message=data, status_code=status_code)
    return success_response(data=data, message="Report status updated.")


@admin_bp.get("/categories")
@jwt_required()
@admin_required
def admin_categories():
    return success_response(data=WASTE_CATEGORIES, message="Waste categories retrieved.")
