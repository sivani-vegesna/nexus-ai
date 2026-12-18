
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document import Document
from app.schemas.document import DocumentCreate


def create_document(
    db: Session,
    payload: DocumentCreate,
):
    document = Document(
        **payload.model_dump()
    )

    db.add(document)

    try:
        db.commit()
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
