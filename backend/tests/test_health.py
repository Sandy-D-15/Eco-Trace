import pytest
from app import create_app
from app.extensions import db
from testing_config import TestConfig

@pytest.fixture
def app():
    app = create_app(TestConfig)
    app.config.update({
        "TESTING": True,
    })
    yield app

@pytest.fixture
def client(app):
    return app.test_client()

def test_root_index(client):
    response = client.get('/')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['project'] == 'EcoTrace'
    assert json_data['status'] == 'online'

def test_api_health(client):
    response = client.get('/api/v1/health')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['status'] == 'success'
    assert json_data['database']['status'] == 'connected'
    assert 'waste_reporting' in json_data['modules']
