from datetime import datetime, timezone
import math
from flask import current_app
from sqlalchemy import or_

from app.extensions import db
from app.models.assignment import Assignment
from app.models.collection_task import CollectionTask
from app.models.qr_code import QRCode, QRVerification, generate_qr_identifier
from app.models.waste_report import WasteReport
from app.models.worker_profile import WorkerProfile
from app.services.route_engine import RouteEngine


class QRService:
    """
    Manages server-controlled QR code generation, lifecycle management,
    and cryptographic worker arrival verification on-site.
    """

    DEFAULT_PROXIMITY_METERS = 500.0

    @classmethod
    def get_max_proximity_meters(cls):
        try:
            return float(current_app.config.get("QR_VERIFICATION_MAX_DISTANCE_METERS", cls.DEFAULT_PROXIMITY_METERS))
        except (RuntimeError, ValueError, TypeError):
            return cls.DEFAULT_PROXIMITY_METERS

    @classmethod
    def create_qr_code(cls, admin_id, payload):
        """
        Generates and registers a new unique QR code in the system.
        """
        label = (payload.get("label") or "").strip()
        if not label:
            return False, "Label is required for the QR code.", 400

        qr_type = payload.get("qr_type", "Collection Point")
        lat = payload.get("latitude")
        lon = payload.get("longitude")
        address = (payload.get("address") or "").strip() or None
        collection_task_id = payload.get("collection_task_id")

        if lat is not None:
            try:
                lat = float(lat)
                if not -90.0 <= lat <= 90.0:
                    return False, "Latitude must be between -90 and 90.", 400
            except (ValueError, TypeError):
                return False, "Invalid latitude value.", 400

        if lon is not None:
            try:
                lon = float(lon)
                if not -180.0 <= lon <= 180.0:
                    return False, "Longitude must be between -180 and 180.", 400
            except (ValueError, TypeError):
                return False, "Invalid longitude value.", 400

        if collection_task_id is not None:
            if isinstance(collection_task_id, bool):
                return False, "collection_task_id must be an integer.", 400
            try:
                collection_task_id = int(collection_task_id)
            except (ValueError, TypeError):
                return False, "collection_task_id must be an integer.", 400
            task = db.session.get(CollectionTask, collection_task_id)
            if not task:
                return False, "Referenced collection task not found.", 404
            # Auto-inherit coordinates from task/report if not explicitly given
            if lat is None and task.report and task.report.latitude is not None:
                lat = task.report.latitude
                lon = task.report.longitude
                address = address or task.report.address

        qr = QRCode(
            code=generate_qr_identifier(),
            label=label,
            qr_type=qr_type,
            latitude=lat,
            longitude=lon,
            address=address,
            collection_task_id=collection_task_id,
            created_by=admin_id,
            is_active=True,
        )

        try:
            db.session.add(qr)
            db.session.commit()
            return True, qr.to_dict(), 201
        except Exception as e:
            db.session.rollback()
            current_app.logger.exception("Failed to create QR code: %s", e)
            return False, "Failed to create QR code.", 500

    @classmethod
    def list_qr_codes(cls, search=None, qr_type=None, is_active=None, page=1, per_page=20):
        """Lists QR codes with optional search, type filter, and pagination."""
        query = QRCode.query

        if search:
            s = f"%{search.strip()}%"
            query = query.filter(or_(QRCode.label.ilike(s), QRCode.code.ilike(s), QRCode.address.ilike(s)))

        if qr_type and qr_type.lower() != "all":
            query = query.filter(QRCode.qr_type == qr_type)

        if is_active is not None:
            query = query.filter(QRCode.is_active.is_(is_active))

        query = query.order_by(QRCode.created_at.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)

        return {
            "items": [item.to_dict() for item in pagination.items],
            "total": pagination.total,
            "page": pagination.page,
            "pages": pagination.pages,
            "per_page": pagination.per_page,
        }

    @classmethod
    def get_qr_code(cls, qr_id):
        qr = db.session.get(QRCode, qr_id)
        return qr.to_dict() if qr else None

    @classmethod
    def update_qr_status(cls, qr_id, is_active):
        qr = db.session.get(QRCode, qr_id)
        if not qr:
            return False, "QR code not found.", 404

        qr.is_active = bool(is_active)
        if not qr.is_active:
            qr.deactivated_at = datetime.now(timezone.utc)
        else:
            qr.deactivated_at = None

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            return False, "Failed to update QR code status.", 500
        return True, qr.to_dict(), 200

    @classmethod
    def regenerate_qr_code(cls, qr_id, admin_id):
        """Regenerates a new unique identifier for an existing QR location."""
        qr = db.session.get(QRCode, qr_id)
        if not qr:
            return False, "QR code not found.", 404

        old_code = qr.code
        qr.code = generate_qr_identifier()
        qr.is_active = True
        qr.deactivated_at = None
        qr.updated_at = datetime.now(timezone.utc)

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            return False, "Failed to regenerate QR code.", 500
        current_app.logger.info("QR code %s regenerated to %s by admin %s", old_code, qr.code, admin_id)
        return True, qr.to_dict(), 200

    @classmethod
    def verify_worker_qr(cls, worker_profile_id, payload):
        """
        Validates worker arrival on-site by comparing the scanned token or manual code
        against authorized QR codes or assignment task codes, checking worker assignment,
        verifying active status, and testing GPS proximity.
        """
        scanned_code = (payload.get("qr_code") or payload.get("code") or "").strip()
        if not scanned_code:
            return False, "QR code or task code content is required.", 400

        raw_assignment_id = payload.get("assignment_id")
        if raw_assignment_id in (None, "") or isinstance(raw_assignment_id, bool):
            return False, "assignment_id is required for verification.", 400
        try:
            assignment_id = int(raw_assignment_id)
        except (ValueError, TypeError):
            return False, "assignment_id must be a valid integer.", 400

        raw_lat = payload.get("latitude")
        raw_lon = payload.get("longitude")
        worker_lat = None
        worker_lon = None
        if raw_lat is not None or raw_lon is not None:
            if raw_lat is None or raw_lon is None:
                return False, "Both latitude and longitude must be provided together.", 400
            try:
                worker_lat = float(raw_lat)
                worker_lon = float(raw_lon)
                if not (math.isfinite(worker_lat) and math.isfinite(worker_lon)):
                    raise ValueError
                if not (-90.0 <= worker_lat <= 90.0 and -180.0 <= worker_lon <= 180.0):
                    return False, "Worker GPS coordinates are out of valid range.", 400
            except (ValueError, TypeError):
                return False, "latitude and longitude must be valid numeric coordinates.", 400

        # 1. Fetch assignment and verify ownership
        assignment = db.session.get(Assignment, assignment_id)
        if not assignment:
            return False, "Assignment record not found.", 404

        if assignment.worker_id != worker_profile_id:
            return False, "Unauthorized: this assignment belongs to another worker.", 403

        if assignment.assignment_status not in {"In Progress", "Accepted"}:
            return False, (
                f"Assignment cannot be verified in '{assignment.assignment_status}' status. "
                "It must be 'Accepted' or 'In Progress'."
            ), 400

        task = assignment.collection_request
        if not task:
            return False, "Linked collection task record not found.", 404

        # 2. Check if already verified (Idempotency)
        existing_verification = QRVerification.query.filter_by(
            assignment_id=assignment.id,
            verification_status="Verified",
        ).first()

        if existing_verification:
            return True, {
                "verified": True,
                "already_verified": True,
                "verification": existing_verification.to_dict(),
                "message": "Collection site has already been verified for this assignment.",
            }, 200

        # 3. Resolve QR code or manual fallback code
        qr_match = QRCode.query.filter_by(code=scanned_code).first()
        is_manual_fallback = False
        target_lat = None
        target_lon = None

        if qr_match:
            if not qr_match.is_active:
                cls._record_attempt(
                    qr_code_id=qr_match.id,
                    scanned_code=scanned_code,
                    worker_id=worker_profile_id,
                    assignment_id=assignment.id,
                    task_id=task.id,
                    status="Failed",
                    method="Camera Scan",
                    reason="Scanned QR code has been deactivated by administration.",
                    lat=worker_lat,
                    lon=worker_lon,
                )
                return False, "This QR code has been deactivated by administration.", 400

            # If QR is tied to a specific task, ensure it matches
            if qr_match.collection_task_id and qr_match.collection_task_id != task.id:
                cls._record_attempt(
                    qr_code_id=qr_match.id,
                    scanned_code=scanned_code,
                    worker_id=worker_profile_id,
                    assignment_id=assignment.id,
                    task_id=task.id,
                    status="Failed",
                    method="Camera Scan",
                    reason="QR code is registered for a different collection task.",
                    lat=worker_lat,
                    lon=worker_lon,
                )
                return False, "This QR code belongs to a different collection point or task.", 400

            target_lat = qr_match.latitude if qr_match.latitude is not None else (task.report.latitude if task.report else None)
            target_lon = qr_match.longitude if qr_match.longitude is not None else (task.report.longitude if task.report else None)

        else:
            # Check manual task code or report code fallback
            code_upper = scanned_code.upper()
            if code_upper in (task.task_code.upper(), getattr(task.report, "report_code", "").upper()):
                is_manual_fallback = True
                target_lat = task.report.latitude if task.report else None
                target_lon = task.report.longitude if task.report else None
            else:
                cls._record_attempt(
                    qr_code_id=None,
                    scanned_code=scanned_code,
                    worker_id=worker_profile_id,
                    assignment_id=assignment.id,
                    task_id=task.id,
                    status="Failed",
                    method="Manual Entry" if len(scanned_code) < 30 else "Camera Scan",
                    reason="Invalid QR code or unrecognized task code.",
                    lat=worker_lat,
                    lon=worker_lon,
                )
                return False, "Invalid or unrecognized QR / Task code.", 400

        # 4. Proximity Check
        distance_meters = None
        if target_lat is not None and target_lon is not None:
            if worker_lat is None or worker_lon is None:
                reason = "Live device GPS coordinates (latitude, longitude) are required for on-site QR verification."
                cls._record_attempt(
                    qr_code_id=qr_match.id if qr_match else None,
                    scanned_code=scanned_code,
                    worker_id=worker_profile_id,
                    assignment_id=assignment.id,
                    task_id=task.id,
                    status="Failed",
                    method="Manual Entry" if is_manual_fallback else "Camera Scan",
                    reason=reason,
                )
                return False, reason, 400
            t_lat = float(target_lat)
            t_lon = float(target_lon)
            distance_meters = RouteEngine.haversine_distance_meters(worker_lat, worker_lon, t_lat, t_lon)

            max_tol = cls.get_max_proximity_meters()
            if distance_meters > max_tol:
                reason = f"Location mismatch: Worker is {distance_meters:.0f}m away (allowed tolerance: {max_tol:.0f}m)."
                cls._record_attempt(
                    qr_code_id=qr_match.id if qr_match else None,
                    scanned_code=scanned_code,
                    worker_id=worker_profile_id,
                    assignment_id=assignment.id,
                    task_id=task.id,
                    status="Failed",
                    method="Manual Entry" if is_manual_fallback else "Camera Scan",
                    reason=reason,
                    lat=worker_lat,
                    lon=worker_lon,
                    distance=distance_meters,
                )
                return False, reason, 400

        # 5. Record Successful Verification
        verification = cls._record_attempt(
            qr_code_id=qr_match.id if qr_match else None,
            scanned_code=scanned_code,
            worker_id=worker_profile_id,
            assignment_id=assignment.id,
            task_id=task.id,
            status="Verified",
            method="Manual Entry" if is_manual_fallback else "Camera Scan",
            reason=None,
            lat=worker_lat,
            lon=worker_lon,
            distance=distance_meters,
        )

        return True, {
            "verified": True,
            "already_verified": False,
            "verification": verification.to_dict(),
            "message": "On-site collection verification successful.",
        }, 200

    @classmethod
    def _record_attempt(
        cls,
        qr_code_id,
        scanned_code,
        worker_id,
        assignment_id,
        task_id,
        status,
        method,
        reason,
        lat=None,
        lon=None,
        distance=None,
    ):
        v = QRVerification(
            qr_code_id=qr_code_id,
            scanned_code=scanned_code,
            worker_id=worker_id,
            assignment_id=assignment_id,
            collection_task_id=task_id,
            verification_status=status,
            verification_method=method,
            failure_reason=reason,
            latitude=float(lat) if lat is not None else None,
            longitude=float(lon) if lon is not None else None,
            distance_meters=distance,
            verified_at=datetime.now(timezone.utc),
        )
        db.session.add(v)
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
        return v

    @classmethod
    def list_verifications(cls, page=1, per_page=20, status=None, worker_id=None):
        query = QRVerification.query

        if status:
            query = query.filter(QRVerification.verification_status == status)

        if worker_id:
            query = query.filter(QRVerification.worker_id == worker_id)

        query = query.order_by(QRVerification.verified_at.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)

        return {
            "items": [item.to_dict() for item in pagination.items],
            "total": pagination.total,
            "page": pagination.page,
            "pages": pagination.pages,
            "per_page": pagination.per_page,
        }
