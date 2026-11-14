import pytest
from fastapi.testclient import TestClient
from sqlalchemy import ARRAY, create_engine
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.db.session import Base
from app.api.dependencies import get_db
from app.models.catalog import CPU, GPU


# PostgreSQL-массивы в SQLite не поддерживаются. Для тестов достаточно
# отрендерить их как JSON: сами массивы в тестах не используются.
@compiles(ARRAY, "sqlite")
def _compile_array_for_sqlite(element, compiler, **kw):
    return "JSON"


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
    })
    assert response.status_code == 201
    token = response.json()["access_token"]
    return {"token": token, "email": "test@example.com"}


@pytest.fixture
def cpu_id(client):
    db = TestingSessionLocal()
    cpu = CPU(
        name="Test CPU",
        manufacturer="Test",
        socket="AM5",
        cores=8,
        threads=16,
        tdp_watts=105,
    )
    db.add(cpu)
    db.commit()
    db.refresh(cpu)
    value = cpu.id
    db.close()
    return value


@pytest.fixture
def gpu_id(client):
    db = TestingSessionLocal()
    gpu = GPU(
        name="Test GPU",
        manufacturer="Test",
        tdp_watts=220,
    )
    db.add(gpu)
    db.commit()
    db.refresh(gpu)
    value = gpu.id
    db.close()
    return value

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

def test_create_build_with_components(client, test_user, cpu_id):
    response = client.post(
        "/api/v1/builds",
        json={
            "name": "Build with CPU",
            "components": [{"component_type": "cpu", "component_id": cpu_id}],
        },
        headers={"Authorization": f"Bearer {test_user['token']}"},
    )
    assert response.status_code == 201
    components = response.json()["components"]
    assert len(components) == 1
    assert components[0]["component_type"] == "cpu"
    assert components[0]["component_id"] == cpu_id
    assert components[0]["name"] == "Test CPU"


def test_update_build_replaces_components(client, test_user, cpu_id, gpu_id):
    create_response = client.post(
        "/api/v1/builds",
        json={
            "name": "Build with CPU",
            "components": [{"component_type": "cpu", "component_id": cpu_id}],
        },
        headers={"Authorization": f"Bearer {test_user['token']}"},
    )
    build_id = create_response.json()["id"]

    response = client.put(
        f"/api/v1/builds/{build_id}",
        json={"components": [{"component_type": "gpu", "component_id": gpu_id}]},
        headers={"Authorization": f"Bearer {test_user['token']}"},
    )
    assert response.status_code == 200
    components = response.json()["components"]
    assert [component["component_type"] for component in components] == ["gpu"]
    assert components[0]["name"] == "Test GPU"


def test_build_components_are_unique(client, test_user, cpu_id):
    response = client.post(
        "/api/v1/builds",
        json={
            "name": "Duplicate CPU",
            "components": [
                {"component_type": "cpu", "component_id": cpu_id},
                {"component_type": "cpu", "component_id": cpu_id},
            ],
        },
        headers={"Authorization": f"Bearer {test_user['token']}"},
    )
    assert response.status_code == 422


def test_only_owner_can_update_or_delete_build(client, test_user):
    create_response = client.post(
        "/api/v1/builds",
        json={"name": "Owner build", "components": []},
        headers={"Authorization": f"Bearer {test_user['token']}"},
    )
    build_id = create_response.json()["id"]

    second_user = client.post("/api/v1/auth/register", json={
        "email": "second@example.com",
        "username": "seconduser",
        "password": "testpass123",
        "password_confirm": "testpass123",
    })
    assert second_user.status_code == 201
    second_token = second_user.json()["access_token"]

    update_response = client.put(
        f"/api/v1/builds/{build_id}",
        json={"name": "Hacked"},
        headers={"Authorization": f"Bearer {second_token}"},
    )
    assert update_response.status_code == 403

    delete_response = client.delete(
        f"/api/v1/builds/{build_id}",
        headers={"Authorization": f"Bearer {second_token}"},
    )
    assert delete_response.status_code == 403

    owner_response = client.get(
        f"/api/v1/builds/{build_id}",
        headers={"Authorization": f"Bearer {test_user['token']}"},
    )
    assert owner_response.status_code == 200
    assert owner_response.json()["name"] == "Owner build"


def test_unauthorized_access(client):
    response = client.get("/api/v1/builds")
    assert response.status_code == 401
