

def sample_document():
    return {
        "title": "Employee Handbook",
        "department": "HR",
        "content": "Sample employee policy.",
    }


def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_database_readiness(client):
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json()["database"] == "connected"


def test_create_document(client):
    response = client.post(
        "/api/v1/documents/",
        json=sample_document(),
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Employee Handbook"
    assert "id" in response.json()
    assert "created_at" in response.json()


def test_list_documents(client):
    client.post(
        "/api/v1/documents/",
        json=sample_document(),
    )

    response = client.get(
        "/api/v1/documents/"
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_document(client):
    created = client.post(
        "/api/v1/documents/",
        json=sample_document(),
    ).json()

    response = client.get(
        f"/api/v1/documents/{created['id']}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_invalid_document(client):
    payload = sample_document()
    payload["title"] = ""

    response = client.post(
        "/api/v1/documents/",
        json=payload,
    )

    assert response.status_code == 422


def test_document_not_found(client):
    response = client.get(
        "/api/v1/documents/99999"
    )

    assert response.status_code == 404


def test_delete_document(client):
    created = client.post(
        "/api/v1/documents/",
        json=sample_document(),
    ).json()

    document_id = created["id"]

    response = client.delete(
        f"/api/v1/documents/{document_id}"
    )

    assert response.status_code == 204

    response = client.get(
        f"/api/v1/documents/{document_id}"
    )

    assert response.status_code == 404


def test_pagination(client):
    for _ in range(3):
        client.post(
            "/api/v1/documents/",
            json=sample_document(),
        )

    response = client.get(
        "/api/v1/documents/?skip=1&limit=1"
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
