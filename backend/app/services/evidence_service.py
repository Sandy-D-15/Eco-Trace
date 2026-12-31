import os
import secrets
from decimal import Decimal, InvalidOperation

from flask import current_app
from PIL import Image, UnidentifiedImageError
from werkzeug.utils import secure_filename

from app.extensions import db
from app.models.assignment import Assignment
from app.models.collection_activity import CollectionActivity
from app.models.collection_evidence import CollectionEvidence


class EvidenceService:
    ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
    ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}

    @classmethod
    def submit(cls, assignment_id, worker_profile_id, form, files):
        assignment = Assignment.query.filter_by(
            id=assignment_id,
            worker_id=worker_profile_id,
        ).with_for_update().first()
        if not assignment:
            return False, "Assignment not found.", 404
        if assignment.assignment_status != "In Progress":
            return False, "Evidence can only be submitted for an in-progress assignment.", 409
        if CollectionEvidence.query.filter_by(assignment_id=assignment.id).first():
            return False, "Evidence has already been submitted for this assignment.", 409

        before = files.get("before_image")
        after = files.get("after_image")
        if not before or not after or not before.filename or not after.filename:
            return False, "Before and after photos are required.", 400
        for upload in (before, after):
            name = secure_filename(upload.filename)
            extension = name.rsplit(".", 1)[-1].lower() if "." in name else ""
            if not name or extension not in cls.ALLOWED_EXTENSIONS:
                return False, "Evidence photos must be JPG, PNG, or WebP images.", 400
            upload.stream.seek(0, os.SEEK_END)
            file_size = upload.stream.tell()
            upload.stream.seek(0)
            if file_size == 0 or file_size > 5 * 1024 * 1024:
                return False, "Each evidence photo must be non-empty and at most 5 MB.", 400
            try:
                image = Image.open(upload.stream)
                image.verify()
                if image.format not in cls.ALLOWED_FORMATS:
                    return False, "Evidence photos must be valid JPG, PNG, or WebP images.", 400
                upload.stream.seek(0)
            except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
                return False, "Evidence photos must be valid JPG, PNG, or WebP images.", 400

        try:
            quantity = Decimal(str(form.get("collected_quantity")))
            if not quantity.is_finite() or quantity <= 0:
                raise InvalidOperation
        except (InvalidOperation, TypeError, ValueError):
            return False, "collected_quantity must be a positive number.", 400
        unit = str(form.get("quantity_unit", "")).strip()
        if not unit or len(unit) > 20:
            return False, "A quantity_unit of at most 20 characters is required.", 400
        notes = str(form.get("notes", "")).strip() or None
        if notes and len(notes) > 2000:
            return False, "Evidence notes cannot exceed 2000 characters.", 400

        try:
            latitude = cls._coordinate(form.get("latitude"), -90, 90, "latitude")
            longitude = cls._coordinate(form.get("longitude"), -180, 180, "longitude")
        except ValueError as error:
            return False, str(error), 400

        directory = os.path.join(current_app.config["UPLOAD_FOLDER"], "collection-evidence")
        relative_paths = []
        saved_paths = []
        try:
            os.makedirs(directory, exist_ok=True)
            for upload in (before, after):
                extension = secure_filename(upload.filename).rsplit(".", 1)[-1].lower()
                filename = f"{secrets.token_urlsafe(24)}.{extension}"
                target = os.path.join(directory, filename)
                upload.save(target)
                saved_paths.append(target)
                relative_paths.append(os.path.join("collection-evidence", filename))

            evidence = CollectionEvidence(
                assignment_id=assignment.id,
                before_image_path=relative_paths[0].replace("\\", "/"),
                after_image_path=relative_paths[1].replace("\\", "/"),
                collected_quantity=quantity,
                quantity_unit=unit,
                notes=notes,
                latitude=latitude,
                longitude=longitude,
            )
            previous_task_status = assignment.collection_request.status
            assignment.assignment_status = "Collected"
            assignment.collection_request.status = "Collected"
            assignment.collection_request.collected_at = evidence.submitted_at
            assignment.collection_request.evidence_photo_path = evidence.after_image_path
            db.session.add(evidence)
            db.session.flush()
            db.session.add(
                CollectionActivity(
                    collection_request_id=assignment.collection_request_id,
                    assignment_id=assignment.id,
                    actor_id=assignment.worker.user_id,
                    action="Collection evidence submitted",
                    previous_status=previous_task_status,
                    new_status="Collected",
                )
            )
            db.session.commit()
        except Exception:
            db.session.rollback()
            for path in saved_paths:
                if os.path.exists(path):
                    try:
                        os.remove(path)
                    except OSError:
                        current_app.logger.exception(
                            "Failed to clean up uncommitted evidence image %s",
                            path,
                        )
            current_app.logger.exception("Failed to save evidence for assignment %s", assignment_id)
            return False, "Collection evidence could not be saved.", 500
        return True, evidence.to_dict(), 201

    @staticmethod
    def _coordinate(value, minimum, maximum, field):
        if value in (None, ""):
            return None
        try:
            coordinate = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"{field} must be a valid coordinate.") from None
        if not minimum <= coordinate <= maximum:
            raise ValueError(f"{field} is outside its valid range.")
        return coordinate
