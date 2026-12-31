
import os
from flask import Flask, jsonify
from app.config import Config
from app.extensions import db, migrate, jwt, cors, socketio


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    allowed_origins = app.config.get(
        "ALLOWED_ORIGINS",
        ["http://localhost:5173", "http://127.0.0.1:5173"],
    )
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": allowed_origins}},
        supports_credentials=True,
    )
    socketio.init_app(app, cors_allowed_origins=allowed_origins)

    # Import all models for Flask-Migrate metadata discovery
    from app.models import (
        User,
        WasteReport,
        WasteMedia,
        AIPrediction,
        DuplicateReportMatch,
        ReportActivity,
        Vehicle,
        CollectionTask,
        WorkerProfile,
        Assignment,
        CollectionEvidence,
        CollectionActivity,
        LocationHistory,
        OptimizedRoute,
        OptimizedRouteStop,
        QRCode,
        QRVerification,
        RewardAccount,
        RewardTransaction,
        Notification,
    )

    # Register blueprints
    from app.routes.api import api_bp
    from app.routes.auth import auth_bp
    from app.routes.reports import reports_bp
    from app.routes.duplicates import duplicates_bp
    from app.routes.admin import admin_bp
    from app.routes.operations import admin_operations_bp, worker_bp
    from app.routes.tracking import tracking_bp
    from app.routes.routes_bp import routes_bp
    from app.routes.qr_bp import qr_bp
    from app.routes.rewards_bp import rewards_bp
    from app.routes.analytics import analytics_bp
    from app.routes.notifications import notifications_bp
    from app.sockets import register_socket_handlers

    app.register_blueprint(api_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(duplicates_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(admin_operations_bp)
    app.register_blueprint(worker_bp)
    app.register_blueprint(tracking_bp)
    app.register_blueprint(routes_bp)
    app.register_blueprint(qr_bp)
    app.register_blueprint(rewards_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(notifications_bp)

    register_socket_handlers()
 
    if app.config.get("AUTO_CREATE_SCHEMA", False):
        with app.app_context():
            db.create_all()

    # Standardized JSON JWT error callbacks
    @jwt.unauthorized_loader
    def jwt_missing(reason):
        return jsonify({"status": "error", "message": "Authentication token is required.", "code": 401}), 401

    @jwt.invalid_token_loader
    def jwt_invalid(reason):
        return jsonify({"status": "error", "message": "Invalid authentication token.", "code": 401}), 401

    @jwt.expired_token_loader
    def jwt_expired(jwt_header, jwt_payload):
        return jsonify({"status": "error", "message": "Authentication token has expired.", "code": 401}), 401

    # Base JSON error handlers
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({"status": "error", "message": "Bad request.", "code": 400}), 400

    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({"status": "error", "message": "Authentication required.", "code": 401}), 401

    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({"status": "error", "message": "Access forbidden.", "code": 403}), 403

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "status": "error",
            "message": "Resource not found",
            "code": 404
        }), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({"status": "error", "message": "Method not allowed.", "code": 405}), 405

    @app.errorhandler(413)
    def payload_too_large(error):
        return jsonify({"status": "error", "message": "Uploaded payload exceeds maximum allowed size.", "code": 413}), 413

    @app.errorhandler(422)
    def unprocessable_entity(error):
        return jsonify({"status": "error", "message": "Unprocessable request entity.", "code": 422}), 422

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({
            "status": "error",
            "message": "Internal server error occurred",
            "code": 500
        }), 500

    @app.route('/')
    def index():
        return jsonify({
            "project": "EcoTrace",
            "title": "AI-Powered Smart Waste Management & Route Optimization System",
            "version": "1.0.0",
            "api_documentation": "/api/v1/health",
            "status": "online"
        }), 200

    return app
