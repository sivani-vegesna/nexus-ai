
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_document():
    payload = {
        "title": "Employee Handbook",
        "department": "HR",
        "content": "Sample employee policy."
    }

    response = client.post(
        "/api/v1/documents/",
        json=payload
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Employee Handbook"


def test_invalid_document():
    payload = {
        "title": "",
        "department": "HR",
        "content": "Sample content."
    }

    response = client.post(
        "/api/v1/documents/",
        json=payload
    )

    assert response.status_code == 422


def test_document_not_found():
    response = client.get(
        "/api/v1/documents/99999"
    )

    assert response.status_code == 404
