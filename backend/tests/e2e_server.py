import atexit
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

from app import create_app
from app.extensions import db, socketio
from app.models.user import User
from testing_config import TestConfig


database_file = tempfile.NamedTemporaryFile(prefix="ecotrace-e2e-", suffix=".db", delete=False)
database_file.close()
database_uri = f"sqlite:///{database_file.name.replace(os.sep, '/')}"
test_password = os.environ.get("E2E_USER_PASSWORD")
if not test_password:
    raise RuntimeError("E2E_USER_PASSWORD must be set by the Playwright configuration")


class E2EConfig(TestConfig):
    SQLALCHEMY_DATABASE_URI = database_uri
    SQLALCHEMY_ENGINE_OPTIONS = {}


app = create_app(E2EConfig)


def cleanup_database():
    with app.app_context():
        db.session.remove()
        db.engine.dispose()
    for path in (database_file.name, f"{database_file.name}-journal"):
        if os.path.exists(path):
            os.remove(path)


atexit.register(cleanup_database)


def seed_account(full_name, email, role):
    user = User.query.filter_by(email=email).first()
    if user:
        return
    user = User(full_name=full_name, email=email, role=role)
    user.set_password(test_password)
    db.session.add(user)


with app.app_context():
    db.create_all()
    seed_account("Administrator", "admin@ecotrace.org", "admin")
    seed_account("Rahul Resident", "rahul.resident@gmail.com", "resident")
    seed_account("Sunil Worker", "sunil.worker@ecotrace.org", "worker")
    seed_account("GreenEarth Recycler", "greenearth.recycle@ecotrace.org", "recycler")
    db.session.commit()


if __name__ == "__main__":
    socketio.run(
        app,
        host="127.0.0.1",
        port=5000,
        debug=False,
        allow_unsafe_werkzeug=True,
    )
