
import hashlib
from io import BytesIO

import pytest
from pypdf import PdfWriter
from reportlab.pdfgen import canvas

from app.services.ingestion_service import (
    MAX_FILE_SIZE,
    extract_document,
)


def make_sample_pdf():
    buffer = BytesIO()

    pdf = canvas.Canvas(buffer)

    pdf.drawString(
        72, 750,
        "Employees may work remotely three days per week.",
    )
    pdf.showPage()

    pdf.drawString(
        72, 750,
        "Manager approval is required.",
    )
    pdf.save()

    return buffer.getvalue()


def upload(
    client,
    filename,
    data,
    department="HR",
):
    return client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                filename,
                data,
                "application/octet-stream",
            )
        },
        data={
            "title": "Test Company Policy",
            "department": department,
        },
    )


def test_txt_upload(client):
    data = b"Employees may work remotely."

    response = upload(
        client,
        "policy.txt",
        data,
    )

    assert response.status_code == 201

    result = response.json()

    assert result["content"] == data.decode()
    assert result["file_type"] == "txt"
    assert result["original_filename"] == "policy.txt"
    assert result["file_size_bytes"] == len(data)
    assert result["page_count"] is None
    assert result["file_sha256"] == (
        hashlib.sha256(data).hexdigest()
    )


def test_pdf_upload(client):
    response = upload(
        client,
        "handbook.pdf",
        make_sample_pdf(),
    )

    assert response.status_code == 201

    result = response.json()

    assert result["file_type"] == "pdf"
    assert result["page_count"] == 2
    assert "Manager approval" in result["content"]


def test_pdf_page_boundaries():
    result = extract_document(
        "handbook.pdf",
        make_sample_pdf(),
    )

    assert result.page_count == 2

    assert result.page_texts[0]["page_number"] == 1

    assert result.page_texts[1]["page_number"] == 2

    assert "Manager approval" in (
        result.page_texts[1]["text"]
    )


def test_duplicate_upload(client):
    data = b"Company policy."

    first = upload(
        client,
        "policy.txt",
        data,
    )

    second = upload(
        client,
        "renamed_policy.txt",
        data,
    )

    assert first.status_code == 201
    assert second.status_code == 409


def test_same_file_different_department(client):
    data = b"Shared company policy."

    first = upload(
        client,
        "policy.txt",
        data,
        department="HR",
    )

    second = upload(
        client,
        "policy.txt",
        data,
        department="Finance",
    )

    assert first.status_code == 201
    assert second.status_code == 201


@pytest.mark.parametrize(
    "filename,data,expected_status",
    [
        ("empty.txt", b"", 400),
        ("photo.jpg", b"fake image", 415),
        ("broken.pdf", b"%PDF-invalid", 422),
        ("invalid.txt", b"\xff\xfe", 422),
        ("blank.txt", b"   \n\n", 422),
        ("binary.txt", b"abc\x00def", 422),
    ],
)
def test_invalid_upload(
    client,
    filename,
    data,
    expected_status,
):
    response = upload(
        client,
        filename,
        data,
    )

    assert response.status_code == expected_status


def test_oversized_upload(client):
    data = b"a" * (MAX_FILE_SIZE + 1)

    response = upload(
        client,
        "large.txt",
        data,
    )

    assert response.status_code == 413


def test_pdf_without_readable_text(client):
    buffer = BytesIO()

    writer = PdfWriter()
    writer.add_blank_page(
        width=612,
        height=792,
    )
    writer.write(buffer)

    response = upload(
        client,
        "blank.pdf",
        buffer.getvalue(),
    )

    assert response.status_code == 422


def test_invalid_department(client):
    response = upload(
        client,
        "policy.txt",
        b"Test content.",
        department="Unknown",
    )

    assert response.status_code == 422


def test_manual_creation_still_works(client):
    response = client.post(
        "/api/v1/documents/",
        json={
            "title": "Manual policy",
            "department": "HR",
            "content": "Manually entered content.",
        },
    )

    assert response.status_code == 201

    assert response.json()["original_filename"] is None
    assert response.json()["file_sha256"] is None
