import re

from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required
)

from app.extensions import db
from app.models import User
from app.utils.permissions import parse_jwt_user_id


auth_bp = Blueprint(
    "auth",
    __name__,
    url_prefix="/api/v1/auth"
)

PHONE_PATTERN = re.compile(r"^[+0-9().\-\s]{7,20}$")


def valid_email(email):
    return re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email) is not None


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "A JSON object is required."
        }), 400

    full_name = str(data.get("full_name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")
    phone = str(data.get("phone", "")).strip() or None

    if not full_name or not email or not password:
        return jsonify({
            "status": "error",
            "message": "Full name, email and password are required."
        }), 400

    if not valid_email(email) or len(email) > 150:
        return jsonify({
            "status": "error",
            "message": "Please enter a valid email address (at most 150 characters)."
        }), 400

    if phone is not None and (len(phone) > 20 or not PHONE_PATTERN.fullmatch(phone)):
        return jsonify({
            "status": "error",
            "message": "Phone number format is invalid or exceeds 20 characters."
        }), 400

    if not isinstance(password, str) or len(password) < 8:
        return jsonify({
            "status": "error",
            "message": "Password must contain at least 8 characters."
        }), 400

    if len(full_name) > 120:
        return jsonify({
            "status": "error",
            "message": "Full name must not exceed 120 characters."
        }), 400

    if User.query.filter_by(email=email).first():
        return jsonify({
            "status": "error",
            "message": "An account with this email already exists."
        }), 409

    user = User(
        full_name=full_name,
        email=email,
        phone=phone,
        role="resident"
    )

    user.set_password(password)

    try:
        db.session.add(user)
        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "Resident account created successfully.",
            "user": user.to_dict()
        }), 201

    except Exception:
        db.session.rollback()
        return jsonify({
            "status": "error",
            "message": "Could not create account. Please try again."
        }), 500


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "A JSON object is required."
        }), 400

    raw_identifier = (
        data.get("username_or_email")
        or data.get("identifier")
        or data.get("username")
        or data.get("email")
        or ""
    )
    identifier = str(raw_identifier).strip().lower()
    password = data.get("password", "")

    if not identifier or not isinstance(password, str) or not password:
        return jsonify({
            "status": "error",
            "message": "Username or email and password are required."
        }), 400

    if "@" in identifier or not hasattr(User, "username"):
        user = User.query.filter_by(email=identifier).first()
    else:
        user = User.query.filter_by(username=identifier).first()

    if not user or not user.check_password(password):
        return jsonify({
            "status": "error",
            "message": "Invalid credentials."
        }), 401

    if not user.is_active:
        return jsonify({
            "status": "error",
            "message": "This account is inactive."
        }), 403

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role}
    )

    refresh_token = create_refresh_token(
        identity=str(user.id)
    )

    return jsonify({
        "status": "success",
        "message": "Login successful.",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": user.to_dict()
    }), 200


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    user_id = parse_jwt_user_id()
    user = db.session.get(User, user_id) if user_id else None

    if not user or not user.is_active:
        return jsonify({
            "status": "error",
            "message": "Account not found or inactive."
        }), 401

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role}
    )

    return jsonify({
        "status": "success",
        "access_token": access_token
    }), 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def current_user():
    user_id = parse_jwt_user_id()
    user = db.session.get(User, user_id) if user_id else None

    if not user or not user.is_active:
        return jsonify({
            "status": "error",
            "message": "User not found or inactive."
        }), 401

    return jsonify({
        "status": "success",
        "user": user.to_dict()
    }), 200