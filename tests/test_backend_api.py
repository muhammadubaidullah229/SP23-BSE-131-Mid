"""
===================================================================
Backend REST API Automated Test Suite (pytest)
Project: SP23-BSE-131 | EduCore 3-Tier Student Management System
===================================================================
"""

import os
import sys
import tempfile
import pytest

# Add backend directory to Python path
BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'backend'))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app import create_app
from app.config import Config
from app.models import db


@pytest.fixture()
def client():
    db_fd, db_path = tempfile.mkstemp(suffix='.db')

    class TestConfig(Config):
        TESTING = True
        SECRET_KEY = 'pytest-secret-key-educore'
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{db_path.replace(os.sep, '/')}"

    app = create_app(TestConfig, init_db=True)
    with app.test_client() as test_client:
        yield test_client

    with app.app_context():
        db.session.remove()
        db.engine.dispose()
    os.close(db_fd)
    if os.path.exists(db_path):
        os.remove(db_path)


def _login(client, username='admin', password='admin123'):
    resp = client.post('/api/auth/login', json={'username_or_email': username, 'password': password})
    assert resp.status_code == 200
    return resp.get_json()['token']


def test_health_endpoint(client):
    resp = client.get('/api/health')
    assert resp.status_code == 200
    body = resp.get_json()
    assert body['status'] == 'healthy'
    assert body['database'] == 'healthy'
    assert body['reg_number'] == 'SP23-BSE-131'


def test_public_stats(client):
    resp = client.get('/api/public/stats')
    assert resp.status_code == 200
    body = resp.get_json()
    assert body['success'] is True
    assert body['total_students'] >= 6
    assert body['total_courses'] >= 5


def test_register_and_login_flow(client):
    reg_payload = {
        'full_name': 'Pytest Student',
        'reg_number': 'SP23-PYT-001',
        'username': 'pytest_user',
        'role': 'Student',
        'email': 'pytest_user@university.edu.pk',
        'password': 'StrongPassword123',
        'confirm_password': 'StrongPassword123'
    }
    resp = client.post('/api/auth/register', json=reg_payload)
    assert resp.status_code == 201
    assert resp.get_json()['success'] is True

    # Duplicate rejected
    dup = client.post('/api/auth/register', json=reg_payload)
    assert dup.status_code == 409

    # Valid login succeeds
    token = _login(client, 'pytest_user', 'StrongPassword123')
    assert token

    # Verify /api/auth/me
    me = client.get('/api/auth/me', headers={'Authorization': f'Bearer {token}'})
    assert me.status_code == 200
    assert me.get_json()['user']['username'] == 'pytest_user'


def test_protected_endpoint_requires_auth(client):
    assert client.get('/api/dashboard').status_code == 401
    assert client.get('/api/students').status_code == 401
    assert client.get('/api/courses').status_code == 401


def test_student_crud_lifecycle(client):
    token = _login(client)
    headers = {'Authorization': f'Bearer {token}'}

    # Create
    create_resp = client.post('/api/students', headers=headers, json={
        'reg_number': 'SP23-TST-777',
        'full_name': 'Ayesha Test',
        'email': 'ayesha.test@university.edu.pk',
        'department': 'Software Engineering',
        'semester': '6th',
        'cgpa': 3.78,
        'status': 'Active'
    })
    assert create_resp.status_code == 201
    student_id = create_resp.get_json()['student']['id']

    # Read / Search
    list_resp = client.get('/api/students?q=SP23-TST-777', headers=headers)
    assert list_resp.status_code == 200
    assert list_resp.get_json()['count'] == 1

    # Update
    upd_resp = client.put(f'/api/students/{student_id}', headers=headers, json={'cgpa': 3.92})
    assert upd_resp.status_code == 200
    assert upd_resp.get_json()['student']['cgpa'] == 3.92

    # Delete
    del_resp = client.delete(f'/api/students/{student_id}', headers=headers)
    assert del_resp.status_code == 200


def test_dashboard_and_courses(client):
    token = _login(client)
    headers = {'Authorization': f'Bearer {token}'}

    dash = client.get('/api/dashboard', headers=headers)
    assert dash.status_code == 200
    assert dash.get_json()['kpis']['total_students'] >= 6

    courses = client.get('/api/courses', headers=headers)
    assert courses.status_code == 200
    codes = [c['code'] for c in courses.get_json()['courses']]
    assert 'CSC418' in codes

    new_course = client.post('/api/courses', headers=headers, json={
        'code': 'CSC499',
        'title': 'Kubernetes in Production',
        'instructor': 'Dr. M. Hasanain Ch',
        'department': 'Software Engineering',
        'credit_hours': 3
    })
    assert new_course.status_code == 201
