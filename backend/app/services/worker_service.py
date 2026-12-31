import re
import secrets
from datetime import date, datetime, timezone

from sqlalchemy import or_

from app.extensions import db
from app.models.assignment import Assignment
from app.models.user import User
from app.models.worker_profile import WorkerProfile


class WorkerService:
    EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    PHONE_PATTERN = re.compile(r"^[+0-9().\-\s]{7,20}$")

    @staticmethod
    def _parse_date(value, field):
        if value in (None, ""):
            return None
        try:
            return date.fromisoformat(value)
        except (TypeError, ValueError):
            raise ValueError(f"{field} must use YYYY-MM-DD format.") from None

    @classmethod
    def _serialize(cls, profile):
        result = profile.to_dict()
        active = Assignment.query.filter(
            Assignment.worker_id == profile.id,
            Assignment.assignment_status.in_(Assignment.ACTIVE_STATUSES),
        ).count()
        result["active_assignments"] = active
        return result

    @classmethod
    def list_workers(cls, search="", status="all", page=1, per_page=20):
        query = WorkerProfile.query.join(User)
        if search:
            pattern = f"%{search.strip()}%"
            query = query.filter(
                or_(
                    WorkerProfile.employee_code.ilike(pattern),
                    User.full_name.ilike(pattern),
                    User.email.ilike(pattern),
                    User.phone.ilike(pattern),
                )
            )
        if status != "all":
            if status not in WorkerProfile.AVAILABILITY_STATUSES:
                raise ValueError("Invalid worker availability status.")
            query = query.filter(WorkerProfile.availability_status == status)
        pagination = query.order_by(WorkerProfile.id.desc()).paginate(
            page=page,
            per_page=per_page,
            error_out=False,
        )
        return {
            "workers": [cls._serialize(profile) for profile in pagination.items],
            "total": pagination.total,
            "page": pagination.page,
            "pages": pagination.pages,
            "per_page": pagination.per_page,
        }

    @staticmethod
    def list_unprofiled_workers():
        users = User.query.filter(
            User.role == "worker",
            ~User.worker_profile.has(),
        ).all()
        return [user.to_dict() for user in users]

    @classmethod
    def create_profile_for_existing_user(cls, user_id, payload):
        user = db.session.get(User, user_id)
        if not user or user.role != "worker":
            return False, "Existing worker account not found.", 404
        if user.worker_profile:
            return False, "Worker profile already exists.", 409
        try:
            joining_date = cls._parse_date(payload.get("joining_date"), "joining_date")
        except ValueError as error:
            return False, str(error), 400
        profile = WorkerProfile(
            user_id=user.id,
            employee_code=cls._new_employee_code(),
            department=str(payload.get("department", "")).strip() or None,
            designation=str(payload.get("designation", "")).strip() or None,
            joining_date=joining_date,
            availability_status="Available" if user.is_active else "Inactive",
        )
        db.session.add(profile)
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return True, cls._serialize(profile), 201

    @classmethod
    def get_worker(cls, profile_id):
        profile = db.session.get(WorkerProfile, profile_id)
        return cls._serialize(profile) if profile else None

    @classmethod
    def create_worker(cls, payload):
        full_name = str(payload.get("full_name", "")).strip()
        email = str(payload.get("email", "")).strip().lower()
        phone = str(payload.get("phone", "")).strip() or None
        password = payload.get("password")
        if not full_name or len(full_name) > 120:
            return False, "A worker name of at most 120 characters is required.", 400
        if not cls.EMAIL_PATTERN.fullmatch(email) or len(email) > 150:
            return False, "A valid email address is required.", 400
        if phone and not cls.PHONE_PATTERN.fullmatch(phone):
            return False, "Phone number format is invalid.", 400
        if not isinstance(password, str) or len(password) < 8:
            return False, "Password must contain at least 8 characters.", 400
        if User.query.filter_by(email=email).first():
            return False, "An account with this email already exists.", 409

        try:
            joining_date = cls._parse_date(payload.get("joining_date"), "joining_date")
        except ValueError as error:
            return False, str(error), 400

        user = User(
            full_name=full_name,
            email=email,
            phone=phone,
            role="worker",
            is_active=True,
        )
        user.set_password(password)
        db.session.add(user)
        try:
            db.session.flush()
            profile = WorkerProfile(
                user_id=user.id,
                employee_code=cls._new_employee_code(),
                department=str(payload.get("department", "")).strip() or None,
                designation=str(payload.get("designation", "")).strip() or None,
                joining_date=joining_date,
                availability_status="Available",
            )
            db.session.add(profile)
            db.session.commit()
        except Exception:
            db.session.rollback()
            if User.query.filter_by(email=email).first():
                return False, "An account with this email already exists.", 409
            raise
        return True, cls._serialize(profile), 201

    @staticmethod
    def _new_employee_code():
        date_code = datetime.now(timezone.utc).strftime("%Y%m%d")
        while True:
            code = f"WRK-{date_code}-{secrets.token_hex(2).upper()}"
            if not WorkerProfile.query.filter_by(employee_code=code).first():
                return code

    @classmethod
    def update_worker(cls, profile_id, payload):
        profile = db.session.get(WorkerProfile, profile_id)
        if not profile:
            return False, "Worker not found.", 404
        user = profile.user
        full_name = payload.get("full_name", user.full_name)
        email = str(payload.get("email", user.email)).strip().lower()
        phone = str(payload.get("phone", user.phone or "")).strip() or None
        if not isinstance(full_name, str) or not full_name.strip() or len(full_name.strip()) > 120:
            return False, "A worker name of at most 120 characters is required.", 400
        if not cls.EMAIL_PATTERN.fullmatch(email) or len(email) > 150:
            return False, "A valid email address is required.", 400
        duplicate = User.query.filter(User.email == email, User.id != user.id).first()
        if duplicate:
            return False, "An account with this email already exists.", 409
        if phone and not cls.PHONE_PATTERN.fullmatch(phone):
            return False, "Phone number format is invalid.", 400
        if "joining_date" in payload:
            try:
                profile.joining_date = cls._parse_date(payload["joining_date"], "joining_date")
            except ValueError as error:
                return False, str(error), 400

        user.full_name = full_name.strip()
        user.email = email
        user.phone = phone
        profile.department = str(payload.get("department", profile.department or "")).strip() or None
        profile.designation = str(payload.get("designation", profile.designation or "")).strip() or None
        profile.updated_at = datetime.now(timezone.utc)
        db.session.commit()
        return True, cls._serialize(profile), 200

    @classmethod
    def update_status(cls, profile_id, status):
        profile = db.session.get(WorkerProfile, profile_id)
        if not profile:
            return False, "Worker not found.", 404
        if status not in WorkerProfile.AVAILABILITY_STATUSES:
            return False, "Invalid worker availability status.", 400
        has_active_assignment = Assignment.query.filter(
            Assignment.worker_id == profile.id,
            Assignment.assignment_status.in_(Assignment.ACTIVE_STATUSES),
        ).first()
        if status in {"Inactive", "On Leave"} and has_active_assignment:
            return False, "Worker has active assignments and cannot be made unavailable.", 409
        if status == "Available" and has_active_assignment:
            return False, "Worker has active assignments and cannot be made available.", 409
        profile.availability_status = status
        profile.user.is_active = status != "Inactive"
        profile.updated_at = datetime.now(timezone.utc)
        db.session.commit()
        return True, cls._serialize(profile), 200

    @classmethod
    def worker_profile_for_user(cls, user_id):
        profile = WorkerProfile.query.filter_by(user_id=user_id).first()
        return cls._serialize(profile) if profile else None
