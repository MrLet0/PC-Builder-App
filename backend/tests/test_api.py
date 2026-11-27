import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import ARRAY, create_engine
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.core.config import settings
from app.db.session import Base
from app.api.dependencies import get_db
from app.models.catalog import (
    CPU, GPU, Motherboard, RAM, Storage, PSU, PCCase, AirCooler,
)


# PostgreSQL-массивы в SQLite не поддерживаются. Для fallback-режима
# достаточно отрендерить их как JSON: сами массивы в тестах не используются.
@compiles(ARRAY, "sqlite")
def _compile_array_for_sqlite(element, compiler, **kw):
    return "JSON"


TEST_DB_NAME = "pc_builder_test"


def _ensure_postgres_test_db() -> bool:
    """Создаёт отдельную БД для тестов, если её ещё нет.

    Возвращает True, если PostgreSQL доступен.
    """
    try:
        import psycopg

        conn = psycopg.connect(
            host=settings.DB_HOST,
            port=settings.DB_PORT,
            dbname="postgres",
            user=settings.DB_USER,
            password=settings.DB_PASSWORD,
            autocommit=True,
        )
        cur = conn.cursor()
        cur.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s", (TEST_DB_NAME,)
        )
        if not cur.fetchone():
            cur.execute(f"CREATE DATABASE {TEST_DB_NAME}")
        conn.close()
        return True
    except Exception:
        return False


def _build_engine():
    """Тестовый engine: PostgreSQL, при недоступности — SQLite.

    Требование кейса 5 — проверять сохранение записей именно в PostgreSQL,
    поэтому основной режим — PostgreSQL. SQLite остаётся как fallback для
    окружений, где сервер БД не поднят.
    """
    explicit_url = os.environ.get("TEST_DATABASE_URL")
    if explicit_url:
        return create_engine(explicit_url)

    if _ensure_postgres_test_db():
        return create_engine(
            "postgresql+psycopg://",
            connect_args={
                **settings.database_connect_args,
                "dbname": TEST_DB_NAME,
            },
        )

    return create_engine(
        "sqlite:///./test.db",
        connect_args={"check_same_thread": False},
    )


engine = _build_engine()
IS_POSTGRES = engine.dialect.name == "postgresql"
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


def test_build_persisted_and_readable_after_reconnect(client, test_user):
    """Запись сохраняется в БД и доступна в новом запросе/сессии."""
    create_response = client.post(
        "/api/v1/builds",
        json={"name": "Persistent build", "components": []},
        headers={"Authorization": f"Bearer {test_user['token']}"},
    )
    assert create_response.status_code == 201
    build_id = create_response.json()["id"]

    # Проверяем напрямую в БД (не через кэш сессии приложения).
    db = TestingSessionLocal()
    try:
        from app.models.build import Build

        stored = db.query(Build).filter(Build.id == build_id).first()
        assert stored is not None
        assert stored.name == "Persistent build"
    finally:
        db.close()

    # И повторным HTTP-запросом.
    read_response = client.get(
        f"/api/v1/builds/{build_id}",
        headers={"Authorization": f"Bearer {test_user['token']}"},
    )
    assert read_response.status_code == 200
    assert read_response.json()["name"] == "Persistent build"


def test_builds_pagination(client, test_user):
    for index in range(3):
        client.post(
            "/api/v1/builds",
            json={"name": f"Build {index}", "components": []},
            headers={"Authorization": f"Bearer {test_user['token']}"},
        )

    page = client.get(
        "/api/v1/builds?limit=2&offset=0",
        headers={"Authorization": f"Bearer {test_user['token']}"},
    )
    assert page.status_code == 200
    assert len(page.json()) == 2

    second_page = client.get(
        "/api/v1/builds?limit=2&offset=2",
        headers={"Authorization": f"Bearer {test_user['token']}"},
    )
    assert second_page.status_code == 200
    assert len(second_page.json()) == 1

    first_ids = {item["id"] for item in page.json()}
    second_ids = {item["id"] for item in second_page.json()}
    assert first_ids.isdisjoint(second_ids)


def test_build_component_type_is_validated(client, test_user):
    """Неизвестный тип комплектующего отклоняется схемой Pydantic."""
    response = client.post(
        "/api/v1/builds",
        json={
            "name": "Bad component",
            "components": [
                {"component_type": "keyboard", "component_id": 1},
            ],
        },
        headers={"Authorization": f"Bearer {test_user['token']}"},
    )
    assert response.status_code == 422


