import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.db.session import Base
from app.api.dependencies import get_db

SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="function")
def client():
    Base.metadata.create_all(bind=engine)
    yield TestClient(app)
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def test_user(client):
    response = client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "username": "testuser",
        "password": "testpass123",
        "password_confirm": "testpass123",
        "full_name": "Test User"
    })
    assert response.status_code == 201
    token = response.json()["access_token"]
    return {"token": token, "email": "test@example.com"}

def test_health_check(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_register_success(client):
    response = client.post("/api/v1/auth/register", json={
        "email": "user@test.com",
        "username": "newuser",
        "password": "password123",
        "password_confirm": "password123"
    })
    assert response.status_code == 201
    assert "access_token" in response.json()

def test_register_duplicate_email(client, test_user):
    response = client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "username": "anotheruser",
        "password": "password123",
        "password_confirm": "password123"
    })
    assert response.status_code == 409

def test_register_password_mismatch(client):
    response = client.post("/api/v1/auth/register", json={
        "email": "user@test.com",
        "username": "user",
        "password": "password123",
        "password_confirm": "different123"
    })
    assert response.status_code == 422

def test_login_success(client, test_user):
    response = client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "testpass123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_login_wrong_password(client, test_user):
    response = client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "wrongpassword"
    })
    assert response.status_code == 401

def test_create_build(client, test_user):
    response = client.post(
        "/api/v1/builds",
        json={"name": "Test Build", "description": "A test build", "components": []},
        headers={"Authorization": f"Bearer {test_user['token']}"}
    )
    assert response.status_code == 201
    assert response.json()["name"] == "Test Build"

def test_get_builds(client, test_user):
    client.post(
        "/api/v1/builds",
        json={"name": "Build 1", "components": []},
        headers={"Authorization": f"Bearer {test_user['token']}"}
    )
    response = client.get(
        "/api/v1/builds",
        headers={"Authorization": f"Bearer {test_user['token']}"}
    )
    assert response.status_code == 200
    assert len(response.json()) >= 1

def test_update_build(client, test_user):
    create_response = client.post(
        "/api/v1/builds",
        json={"name": "Original", "components": []},
        headers={"Authorization": f"Bearer {test_user['token']}"}
    )
    build_id = create_response.json()["id"]
    response = client.put(
        f"/api/v1/builds/{build_id}",
        json={"name": "Updated"},
        headers={"Authorization": f"Bearer {test_user['token']}"}
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Updated"

def test_delete_build(client, test_user):
    create_response = client.post(
        "/api/v1/builds",
        json={"name": "To Delete", "components": []},
        headers={"Authorization": f"Bearer {test_user['token']}"}
    )
    build_id = create_response.json()["id"]
    response = client.delete(
        f"/api/v1/builds/{build_id}",
        headers={"Authorization": f"Bearer {test_user['token']}"}
    )
    assert response.status_code == 204

def test_unauthorized_access(client):
    response = client.get("/api/v1/builds")
    assert response.status_code == 401
