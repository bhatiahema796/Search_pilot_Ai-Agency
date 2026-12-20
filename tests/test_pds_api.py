import os

os.environ.setdefault("PDS_ADMIN_PASSWORD", "test-admin")
os.environ.setdefault("PDS_USER_PASSWORD", "test-user")

from fastapi.testclient import TestClient

from api.main import app


client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_admin_login():
    response = client.post(
        "/auth/login",
        json={"username": os.getenv("PDS_ADMIN_USERNAME", "admin"), "password": os.getenv("PDS_ADMIN_PASSWORD", "test-admin")},
    )
    assert response.status_code == 200
    assert response.json()["role"] == "Admin"
