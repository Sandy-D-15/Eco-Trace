import os
import secrets
import tempfile

from sqlalchemy.pool import StaticPool


class TestConfig:
    TESTING = True
    SECRET_KEY = secrets.token_hex(32)
    JWT_SECRET_KEY = secrets.token_hex(32)
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "poolclass": StaticPool,
        "connect_args": {"check_same_thread": False},
    }
    UPLOAD_FOLDER = os.path.join(tempfile.gettempdir(), "ecotrace-test-uploads")
