from datetime import datetime, timezone
import secrets
import string
from app.extensions import db


def generate_qr_identifier(prefix="ECO-QR"):
    """
    Generates a cryptographically strong, URL-safe unique token like ECO-QR-A7X9-B2K8-C4N1.
    """
    token_suffix = secrets.token_hex(6).upper()
    # Format into 4-char chunks
    chunks = [token_suffix[i:i + 4] for i in range(0, len(token_suffix), 4)]
    return f"{prefix}-{'-'.join(chunks)}"


class QRCode(db.Model):
    """
    Represents an authorized QR code identifier deployed at a municipal
    collection point, smart bin, or waste report site.
    """
    __tablename__ = "qr_codes"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(
        db.String(64),
        unique=True,
        nullable=False,
        index=True,
        default=generate_qr_identifier,
    )
    label = db.Column(db.String(120), nullable=False)
    qr_type = db.Column(
        db.String(30),
        nullable=False,
        default="Collection Point",
        server_default="Collection Point",
    )

    # Optional geographic location of the physical bin/depot
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    address = db.Column(db.String(255), nullable=True)

    # Optional direct linkage to a specific collection task or report
    collection_task_id = db.Column(
        db.Integer,
        db.ForeignKey("collection_tasks.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
        server_default=db.true(),
        index=True,
    )

    created_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=db.func.current_timestamp(),
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    deactivated_at = db.Column(db.DateTime(timezone=True), nullable=True)

    # Relationships
    collection_task = db.relationship("CollectionTask", backref=db.backref("qr_codes", lazy="dynamic"))
    creator = db.relationship("User", foreign_keys=[created_by])

    def to_dict(self):
        return {
            "id": self.id,
            "code": self.code,
            "label": self.label,
            "qr_type": self.qr_type,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "address": self.address,
            "collection_task_id": self.collection_task_id,
            "task_code": self.collection_task.task_code if self.collection_task else None,
            "is_active": self.is_active,
            "created_by": self.created_by,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "deactivated_at": self.deactivated_at.isoformat() if self.deactivated_at else None,
        }


class QRVerification(db.Model):
    """
    Audit record created whenever a collection worker scans a QR code
    or submits a fallback task code on-site.
    """
    __tablename__ = "qr_verifications"

    id = db.Column(db.Integer, primary_key=True)

    qr_code_id = db.Column(
        db.Integer,
        db.ForeignKey("qr_codes.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    scanned_code = db.Column(db.String(128), nullable=False)

    worker_id = db.Column(
        db.Integer,
        db.ForeignKey("worker_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    assignment_id = db.Column(
        db.Integer,
        db.ForeignKey("assignments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    collection_task_id = db.Column(
        db.Integer,
        db.ForeignKey("collection_tasks.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Verified coordinates from worker device
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    distance_meters = db.Column(db.Float, nullable=True)

    verification_status = db.Column(
        db.String(30),
        nullable=False,
        default="Verified",
        index=True,
    )  # "Verified", "Failed", "Duplicate"

    verification_method = db.Column(
        db.String(30),
        nullable=False,
        default="Camera Scan",
    )  # "Camera Scan", "Manual Entry"

    failure_reason = db.Column(db.String(255), nullable=True)

    verified_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=db.func.current_timestamp(),
        index=True,
    )

    # Relationships
    qr_code = db.relationship("QRCode", backref="verifications")
    worker = db.relationship("WorkerProfile", backref="qr_verifications")
    assignment = db.relationship("Assignment", backref="qr_verifications")
    collection_task = db.relationship("CollectionTask", backref="qr_verifications")

    def to_dict(self):
        return {
            "id": self.id,
            "qr_code_id": self.qr_code_id,
            "scanned_code": self.scanned_code,
            "worker_id": self.worker_id,
            "assignment_id": self.assignment_id,
            "collection_task_id": self.collection_task_id,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "distance_meters": round(self.distance_meters, 1) if self.distance_meters is not None else None,
            "verification_status": self.verification_status,
            "verification_method": self.verification_method,
            "failure_reason": self.failure_reason,
            "verified_at": self.verified_at.isoformat() if self.verified_at else None,
        }

