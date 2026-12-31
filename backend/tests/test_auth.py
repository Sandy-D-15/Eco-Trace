import secrets

import pytest
from app import create_app
from app.extensions import db
from app.models.user import User
from testing_config import TestConfig
from test_credentials import TEST_PASSWORD

@pytest.fixture
def app():
    app = create_app(TestConfig)
    app.config["TESTING"] = True
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def test_register_and_login(client):
    # 1. Register new resident
    res = client.post('/api/v1/auth/register', json={
        "full_name": "Priya Patil",
        "email": "priya@example.com",
        "password": TEST_PASSWORD,
        "phone": "+91 9988776655"
    })
    assert res.status_code == 201
    data = res.get_json()
    assert data['status'] == 'success'
    assert data['user']['email'] == 'priya@example.com'

    # 2. Prevent duplicate registration
    res_dup = client.post('/api/v1/auth/register', json={
        "full_name": "Priya Patil",
        "email": "priya@example.com",
        "password": TEST_PASSWORD
    })
    assert res_dup.status_code == 409

    # 3. Successful Login
    res_login = client.post('/api/v1/auth/login', json={
        "email": "priya@example.com",
        "password": TEST_PASSWORD
    })
    assert res_login.status_code == 200
    token_data = res_login.get_json()
    assert "access_token" in token_data
    assert "refresh_token" in token_data
    token = token_data['access_token']

    # 4. Get Current User profile with JWT
    res_me = client.get('/api/v1/auth/me', headers={
        "Authorization": f"Bearer {token}"
    })
    assert res_me.status_code == 200
    me_data = res_me.get_json()
    assert me_data['user']['email'] == 'priya@example.com'
    assert me_data['user']['role'] == 'resident'

def test_invalid_login(client):
    res = client.post('/api/v1/auth/login', json={
        "email": "unknown@example.com",
        "password": secrets.token_urlsafe(24)
    })
    assert res.status_code == 401
