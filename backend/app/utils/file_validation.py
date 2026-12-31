import os
import uuid
from PIL import Image
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp'}
ALLOWED_MIME_TYPES = {'image/jpeg', 'image/png', 'image/webp'}
ALLOWED_FORMATS = {'JPEG', 'PNG', 'WEBP'}
MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB


def allowed_file(filename):
    """Check if file has an allowed extension."""
    if not filename or '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in ALLOWED_EXTENSIONS


def validate_image_file(file_storage):
    """
    Validate that an uploaded file is a genuine, safe image.
    Returns: (is_valid: bool, error_message: str or None)
    """
    if not file_storage or not file_storage.filename:
        return False, "No file was uploaded."

    filename = secure_filename(file_storage.filename)
    if not allowed_file(filename):
        return False, f"Invalid file extension. Allowed formats: {', '.join(sorted(ALLOWED_EXTENSIONS)).upper()}."

    # Check file size by reading stream length
    file_storage.seek(0, os.SEEK_END)
    size = file_storage.tell()
    file_storage.seek(0)

    if size > MAX_FILE_SIZE_BYTES:
        return False, f"File size ({size / (1024 * 1024):.2f} MB) exceeds maximum allowed limit of 5 MB."

    if size == 0:
        return False, "Uploaded file is empty (0 bytes)."

    # Verify image integrity and actual decoded format with Pillow
    try:
        image = Image.open(file_storage.stream)
        image_format = image.format
        image.verify()
        file_storage.seek(0)
        if image_format not in ALLOWED_FORMATS:
            return False, f"Unsupported image format ({image_format}). Allowed: JPEG, PNG, WebP."
    except Exception:
        file_storage.seek(0)
        return False, "File is not a valid or readable image."

    return True, None


def generate_unique_filename(original_filename):
    """Generate a safe, unique filename to prevent overwrites and path traversal."""
    safe_name = secure_filename(original_filename or "")
    ext = safe_name.rsplit('.', 1)[1].lower() if '.' in safe_name else 'jpg'
    if ext not in ALLOWED_EXTENSIONS:
        ext = 'jpg'
    safe_uid = uuid.uuid4().hex
    return f"waste_{safe_uid}.{ext}"

