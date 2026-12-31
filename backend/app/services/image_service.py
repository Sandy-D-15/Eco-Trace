import os
from flask import current_app
from app.utils.file_validation import validate_image_file, generate_unique_filename

class ImageService:
    @staticmethod
    def save_report_image(file_storage):
        """
        Validates and saves an uploaded image file for a waste report.
        Returns: (success: bool, result_or_error: dict or str)
        """
        is_valid, error = validate_image_file(file_storage)
        if not is_valid:
            return False, error

        # Target directory: <UPLOAD_FOLDER>/reports
        reports_upload_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], 'reports')
        os.makedirs(reports_upload_dir, exist_ok=True)

        original_filename = file_storage.filename
        unique_filename = generate_unique_filename(original_filename)
        dest_path = os.path.join(reports_upload_dir, unique_filename)

        # Save to disk
        file_storage.seek(0)
        file_storage.save(dest_path)

        # Determine media type
        ext = unique_filename.rsplit('.', 1)[1].lower()
        media_type = f"image/{'jpeg' if ext in ['jpg', 'jpeg'] else ext}"

        relative_path = os.path.join('reports', unique_filename).replace('\\', '/')

        return True, {
            "file_name": original_filename,
            "unique_file_name": unique_filename,
            "file_path": relative_path,
            "absolute_path": dest_path,
            "media_type": media_type
        }