def test_build_component_type_check_constraint_in_db(client, test_user):
    """БД тоже не принимает неизвестный тип (ограничение на уровне схемы)."""
    if not IS_POSTGRES:
        pytest.skip("CHECK-ограничение проверяется только на PostgreSQL")

    create_response = client.post(
        "/api/v1/builds",
        json={"name": "Build for DB check", "components": []},
        headers={"Authorization": f"Bearer {test_user['token']}"},
    )
    assert create_response.status_code == 201
    build_id = create_response.json()["id"]

    from sqlalchemy import text
    from sqlalchemy.exc import IntegrityError

    db = TestingSessionLocal()
    try:
        with pytest.raises(IntegrityError):
            db.execute(
                text(
                    "INSERT INTO build_components "
                    "(build_id, component_type, component_id) "
                    "VALUES (:build_id, 'keyboard', 1)"
                ),
                {"build_id": build_id},
            )
            db.commit()
    finally:
        db.rollback()
        db.close()


def test_catalog_pagination(client):
    db = TestingSessionLocal()
    try:
        for index in range(5):
            db.add(
                CPU(
                    name=f"CPU {index}",
                    manufacturer="Test",
                    socket="AM5",
                    cores=8,
                    threads=16,
                    tdp_watts=105,
                )
            )
        db.commit()
    finally:
        db.close()

    page = client.get("/api/v1/catalog/cpus?limit=2&offset=0")
    assert page.status_code == 200
    body = page.json()
    assert body["total"] == 5
    assert len(body["items"]) == 2

    second_page = client.get("/api/v1/catalog/cpus?limit=2&offset=2")
    assert second_page.status_code == 200
    assert len(second_page.json()["items"]) == 2

    first_ids = {item["id"] for item in body["items"]}
    second_ids = {item["id"] for item in second_page.json()["items"]}
    assert first_ids.isdisjoint(second_ids)


def test_catalog_search_and_sort(client):
    db = TestingSessionLocal()
    try:
        db.add_all([
            CPU(name="Ryzen 9", manufacturer="AMD", socket="AM5",
                cores=16, threads=32, tdp_watts=170),
            CPU(name="Core i5", manufacturer="Intel", socket="LGA1700",
                cores=6, threads=12, tdp_watts=65),
        ])
        db.commit()
    finally:
        db.close()

    search = client.get("/api/v1/catalog/cpus?search=Ryzen")
    assert search.status_code == 200
    assert search.json()["total"] == 1
    data = search.json()["items"][0]
    assert data["name"] == "Ryzen 9"
    # Каталог возвращает только базовые поля
    assert "id" in data
    assert "manufacturer" in data
    assert "price" in data

    # Сортировка по id — всегда доступна
    sorted_response = client.get("/api/v1/catalog/cpus?sort_by=id&order=desc")
    assert sorted_response.status_code == 200
    ids = [item["id"] for item in sorted_response.json()["items"]]
    assert ids == sorted(ids, reverse=True)


