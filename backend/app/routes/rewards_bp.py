from flask import Blueprint, g
from flask_jwt_extended import jwt_required

from app.extensions import db
from app.models.waste_report import WasteReport
from app.services.reward_service import RewardService
from app.utils.permissions import admin_required, role_required
from app.utils.response import error_response, success_response


rewards_bp = Blueprint("rewards", __name__, url_prefix="/api/v1")


@rewards_bp.get("/resident/rewards")
@jwt_required()
@role_required("resident")
def resident_rewards_summary():
    """
    Returns the points balance, current tier, and transaction history
    for the authenticated resident. Ensures strict resident isolation.
    """
    summary = RewardService.get_resident_summary(g.current_user.id)
    return success_response(
        data=summary,
        message="Resident rewards summary retrieved successfully.",
    )


@rewards_bp.get("/resident/rewards/eligibility/<int:report_id>")
@jwt_required()
@role_required("resident", "admin")
def resident_report_eligibility(report_id):
    """
    Checks the reward eligibility status of a specific waste report
    while enforcing strict resident ownership (or admin access).
    """
    report = db.session.get(WasteReport, report_id)
    if not report:
        return error_response(message="Waste report record not found.", status_code=404)

    if g.current_user.role != "admin" and report.resident_id != g.current_user.id:
        return error_response(message="You do not have permission to view this report's reward eligibility.", status_code=403)

    eligible, reason, report, _ = RewardService.check_report_eligibility(report_id)
    points, base, bonus = (0, 0, 0)
    if report:
        points, base, bonus = RewardService.calculate_points_for_report(report)

    return success_response(
        data={
            "report_id": report_id,
            "is_eligible": eligible,
            "status_message": reason,
            "estimated_points": points,
            "base_points": base,
            "priority_bonus": bonus,
        },
        message="Reward eligibility evaluated.",
    )


@rewards_bp.post("/admin/rewards/award/<int:report_id>")
@jwt_required()
@admin_required
def admin_award_points(report_id):
    """
    Allows administrators to trigger or re-evaluate points for a verified, completed collection.
    Guaranteed idempotent against duplicate awarding.
    """
    success, result, status_code = RewardService.award_points_for_report(report_id)
    if not success:
        return error_response(message=result, status_code=status_code)

    return success_response(
        data=result,
        message=result.get("message", "Reward points processed."),
        status_code=status_code,
    )

