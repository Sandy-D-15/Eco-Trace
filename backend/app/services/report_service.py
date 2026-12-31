import os
from flask import current_app
from app.extensions import db
from app.models.waste_report import WasteReport
from app.models.waste_media import WasteMedia
from app.models.ai_prediction import AIPrediction
from app.models.user import User
from app.models.report_activity import ReportActivity
from app.services.image_service import ImageService
from app.ai.classifier import waste_classifier, WASTE_CATEGORIES

class ReportService:
    @staticmethod
    def get_categories():
        return WASTE_CATEGORIES

    @staticmethod
    def create_report(user_id, user_role, form_data, file_storage=None):
        """
        Creates a new waste report submitted by a resident.
        Runs AI classification on image if provided.
        """
        if user_role not in ["resident", "admin"]:
            return False, "Only registered residents can submit waste reports.", 403

        user = db.session.get(User, user_id)
        if not user or not user.is_active:
            return False, "User account not found or inactive.", 401

        # Extract & validate fields
        title = str(form_data.get("title", "")).strip()
        description = str(form_data.get("description", "")).strip()
        waste_category = str(form_data.get("waste_category", "")).strip()
        address = str(form_data.get("address", "")).strip() or None
        priority = str(form_data.get("priority", "medium")).strip().lower()

        if not title:
            return False, "Report title is required.", 400
        if len(title) > 150:
            return False, "Report title cannot exceed 150 characters.", 400

        if not waste_category:
            return False, "Waste category is required.", 400
        if waste_category not in WASTE_CATEGORIES:
            return False, f"Invalid waste category. Allowed: {', '.join(WASTE_CATEGORIES)}.", 400

        if priority not in ["low", "medium", "high", "urgent"]:
            priority = "medium"

        # Coordinates
        try:
            latitude = float(form_data.get("latitude"))
            longitude = float(form_data.get("longitude"))
        except (TypeError, ValueError):
            return False, "Valid latitude and longitude coordinates are required.", 400

        if not (-90.0 <= latitude <= 90.0 and -180.0 <= longitude <= 180.0):
            return False, "Latitude must be between -90 and 90, and longitude between -180 and 180.", 400

        # Save image file if attached
        media_info = None
        if file_storage and file_storage.filename:
            success, result_or_err = ImageService.save_report_image(file_storage)
            if not success:
                return False, result_or_err, 400
            media_info = result_or_err

        # Run AI classifier if image was saved
        ai_result = None
        if media_info:
            ai_result = waste_classifier.classify_image(media_info["absolute_path"])

        try:
            report = WasteReport(
                resident_id=user_id,
                title=title,
                description=description or None,
                waste_category=waste_category,
                ai_predicted_category=ai_result.get("predicted_category") if ai_result else None,
                ai_confidence=ai_result.get("confidence") if ai_result else None,
                latitude=latitude,
                longitude=longitude,
                address=address,
                priority=priority,
                status="Pending"
            )
            db.session.add(report)
            db.session.flush()  # Flush to get report.id
            db.session.add(
                ReportActivity(
                    report_id=report.id,
                    actor_id=user_id,
                    action="New report submitted",
                    previous_status=None,
                    new_status="Pending",
                )
            )

            # Attach media record
            if media_info:
                media = WasteMedia(
                    report_id=report.id,
                    file_name=media_info["file_name"],
                    file_path=media_info["file_path"],
                    media_type=media_info["media_type"]
                )
                db.session.add(media)

            # Attach AI prediction record
            if ai_result:
                prediction = AIPrediction(
                    report_id=report.id,
                    predicted_category=ai_result.get("predicted_category"),
                    confidence=ai_result.get("confidence"),
                    model_name=ai_result.get("model_name", "MobileNetV2"),
                    model_version=ai_result.get("model_version", "v1.0"),
                    prediction_status=ai_result.get("prediction_status", "model_unavailable")
                )
                db.session.add(prediction)

            db.session.commit()

            # Resilient intelligent duplicate detection check
            dup_info = None
            detection_status = {
                "status": "unavailable",
                "message": "Duplicate detection could not be completed.",
            }
            try:
                from app.services.duplicate_detection_service import DuplicateDetectionService
                dup_ok, dup_data, _ = DuplicateDetectionService.check_report_for_duplicates(report.id)
                if dup_ok:
                    dup_info = dup_data
                    detection_status = {"status": "completed", "message": None}
                else:
                    current_app.logger.error(
                        "Duplicate detection unavailable for saved report %s: %s",
                        report.id,
                        dup_data,
                    )
            except Exception as dup_err:
                current_app.logger.exception(
                    "Duplicate detection failed for saved report %s: %s",
                    report.id,
                    dup_err,
                )

            report_dict = report.to_dict()
            if ai_result and report_dict.get("ai_prediction"):
                report_dict["ai_prediction"].update({
                    key: ai_result[key]
                    for key in (
                        "candidate_category",
                        "manual_category_required",
                        "supported_categories",
                        "unsupported_categories",
                        "available_categories",
                        "details",
                    )
                    if key in ai_result
                })
            if dup_info:
                report_dict["duplicate_summary"] = dup_info
            report_dict["duplicate_detection"] = detection_status

            # Automated notification triggers
            try:
                from app.services.notification_service import NotificationService
                NotificationService.create_notification(
                    recipient_user_id=user_id,
                    role=user_role,
                    notification_type="report_submitted",
                    title="Waste Report Submitted",
                    message=f"Your waste report #{report.report_code} ({report.waste_category}) has been submitted and is under review.",
                    related_entity_type="waste_report",
                    related_entity_id=report.id,
                    event_key=f"report_submitted_{report.id}",
                )
                loc_str = report.address or (f"{round(report.latitude, 4)}, {round(report.longitude, 4)}" if report.latitude else "coordinates")
                NotificationService.notify_admins(
                    notification_type="report_submitted",
                    title="New Waste Report Received",
                    message=f"New report #{report.report_code} ({report.waste_category}) submitted at {loc_str}.",
                    related_entity_type="waste_report",
                    related_entity_id=report.id,
                    base_event_key=f"report_new_{report.id}",
                )
            except Exception as notif_err:
                current_app.logger.warning(f"Failed to emit notifications for report {report.id}: {notif_err}")

            return True, report_dict, 201

        except Exception as e:
            db.session.rollback()
            return False, f"Failed to save report: {str(e)}", 500

    @staticmethod
    def get_user_reports(user_id, user_role, status_filter=None, page=1, per_page=20):
        """Returns paginated reports for the current resident."""
        query = WasteReport.query
        if user_role != "admin":
            query = query.filter_by(resident_id=user_id)

        if status_filter and status_filter.lower() != "all":
            query = query.filter(WasteReport.status.ilike(status_filter))

        query = query.order_by(WasteReport.created_at.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)

        return {
            "reports": [r.to_dict() for r in pagination.items],
            "total": pagination.total,
            "page": pagination.page,
            "pages": pagination.pages,
            "per_page": pagination.per_page
        }

    @staticmethod
    def get_report_by_id(report_id, user_id, user_role):
        """Fetches a single report with ownership verification."""
        report = db.session.get(WasteReport, report_id)
        if not report:
            return None, "Waste report not found.", 404

        # Residents can only view their own reports
        if user_role not in ["admin", "worker"] and report.resident_id != user_id:
            return None, "You do not have permission to view this report.", 403

        return report.to_dict(), None, 200

    @staticmethod
    def update_report(report_id, user_id, user_role, update_data):
        """Allows a resident to edit their report if it is still Pending."""
        report = db.session.get(WasteReport, report_id)
        if not report:
            return False, "Waste report not found.", 404

        if user_role != "admin" and report.resident_id != user_id:
            return False, "You do not have permission to edit this report.", 403

        if report.status not in ["Pending", "Under Review"]:
            return False, f"Report cannot be modified because it is already '{report.status}'.", 400

        # Update allowed fields
        if "title" in update_data:
            title = str(update_data["title"]).strip()
            if not title:
                return False, "Title cannot be empty.", 400
            report.title = title

        if "description" in update_data:
            report.description = str(update_data["description"]).strip()

        if "waste_category" in update_data:
            cat = str(update_data["waste_category"]).strip()
            if cat not in WASTE_CATEGORIES:
                return False, f"Invalid waste category. Allowed: {', '.join(WASTE_CATEGORIES)}.", 400
            report.waste_category = cat

        if "priority" in update_data:
            prio = str(update_data["priority"]).strip().lower()
            if prio in ["low", "medium", "high", "urgent"]:
                report.priority = prio

        if "address" in update_data:
            report.address = str(update_data["address"]).strip() or None

        try:
            db.session.commit()
            return True, report.to_dict(), 200
        except Exception as e:
            db.session.rollback()
            return False, f"Failed to update report: {str(e)}", 500

    @staticmethod
    def delete_report(report_id, user_id, user_role):
        """Allows a resident to delete their report if still Pending."""
        report = db.session.get(WasteReport, report_id)
        if not report:
            return False, "Waste report not found.", 404

        if user_role != "admin" and report.resident_id != user_id:
            return False, "You do not have permission to delete this report.", 403

        if report.status != "Pending":
            return False, f"Cannot delete a report that is already '{report.status}'.", 400

        try:
            # Delete media files from disk if any
            for media in report.media:
                media_full_path = os.path.join(current_app.config['UPLOAD_FOLDER'], media.file_path)
                if os.path.exists(media_full_path):
                    try:
                        os.remove(media_full_path)
                    except OSError:
                        pass

            db.session.delete(report)
            db.session.commit()
            return True, "Report deleted successfully.", 200
        except Exception as e:
            db.session.rollback()
            return False, f"Failed to delete report: {str(e)}", 500
