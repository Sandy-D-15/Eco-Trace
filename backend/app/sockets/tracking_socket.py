from flask import request
from flask_jwt_extended import decode_token
from flask_socketio import disconnect, emit, join_room, leave_room

from app.extensions import db, socketio
from app.models.user import User
from app.services.tracking_service import TrackingService


def register_socket_handlers():
    """Registers real-time fleet tracking Socket.IO event handlers."""

    @socketio.on("connect")
    def handle_connect(auth=None):
        """
        Validates client connection. Supports token passed in the connection
        handshake auth object or falls back to an explicit 'authenticate' event.
        """
        token = None
        if isinstance(auth, dict) and "token" in auth:
            token = auth["token"]
        elif request.args.get("token"):
            token = request.args.get("token")

        if token:
            try:
                claims = decode_token(token)
                user_id = claims.get("sub")
                user = db.session.get(User, user_id)
                if user and user.is_active:
                    join_room(f"user_{user.id}")
                    if user.role == "admin":
                        join_room("admin_fleet")
                        join_room("admin_alerts")
                        emit("authenticated", {"status": "ok", "role": "admin", "room": "admin_fleet", "rooms": ["admin_fleet", "admin_alerts", f"user_{user.id}"]})
                        return
                    elif user.role == "worker":
                        join_room("worker_alerts")
                        emit("authenticated", {"status": "ok", "role": "worker", "rooms": ["worker_alerts", f"user_{user.id}"]})
                        return
                    else:
                        emit("authenticated", {"status": "ok", "role": user.role, "rooms": [f"user_{user.id}"]})
                        return
            except Exception:
                pass

        # Connected unauthenticated; client should emit 'authenticate'
        emit("connected", {"status": "connected", "message": "Please authenticate with token."})

    @socketio.on("authenticate")
    def handle_authenticate(data):
        """Authenticates client socket session with JWT token."""
        if not isinstance(data, dict) or not data.get("token"):
            emit("auth_error", {"message": "Token is required."})
            return

        token = data["token"]
        try:
            claims = decode_token(token)
            user_id = claims.get("sub")
            user = db.session.get(User, user_id)
            if not user or not user.is_active:
                emit("auth_error", {"message": "User not found or inactive."})
                disconnect()
                return

            join_room(f"user_{user.id}")
            if user.role == "admin":
                join_room("admin_fleet")
                join_room("admin_alerts")
                emit("authenticated", {"status": "ok", "role": "admin", "room": "admin_fleet", "rooms": ["admin_fleet", "admin_alerts", f"user_{user.id}"]})
            elif user.role == "worker":
                join_room("worker_alerts")
                emit("authenticated", {"status": "ok", "role": "worker", "rooms": ["worker_alerts", f"user_{user.id}"]})
            else:
                emit("authenticated", {"status": "ok", "role": user.role, "rooms": [f"user_{user.id}"]})
        except Exception as e:
            emit("auth_error", {"message": f"Invalid token: {str(e)}"})
            disconnect()

    @socketio.on("worker_location_update")
    def handle_socket_worker_location(data):
        """Allows workers connected via WebSocket to emit location updates."""
        if not isinstance(data, dict):
            emit("error", {"message": "Data must be a JSON object."})
            return

        token = data.get("token")
        if not token:
            emit("error", {"message": "Authentication token required in payload."})
            return

        try:
            claims = decode_token(token)
            user_id = int(claims.get("sub"))
            user = db.session.get(User, user_id)
            if (
                not user
                or not user.is_active
                or user.role != "worker"
                or not user.worker_profile
                or user.worker_profile.availability_status in {"On Leave", "Inactive"}
            ):
                emit("error", {"message": "Only active workers may broadcast locations."})
                return

            success, result, status_code = TrackingService.record_location(
                worker_user_id=user.id,
                worker_profile_id=user.worker_profile.id,
                data=data,
            )

            if success:
                emit("location_ack", {"status": "success", "data": result})
            else:
                emit("error", {"message": result, "code": status_code})
        except Exception as e:
            emit("error", {"message": f"Location processing failed: {str(e)}"})

    @socketio.on("disconnect")
    def handle_disconnect():
        leave_room("admin_fleet")

