from functools import wraps

from flask import g
from flask_jwt_extended import get_jwt_identity

from app.extensions import db
from app.models.user import User
from app.utils.response import error_response


def parse_jwt_user_id():
    """Safely parse the integer user ID from the active JWT identity."""
    identity = get_jwt_identity()
    try:
        user_id = int(identity)
    except (TypeError, ValueError):
        return None
    return user_id if user_id > 0 else None


def get_active_jwt_user():
    """Load the live, active User row for the authenticated JWT identity."""
    user_id = parse_jwt_user_id()
    if user_id is None:
        return None, error_response(message="Invalid authentication identity.", status_code=401)
    user = db.session.get(User, user_id)
    if not user or not user.is_active:
        return None, error_response(message="Account not found or inactive.", status_code=401)
    return user, None


def active_user_required(fn):
    """Authorize any active authenticated user from live database state."""

    @wraps(fn)
    def wrapped(*args, **kwargs):
        user, error = get_active_jwt_user()
        if error:
            return error
        g.current_user = user
        return fn(*args, **kwargs)

    return wrapped


def role_required(*allowed_roles, denied_message=None):
    """Authorize an active user whose live database role matches allowed_roles."""

    def decorator(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            user, error = get_active_jwt_user()
            if error:
                return error
            if user.role not in allowed_roles:
                return error_response(
                    message=denied_message or "Access denied for your account role.",
                    status_code=403,
                )
            g.current_user = user
            return fn(*args, **kwargs)

        return wrapped

    return decorator


def admin_required(fn):
    """Authorize using the live account record, not a role claim from an old token."""

    @wraps(fn)
    def wrapped(*args, **kwargs):
        user, error = get_active_jwt_user()
        if error:
            return error
        if user.role != "admin":
            return error_response(message="Municipal administrator access required.", status_code=403)

        g.current_user = user
        g.admin_user = user
        return fn(*args, **kwargs)

    return wrapped


def worker_required(fn):
    """Authorize a worker using the live account and worker-profile records."""

    @wraps(fn)
    def wrapped(*args, **kwargs):
        user, error = get_active_jwt_user()
        if error:
            return error
        if user.role != "worker":
            return error_response(message="Collection worker access required.", status_code=403)
        if not user.worker_profile:
            return error_response(message="Worker profile not found.", status_code=403)
        if user.worker_profile.availability_status in {"On Leave", "Inactive"}:
            return error_response(message="Worker profile is unavailable.", status_code=403)

        g.current_user = user
        g.worker_user = user
        g.worker_profile = user.worker_profile
        return fn(*args, **kwargs)

    return wrapped
