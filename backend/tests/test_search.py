import pytest

from sqlalchemy import select

from app.models.document_chunk import DocumentChunk
from app.services import embedding_service


# Set this to a second valid department in your project.
SECOND_DEPARTMENT = "Engineering"


def make_vector(x, y):

    return [float(x), float(y)] + [0.0] * 382


@pytest.fixture
def mock_query_embedding(monkeypatch):

    def fake_embed_texts(texts):

        return [make_vector(1, 0) for _ in texts]

    monkeypatch.setattr(
        embedding_service,
        "embed_texts",
        fake_embed_texts,
    )


def seed_chunk(
    client,
    db_session,
    title,
    vector,
    department="HR",
    model_name=None,
):

    response = client.post(
        "/api/v1/documents/",
        json={
            "title": title,
            "department": department,
            "content": (
                f"{title}. "
                "This is a sample company policy "
                "used for semantic search testing."
            ),
        },
    )

    assert response.status_code == 201, response.text

    document_id = response.json()["id"]

    chunk = db_session.scalar(
        select(DocumentChunk).where(
            DocumentChunk.document_id == document_id
        )
    )

    assert chunk is not None

    chunk.embedding = vector

    if vector is not None:

        chunk.embedding_model = (
            model_name
            or embedding_service.EMBEDDING_MODEL_NAME
        )

    db_session.commit()

    return document_id


def test_search_ranking(
    client,
    db_session,
    mock_query_embedding,
):

    best = seed_chunk(
        client, db_session,
        "Remote Work",
        make_vector(1, 0),
    )

    second = seed_chunk(
        client, db_session,
        "Flexible Hours",
        make_vector(0.8, 0.6),
    )

    third = seed_chunk(
        client, db_session,
        "Expense Policy",
        make_vector(0, 1),
    )

    response = client.post(
        "/api/v1/search",
        json={
            "query": "Working from home",
            "top_k": 3,
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["total_results"] == 3

    hits = result["results"]

    assert [
        hit["document_id"]
        for hit in hits
    ] == [best, second, third]

    assert hits[0]["similarity_score"] == pytest.approx(1.0)

    assert hits[1]["similarity_score"] == pytest.approx(0.8)

    assert hits[2]["similarity_score"] == pytest.approx(0.0)

    assert hits[0]["document_title"] == "Remote Work"

    assert "Remote Work" in hits[0]["chunk_text"]


def test_search_top_k(
    client,
    db_session,
    mock_query_embedding,
):

    seed_chunk(
        client, db_session,
        "Policy A",
        make_vector(1, 0),
    )

    seed_chunk(
        client, db_session,
        "Policy B",
        make_vector(0, 1),
    )

    response = client.post(
        "/api/v1/search",
        json={
            "query": "Company policies",
            "top_k": 1,
        },
    )

    assert response.status_code == 200

    assert response.json()["total_results"] == 1


def test_department_filter(
    client,
    db_session,
    mock_query_embedding,
):

    hr_id = seed_chunk(
        client, db_session,
        "HR Policy",
        make_vector(0.8, 0.6),
        department="HR",
    )

    seed_chunk(
        client, db_session,
        "Other Department Policy",
        make_vector(1, 0),
        department=SECOND_DEPARTMENT,
    )

    response = client.post(
        "/api/v1/search",
        json={
            "query": "Company policy",
            "department": "HR",
        },
    )

    assert response.status_code == 200

    hits = response.json()["results"]

    assert len(hits) == 1

    assert hits[0]["document_id"] == hr_id

    assert hits[0]["department"] == "HR"


def test_exclude_incompatible_embeddings(
    client,
    db_session,
    mock_query_embedding,
):

    valid_id = seed_chunk(
        client, db_session,
        "Current Model",
        make_vector(0.8, 0.6),
    )

    seed_chunk(
        client, db_session,
        "Pending Embedding",
        None,
    )

    seed_chunk(
        client, db_session,
        "Old Embedding Model",
        make_vector(1, 0),
        model_name="old-model",
    )

    response = client.post(
        "/api/v1/search",
        json={"query": "Company policy"},
    )

    assert response.status_code == 200

    hits = response.json()["results"]

    assert len(hits) == 1

    assert hits[0]["document_id"] == valid_id


def test_minimum_similarity(
    client,
    db_session,
    mock_query_embedding,
):

    best = seed_chunk(
        client, db_session,
        "Highly Relevant",
        make_vector(1, 0),
    )

    seed_chunk(
        client, db_session,
        "Less Relevant",
        make_vector(0.8, 0.6),
    )

    response = client.post(
        "/api/v1/search",
        json={
            "query": "Company policy",
            "min_similarity": 0.9,
        },
    )

    assert response.status_code == 200

    hits = response.json()["results"]

    assert len(hits) == 1

    assert hits[0]["document_id"] == best


def test_empty_search(
    client,
    mock_query_embedding,
):

    response = client.post(
        "/api/v1/search",
        json={"query": "Company policy"},
    )

    assert response.status_code == 200

    assert response.json()["total_results"] == 0

    assert response.json()["results"] == []


def test_invalid_search_request(client):

    invalid_requests = [
        {"query": ""},
        {"query": "   "},
        {"query": "Policy", "top_k": 0},
        {"query": "Policy", "top_k": 21},
        {"query": "Policy", "min_similarity": 1.5},
    ]

    for body in invalid_requests:

        response = client.post(
            "/api/v1/search",
            json=body,
        )

        assert response.status_code == 422


def test_search_model_unavailable(
    client,
    monkeypatch,
):

    def failing_embedding(texts):

        raise embedding_service.EmbeddingError(
            "Simulated model failure"
        )

    monkeypatch.setattr(
        embedding_service,
        "embed_texts",
        failing_embedding,
    )

    response = client.post(
        "/api/v1/search",
        json={"query": "Remote work"},
    )

    assert response.status_code == 503


def test_search_token_limit(
    client,
    monkeypatch,
):

    def oversized_embedding(texts):

        raise embedding_service.EmbeddingInputTooLongError(
            "Query exceeds token limit"
        )

    monkeypatch.setattr(
        embedding_service,
        "embed_texts",
        oversized_embedding,
    )

    response = client.post(
        "/api/v1/search",
        json={"query": "Example oversized query"},
    )

    assert response.status_code == 422