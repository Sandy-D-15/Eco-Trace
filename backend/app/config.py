import os
import secrets
from datetime import timedelta
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
load_dotenv(os.path.join(basedir, '.env'))

def get_database_uri():
    database_url = os.getenv('DATABASE_URL', '').strip()
    if database_url:
        if database_url.startswith('postgres://'):
            database_url = database_url.replace('postgres://', 'postgresql://', 1)
        return database_url

    db_user = os.getenv('DB_USER', 'root')
    db_pass = os.getenv('DB_PASSWORD', '')
    db_host = os.getenv('DB_HOST', 'localhost')
    db_port = os.getenv('DB_PORT', '3306')
    db_name = os.getenv('DB_NAME', 'ecotrace_db')
    
    # URL encoded password if any
    pass_part = f":{db_pass}" if db_pass else ""
    mysql_uri = f"mysql+pymysql://{db_user}{pass_part}@{db_host}:{db_port}/{db_name}?charset=utf8mb4"
    sqlite_path = os.path.join(basedir, 'ecotrace.db').replace('\\', '/')
    sqlite_uri = f"sqlite:///{sqlite_path}"

    # Check if user specifically forces sqlite or if MySQL is unreachable
    if os.getenv('FORCE_SQLITE', 'false').lower() == 'true':
        return sqlite_uri

    # Attempt a quick check of MySQL port if fallback enabled
    if os.getenv('SQLITE_FALLBACK', 'true').lower() == 'true':
        import socket
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1.0)
            s.connect((db_host, int(db_port)))
            s.close()
            return mysql_uri
        except Exception:
            print("[INFO] MySQL server on {}:{} not reachable. Falling back to local SQLite DB ({}) for development.".format(
                db_host, db_port, sqlite_uri
            ))
            return sqlite_uri

    return mysql_uri


def _parse_allowed_origins():
    raw = os.getenv('ALLOWED_ORIGINS') or os.getenv('CORS_ORIGINS') or os.getenv('CLIENT_ORIGIN', 'http://localhost:5173,http://127.0.0.1:5173')
    origins = [origin.strip() for origin in raw.split(',') if origin.strip()]
    for default_origin in ('http://localhost:5173', 'http://127.0.0.1:5173'):
        if default_origin not in origins and '*' not in origins:
            origins.append(default_origin)
    return origins


class Config:
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    is_production = FLASK_ENV.lower() == 'production'
    SECRET_KEY = os.getenv('SECRET_KEY')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY')

    if is_production:
        missing_secrets = [
            name
            for name, value in (
                ('SECRET_KEY', SECRET_KEY),
                ('JWT_SECRET_KEY', JWT_SECRET_KEY),
            )
            if not value
        ]
        if missing_secrets:
            raise RuntimeError(
                f"Missing required production environment variables: {', '.join(missing_secrets)}"
            )
    else:
        SECRET_KEY = SECRET_KEY or secrets.token_hex(32)
        JWT_SECRET_KEY = JWT_SECRET_KEY or secrets.token_hex(32)
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES_MINUTES', 1440)))
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=int(os.getenv('JWT_REFRESH_TOKEN_EXPIRES_DAYS', 14)))
    
    SQLALCHEMY_DATABASE_URI = get_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    UPLOAD_FOLDER = os.path.join(basedir, os.getenv('UPLOAD_FOLDER', 'uploads'))
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 16 * 1024 * 1024))

    DUPLICATE_TIME_WINDOW_DAYS = int(os.getenv('DUPLICATE_TIME_WINDOW_DAYS', 7))
    DUPLICATE_THRESHOLD_POSSIBLE = float(os.getenv('DUPLICATE_THRESHOLD_POSSIBLE', 60))
    DUPLICATE_THRESHOLD_HIGH = float(os.getenv('DUPLICATE_THRESHOLD_HIGH', 80))
    DUPLICATE_WEIGHT_TEXT = float(os.getenv('DUPLICATE_WEIGHT_TEXT', 0.40))
    DUPLICATE_WEIGHT_GEO = float(os.getenv('DUPLICATE_WEIGHT_GEO', 0.35))
    DUPLICATE_WEIGHT_CATEGORY = float(os.getenv('DUPLICATE_WEIGHT_CATEGORY', 0.15))
    DUPLICATE_WEIGHT_TIME = float(os.getenv('DUPLICATE_WEIGHT_TIME', 0.10))
    DUPLICATE_GEO_STRONG_RADIUS_METERS = float(os.getenv('DUPLICATE_GEO_STRONG_RADIUS_METERS', 50))
    DUPLICATE_GEO_POSSIBLE_RADIUS_METERS = float(os.getenv('DUPLICATE_GEO_POSSIBLE_RADIUS_METERS', 150))
    DUPLICATE_GEO_MAX_RADIUS_METERS = float(os.getenv('DUPLICATE_GEO_MAX_RADIUS_METERS', 500))
    DUPLICATE_RELATED_CATEGORIES = {
        "Mixed Waste": ["Plastic", "Paper", "Organic", "Metal", "Glass", "Other"],
        "Construction Waste": ["Metal", "Other", "Glass"],
        "E-Waste": ["Metal", "Other"],
    }
    
    CORS_HEADERS = 'Content-Type'
    CLIENT_ORIGIN = os.getenv('CLIENT_ORIGIN', 'http://localhost:5173')
    ALLOWED_ORIGINS = _parse_allowed_origins()

    # Auto-create tables on startup (dev mode; disabled in production unless explicitly enabled)
    AUTO_CREATE_SCHEMA = os.getenv(
        'AUTO_CREATE_SCHEMA',
        'false' if os.getenv('FLASK_ENV', 'development') == 'production' else 'true',
    ).lower() == 'true'
