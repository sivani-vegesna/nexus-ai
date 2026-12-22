
from io import BytesIO

import pytest
from reportlab.pdfgen import canvas
from sqlalchemy import func, select

from app.models.document import Document
from app.models.document_chunk import DocumentChunk

from app.services.chunking_service import (
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    NoReadableTextError,
    build_chunks,
)


def create_manual_document(client, content):

    response = client.post(
        "/api/v1/documents/",
        json={
            "title": "Chunking Test Document",
            "department": "HR",
            "content": content,
        },
    )

    assert response.status_code == 201

    return response.json()["id"]


# ----------------------------
# Unit tests
# ----------------------------

def test_long_text_chunking():

    text = (
        "Remote work requires manager approval. "
        * 80
    )

    chunks = build_chunks(text)

    assert len(chunks) > 1

    assert all(
        chunk.char_count <= CHUNK_SIZE
        for chunk in chunks
    )

    assert [c.chunk_index for c in chunks] == (
        list(range(len(chunks)))
    )


def test_character_overlap():

    text = "".join(
        chr(65 + (i % 26))
        for i in range(2000)
    )

    chunks = build_chunks(text)

    assert len(chunks) > 1

    assert (
        chunks[0].chunk_text[-CHUNK_OVERLAP:]
        == chunks[1].chunk_text[:CHUNK_OVERLAP]
    )


def test_page_aware_chunking():

    page_texts = [
        {
            "page_number": 1,
            "text": "Remote work policy.",
        },
        {
            "page_number": 2,
            "text": "",
        },
        {
            "page_number": 3,
            "text": "Security requirements.",
        },
    ]

    chunks = build_chunks(
        content=(
            "Remote work policy. "
            "Security requirements."
        ),
        page_texts=page_texts,
    )

    assert len(chunks) == 2

    assert chunks[0].page_number == 1
    assert chunks[1].page_number == 3

    assert chunks[0].chunk_index == 0
    assert chunks[1].chunk_index == 1


def test_blank_text_rejected():

    with pytest.raises(NoReadableTextError):
        build_chunks("   \n\n  ")


# ----------------------------
# Database and API integration tests
# ----------------------------

def test_automatic_manual_chunking(client):

    document_id = create_manual_document(
        client,
        "Company guidelines require manager approval.",
    )

    response = client.get(
        f"/api/v1/documents/{document_id}/chunks"
    )

    assert response.status_code == 200

    chunks = response.json()

    assert len(chunks) == 1
    assert chunks[0]["document_id"] == document_id
    assert chunks[0]["page_number"] is None


def test_automatic_txt_upload_chunking(client):

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "test_policy.txt",
                b"Employees must follow company policies.",
                "text/plain",
            ),
        },
        data={
            "title": "Text Policy",
            "department": "HR",
        },
    )

    assert response.status_code == 201

    document_id = response.json()["id"]

    chunks_response = client.get(
        f"/api/v1/documents/{document_id}/chunks"
    )

    assert chunks_response.status_code == 200
    assert len(chunks_response.json()) == 1


def test_automatic_pdf_page_chunks(client):

    buffer = BytesIO()

    pdf = canvas.Canvas(buffer)
    pdf.drawString(
        72, 750,
        "Remote work policy.",
    )
    pdf.showPage()

    pdf.drawString(
        72, 750,
        "Information security policy.",
    )
    pdf.save()

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "handbook.pdf",
                buffer.getvalue(),
                "application/pdf",
            ),
        },
        data={
            "title": "Test Handbook",
            "department": "HR",
        },
    )

    assert response.status_code == 201

    document_id = response.json()["id"]

    chunks_response = client.get(
        f"/api/v1/documents/{document_id}/chunks"
    )

    assert chunks_response.status_code == 200

    chunks = chunks_response.json()

    assert len(chunks) == 2

    assert chunks[0]["page_number"] == 1
    assert chunks[1]["page_number"] == 2


def test_existing_document_backfill(
    client,
    db_session,
):
    # Create a legacy document directly in the
    # test database, bypassing automatic chunking.
    document = Document(
        title="Legacy Document",
        department="HR",
        content="Previously stored company policy.",
    )

    db_session.add(document)
    db_session.commit()
    db_session.refresh(document)

    document_id = document.id

    url = f"/api/v1/documents/{document_id}/chunks"

    before = client.get(url)

    assert before.status_code == 200
    assert before.json() == []

    first = client.post(url)

    assert first.status_code == 200
    assert first.json()["chunk_count"] == 1
    assert first.json()["created"] is True

    first_chunks = client.get(url).json()

    second = client.post(url)

    assert second.status_code == 200
    assert second.json()["chunk_count"] == 1
    assert second.json()["created"] is False

    second_chunks = client.get(url).json()

    assert first_chunks == second_chunks


def test_missing_document(client):

    url = "/api/v1/documents/99999/chunks"

    assert client.get(url).status_code == 404

    assert client.post(url).status_code == 404


def test_chunk_pagination(client):

    document_id = create_manual_document(
        client,
        "Company security guidelines. " * 150,
    )

    response = client.get(
        f"/api/v1/documents/{document_id}/chunks"
        "?skip=1&limit=1"
    )

    assert response.status_code == 200

    chunks = response.json()

    assert len(chunks) == 1
    assert chunks[0]["chunk_index"] == 1


def test_cascade_delete(
    client,
    db_session,
):
    document_id = create_manual_document(
        client,
        "Temporary test policy. " * 100,
    )

    count_statement = (
        select(func.count())
        .select_from(DocumentChunk)
        .where(
            DocumentChunk.document_id == document_id
        )
    )

    before = db_session.scalar(count_statement)

    assert before > 0

    response = client.delete(
        f"/api/v1/documents/{document_id}"
    )

    assert response.status_code == 204

    db_session.expire_all()

    after = db_session.scalar(count_statement)

    assert after == 0


def test_blank_document_rollback(
    client,
    db_session,
):
    response = client.post(
        "/api/v1/documents/",
        json={
            "title": "Blank Document",
            "department": "HR",
            "content": "   ",
        },
    )

    assert response.status_code == 422

    count = db_session.scalar(
        select(func.count())
        .select_from(Document)
        .where(Document.title == "Blank Document")
    )

    assert count == 0
