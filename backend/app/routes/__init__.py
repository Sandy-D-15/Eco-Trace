from app.routes.api import api_bp
from app.routes.auth import auth_bp
from app.routes.reports import reports_bp
from app.routes.duplicates import duplicates_bp
from app.routes.admin import admin_bp

__all__ = ["api_bp", "auth_bp", "reports_bp", "duplicates_bp", "admin_bp"]
