import pytest

from sqlalchemy import select, delete

from app.models.document_chunk import DocumentChunk

from app.services import embedding_service


def create_document(client):

    response = client.post(
        "/api/v1/documents/",
        json={
            "title": "Remote Work Policy",
            "department": "HR",
            "content": (
                "Employees can work remotely "
                "three days per week. "
            ) * 40,
        },
    )

    assert response.status_code == 201

    return response.json()["id"]


def fake_embed_texts(texts):

    vector = [1.0] + [0.0] * 383

    return [
        vector.copy()
        for _ in texts
    ]


def test_generate_embeddings(
    client,
    db_session,
    monkeypatch,
):

    monkeypatch.setattr(
        embedding_service,
        "embed_texts",
        fake_embed_texts,
    )

    document_id = create_document(client)

    response = client.post(
        f"/api/v1/documents/{document_id}/embeddings"
    )

    assert response.status_code == 200

    result = response.json()

    assert result["total_chunks"] > 1

    assert (
        result["embedded_now"]
        == result["total_chunks"]
    )

    assert result["dimensions"] == 384

    chunks = db_session.scalars(
        select(DocumentChunk).where(
            DocumentChunk.document_id == document_id
        )
    ).all()

    assert len(chunks) == result["total_chunks"]

    for chunk in chunks:

        assert chunk.embedding is not None

        assert len(chunk.embedding) == 384

        assert (
            chunk.embedding_model
            == embedding_service.EMBEDDING_MODEL_NAME
        )


def test_embedding_idempotency(
    client,
    monkeypatch,
):

    monkeypatch.setattr(
        embedding_service,
        "embed_texts",
        fake_embed_texts,
    )

    document_id = create_document(client)

    first = client.post(
        f"/api/v1/documents/{document_id}/embeddings"
    )

    assert first.status_code == 200

    def unexpected_call(texts):

        pytest.fail(
            "Already embedded chunks were processed again."
        )

    monkeypatch.setattr(
        embedding_service,
        "embed_texts",
        unexpected_call,
    )

    second = client.post(
        f"/api/v1/documents/{document_id}/embeddings"
    )

    assert second.status_code == 200

    assert second.json()["embedded_now"] == 0

    assert (
        second.json()["already_embedded"]
        == first.json()["embedded_now"]
    )


def test_missing_document(client):

    response = client.post(
        "/api/v1/documents/999999/embeddings"
    )

    assert response.status_code == 404


def test_document_without_chunks(
    client,
    db_session,
):

    document_id = create_document(client)

    db_session.execute(
        delete(DocumentChunk).where(
            DocumentChunk.document_id == document_id
        )
    )

    db_session.commit()

    response = client.post(
        f"/api/v1/documents/{document_id}/embeddings"
    )

    assert response.status_code == 409


def test_embedding_failure_and_retry(
    client,
    db_session,
    monkeypatch,
):

    def failing_embedding(texts):

        raise embedding_service.EmbeddingError(
            "Simulated model failure."
        )

    monkeypatch.setattr(
        embedding_service,
        "embed_texts",
        failing_embedding,
    )

    document_id = create_document(client)

    response = client.post(
        f"/api/v1/documents/{document_id}/embeddings"
    )

    assert response.status_code == 503

    chunks = db_session.scalars(
        select(DocumentChunk).where(
            DocumentChunk.document_id == document_id
        )
    ).all()

    assert len(chunks) > 0

    assert all(
        chunk.embedding is None
        for chunk in chunks
    )

    monkeypatch.setattr(
        embedding_service,
        "embed_texts",
        fake_embed_texts,
    )

    retry = client.post(
        f"/api/v1/documents/{document_id}/embeddings"
    )

    assert retry.status_code == 200

    assert (
        retry.json()["embedded_now"]
        == len(chunks)
    )


def test_embedding_token_limit(monkeypatch):

    class FakeModel:

        max_seq_length = 256

        def tokenizer(self, texts, **kwargs):

            return {
                "input_ids": [
                    list(range(257))
                ]
            }

        def encode(self, *args, **kwargs):

            pytest.fail(
                "Overlong input should not be encoded."
            )

    monkeypatch.setattr(
        embedding_service,
        "get_embedding_model",
        lambda: FakeModel(),
    )

    with pytest.raises(
        embedding_service.EmbeddingInputTooLongError
    ):

        embedding_service.embed_texts(
            ["Example overlong input"]
        )