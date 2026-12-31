import logging
from datetime import datetime, timezone
from app.extensions import db, socketio
from app.models.notification import Notification
from app.models.user import User

logger = logging.getLogger(__name__)


class NotificationService:
    """
    Centralized service for creating, managing, and delivering
    multi-role notifications across EcoTrace with idempotent event keys.
    """

    @staticmethod
    def create_notification(
        recipient_user_id: int,
        role: str,
        notification_type: str,
        title: str,
        message: str,
        related_entity_type: str = None,
        related_entity_id: int = None,
        delivery_channel: str = "in_app",
        event_key: str = None,
        emit_socket: bool = True,
    ):
        """
        Creates a notification record. If event_key already exists,
        returns the existing notification idempotently without duplicate inserts.
        """
        try:
            if event_key:
                existing = Notification.query.filter_by(event_key=event_key).first()
                if existing:
                    logger.debug(f"[Notification] Idempotent hit for event_key={event_key}")
                    return existing

            notification = Notification(
                recipient_user_id=recipient_user_id,
                role=role,
                notification_type=notification_type,
                title=title,
                message=message,
                related_entity_type=related_entity_type,
                related_entity_id=related_entity_id,
                delivery_channel=delivery_channel,
                event_key=event_key,
                is_read=False,
                created_at=datetime.now(timezone.utc),
            )
            db.session.add(notification)
            db.session.commit()

            if emit_socket and socketio:
                payload = notification.to_dict()
                try:
                    # Emit to private user room
                    socketio.emit("notification_created", payload, room=f"user_{recipient_user_id}")
                    # Role-specific broadcast rooms
                    if role == "admin":
                        socketio.emit("admin_alert", payload, room="admin_alerts")
                    elif role == "worker":
                        socketio.emit("worker_alert", payload, room="worker_alerts")
                except Exception as sock_err:
                    logger.warning(f"[Notification] Socket emit warning: {sock_err}")

            return notification
        except Exception as e:
            db.session.rollback()
            logger.error(f"[Notification] Failed to create notification: {e}")
            return None

    @staticmethod
    def notify_admins(
        notification_type: str,
        title: str,
        message: str,
        related_entity_type: str = None,
        related_entity_id: int = None,
        base_event_key: str = None,
    ):
        """
        Sends an alert notification to all active administrators.
        """
        admins = User.query.filter_by(role="admin", is_active=True).all()
        created = []
        for admin in admins:
            event_key = f"admin_{admin.id}_{base_event_key}" if base_event_key else None
            notif = NotificationService.create_notification(
                recipient_user_id=admin.id,
                role="admin",
                notification_type=notification_type,
                title=title,
                message=message,
                related_entity_type=related_entity_type,
                related_entity_id=related_entity_id,
                event_key=event_key,
            )
            if notif:
                created.append(notif)
        return created

    @staticmethod
    def get_user_notifications(user_id: int, role: str = None, is_read: bool = None, page: int = 1, per_page: int = 20):
        """
        Fetches notifications for a specific user with pagination and optional filters.
        """
        query = Notification.query.filter_by(recipient_user_id=user_id)
        if role:
            query = query.filter_by(role=role)
        if is_read is not None:
            query = query.filter_by(is_read=is_read)

        query = query.order_by(Notification.created_at.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        unread_count = Notification.query.filter_by(recipient_user_id=user_id, is_read=False).count()

        return {
            "notifications": [n.to_dict() for n in pagination.items],
            "total": pagination.total,
            "page": pagination.page,
            "pages": pagination.pages,
            "per_page": pagination.per_page,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev,
            "unread_count": unread_count,
        }

    @staticmethod
    def get_unread_count(user_id: int) -> int:
        """Returns total unread count for user."""
        return Notification.query.filter_by(recipient_user_id=user_id, is_read=False).count()

    @staticmethod
    def mark_as_read(notification_id: int, user_id: int):
        """Marks a single notification as read if it belongs to the user."""
        notif = Notification.query.filter_by(id=notification_id, recipient_user_id=user_id).first()
        if not notif:
            return None, "Notification not found or access denied."

        notif.is_read = True
        notif.read_at = datetime.now(timezone.utc)
        db.session.commit()
        return notif.to_dict(), None

    @staticmethod
    def mark_all_as_read(user_id: int):
        """Marks all unread notifications for a user as read."""
        now = datetime.now(timezone.utc)
        updated = Notification.query.filter_by(recipient_user_id=user_id, is_read=False).update(
            {"is_read": True, "read_at": now}, synchronize_session="fetch"
        )
        db.session.commit()
        return updated

