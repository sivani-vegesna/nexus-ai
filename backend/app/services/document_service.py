
from app.services import chunk_service
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.document import Document
from app.schemas.document import DocumentCreate
from app.services.ingestion_service import IngestedDocument


class DuplicateDocumentError(Exception):
    pass


def create_document(
    db: Session,
    payload: DocumentCreate,
    ingested: IngestedDocument | None = None,
):
    metadata = {}

    if ingested is not None:
        metadata = {
            "original_filename":
                ingested.original_filename,
            "file_type":
                ingested.file_type,
            "file_size_bytes":
                ingested.file_size_bytes,
            "file_sha256":
                ingested.file_sha256,
            "page_count":
                ingested.page_count,
            "page_texts":
                ingested.page_texts,
        }

    document = Document(
        **payload.model_dump(),
        **metadata,
    )

    db.add(document)

    try:
        db.flush()

        chunk_service.add_chunks(
          db,
          document,
        )

        db.commit()
        
    except IntegrityError as exc:
        db.rollback()

        diag = getattr(exc.orig, "diag", None)

        constraint_name = getattr(
            diag,
            "constraint_name",
            None,
        )

        if (
            constraint_name
            == "uq_documents_department_file_sha256"
        ):
            raise DuplicateDocumentError(
                "This file already exists in the department."
            ) from exc

        raise

    except Exception:
        db.rollback()
        raise

    db.refresh(document)

    return document


def list_documents(
    db: Session,
    skip: int = 0,
    limit: int = 100,
):
    statement = (
        select(Document)
        .order_by(Document.id)
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(statement).all()


def get_document(
    db: Session,
    document_id: int,
):
    return db.get(Document, document_id)


def delete_document(
    db: Session,
    document: Document,
):
    db.delete(document)

    try:
        db.commit()

    except Exception:
        db.rollback()
        raise