def test_catalog_item_detail(client, test_user):
    """Эндпоинт GET /catalog/{category}/{id} возвращает все поля."""
    db = TestingSessionLocal()
    try:
        cpu = CPU(
            name="Ryzen 9 7950X", manufacturer="AMD", socket="AM5",
            cores=16, threads=32, base_clock_ghz=4.5, boost_clock_ghz=5.7,
            tdp_watts=170, memory_type=["DDR5"], max_memory_gb=128,
            memory_channels=2, price=55000.0, image_path="cpu/ryzen9.jpg",
            release_year=2022, architecture="Zen 4",
            memory_max_speed_mhz=5200, integrated_graphics_model="Radeon",
            unlocked=True,
        )
        db.add(cpu)
        db.commit()
        cpu_id = cpu.id
    finally:
        db.close()

    resp = client.get(f"/api/v1/catalog/cpus/{cpu_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "Ryzen 9 7950X"
    assert data["cores"] == 16
    assert data["threads"] == 32
    assert data["base_clock_ghz"] == 4.5
    assert data["boost_clock_ghz"] == 5.7
    assert data["tdp_watts"] == 170
    assert data["unlocked"] is True
    assert "memory_type" in data
    # price пришёл float (не Decimal)
    assert isinstance(data["price"], float)

    # несуществующий компонент
    assert client.get("/api/v1/catalog/cpus/99999").status_code == 404


# ---------------------------------------------------------------------------
# Подбор сборок
# ---------------------------------------------------------------------------

def test_recommendations_reject_invalid_budget(client):
    response = client.post(
        "/api/v1/recommendations/generate", json={"budget": 0}
    )
    assert response.status_code == 422


def test_recommendations_generate_without_catalog(client):
    response = client.post(
        "/api/v1/recommendations/generate", json={"budget": 150000}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["builds"] == []
    assert len(body["unavailable"]) == 3


def _seed_minimal_catalog(db):
    """Минимальный совместимый набор для проверки генератора."""
    cpu = CPU(
        name="Test CPU", manufacturer="Test", socket="AM5", cores=8,
        threads=16, base_clock_ghz=4.0, boost_clock_ghz=5.0, tdp_watts=65,
        memory_type=["DDR5"], max_memory_gb=128, memory_channels=2,
        memory_max_speed_mhz=6000, price=20000, release_year=2024,
        architecture="Zen 4", integrated_graphics_model="Test iGPU",
    )
    mb = Motherboard(
        name="Test MB", manufacturer="Test", socket="AM5", chipset="B650",
        form_factor="ATX", ram_type="DDR5", ram_slots=4, max_ram_gb=128,
        max_memory_speed_mhz=6000, sata_ports=4, wifi=True, bluetooth=True,
        price=15000, supported_cpu_architectures=["Zen 4"],
        supported_storage_form_factors=["M.2"],
        pcie_slots=[{"slot": "PCIEX16", "version": "4.0", "lanes": "x16"}],
        m2_slots_details=[{"slot": "M2_1", "interface": "PCIe 4.0 x4"}],
        supports_cpu_overclocking=True,
    )
    ram = RAM(
        name="Test RAM", manufacturer="Test", type="DDR5", modules=2,
        capacity_gb=32, speed_mhz=6000, price=10000,
    )
    storage = Storage(
        name="Test SSD", manufacturer="Test", type="SSD", size="1TB",
        interface="PCIe 4.0 x4", capacity_gb=1000, read_speed_mbps=7000,
        write_speed_mbps=6000, price=8000, category="M2_SSD",
        form_factor="M.2 2280", protocol="NVMe", pcie_generation="4.0",
    )
    psu = PSU(
        name="Test PSU", manufacturer="Test", wattage=750,
        efficiency_rating="80 PLUS Gold", modular="fully_modular",
        form_factor="ATX",
        cpu_power_connectors=[{"type": "EPS_4+4_PIN", "quantity": 2}],
        gpu_power_connectors=[{"type": "PCIe_6+2_PIN", "quantity": 2}],
        sata_power_connectors=[{"type": "SATA_POWER", "quantity": 4}],
        price=10000, atx_version="ATX 3.0",
    )
    case = PCCase(
        name="Test Case", manufacturer="Test",
        supported_form_factors=["ATX"], max_gpu_length_mm=350,
        max_cooler_height_mm=170, max_psu_length_mm=200,
        psu_form_factor="ATX", price=7000,
        drive_bays=[{"type": "2.5_inch", "quantity": 2}],
        radiator_support=[{"position": "front", "radiator_size_mm": 240}],
        included_fans_count=3,
    )
    cooler = AirCooler(
        name="Test Cooler", manufacturer="Test", supported_sockets=["AM5"],
        height_mm=160, max_tdp_watts=200, fan_size_mm=120, price=5000,
    )
    gpu = GPU(
        name="Test GPU", manufacturer="Test", vram_gb=12, pcie_version="4.0",
        length_mm=250, tdp_watts=200, power_connector="1x 8-pin",
        recommended_psu_watts=600, price=40000, release_year=2024,
        chip_name="Test Chip", memory_bus_bits=192,
        memory_bandwidth_gbps=500,
    )
    db.add_all([cpu, mb, ram, storage, psu, case, cooler, gpu])
    db.commit()


def test_recommendations_generate_with_catalog(client):
    db = TestingSessionLocal()
    try:
        _seed_minimal_catalog(db)
    finally:
        db.close()

    response = client.post(
        "/api/v1/recommendations/generate",
        json={"budget": 150000},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["builds"], "Должна быть хотя бы одна сборка"
    assert body["comparison"] is not None

    for build in body["builds"]:
        assert build["total_price"] <= 150000
        assert build["components"]
        assert build["compatibility"]["overall_status"] in (
            "compatible", "warning",
        )
        assert isinstance(build["analysis"]["pros"], list)
        assert isinstance(build["analysis"]["cons"], list)
        assert isinstance(build["analysis"]["reasoning"], list)

    types = {
        component["component_type"]
        for component in body["builds"][0]["components"]
    }
    assert {"cpu", "gpu", "motherboard", "ram", "storage", "psu", "case"} <= types
