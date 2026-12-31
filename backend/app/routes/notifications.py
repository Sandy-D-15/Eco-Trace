from flask import Blueprint, g, jsonify, request
from flask_jwt_extended import jwt_required
from app.services.notification_service import NotificationService
from app.utils.permissions import active_user_required

notifications_bp = Blueprint("notifications", __name__, url_prefix="/api/v1/notifications")


@notifications_bp.route("", methods=["GET"])
@jwt_required()
@active_user_required
def list_notifications():
    """Lists notifications for current authenticated user with pagination."""
    user_id = g.current_user.id
    try:
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 20))
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "page and per_page must be integers."}), 400
    if page < 1 or per_page < 1 or per_page > 100:
        return jsonify({"status": "error", "message": "page must be positive and per_page between 1 and 100."}), 400

    is_read_param = request.args.get("is_read")
    is_read = None
    if is_read_param is not None:
        is_read = is_read_param.lower() in ["true", "1"]

    data = NotificationService.get_user_notifications(
        user_id=user_id,
        is_read=is_read,
        page=page,
        per_page=per_page,
    )
    return jsonify({"status": "success", "data": data}), 200


@notifications_bp.route("/unread-count", methods=["GET"])
@jwt_required()
@active_user_required
def get_unread_count():
    """Returns the total unread notifications count for the current user."""
    count = NotificationService.get_unread_count(g.current_user.id)
    return jsonify({"status": "success", "unread_count": count}), 200


@notifications_bp.route("/<int:notification_id>/read", methods=["PATCH", "POST"])
@jwt_required()
@active_user_required
def mark_notification_read(notification_id):
    """Marks a single notification as read."""
    result, error = NotificationService.mark_as_read(notification_id, g.current_user.id)
    if error:
        return jsonify({"status": "error", "message": error}), 404

    return jsonify({"status": "success", "notification": result}), 200


@notifications_bp.route("/mark-all-read", methods=["POST", "PATCH"])
@jwt_required()
@active_user_required
def mark_all_read():
    """Marks all unread notifications for the current user as read."""
    updated_count = NotificationService.mark_all_as_read(g.current_user.id)
    return jsonify({
        "status": "success",
        "message": f"Marked {updated_count} notifications as read.",
        "count": updated_count,
    }), 200

