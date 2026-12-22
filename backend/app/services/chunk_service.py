
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.services.chunking_service import build_chunks


def add_chunks(
    db: Session,
    document: Document,
) -> int:

    drafts = build_chunks(
        content=document.content,
        page_texts=document.page_texts,
    )

    records = [
        DocumentChunk(
            document_id=document.id,
            chunk_index=draft.chunk_index,
            chunk_text=draft.chunk_text,
            page_number=draft.page_number,
            char_count=draft.char_count,
        )
        for draft in drafts
    ]

    db.add_all(records)

    return len(records)


def list_chunks(
    db: Session,
    document_id: int,
    skip: int = 0,
    limit: int = 100,
):

    statement = (
        select(DocumentChunk)
        .where(
            DocumentChunk.document_id == document_id
        )
        .order_by(DocumentChunk.chunk_index)
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(statement).all()


def ensure_chunks(
    db: Session,
    document_id: int,
) -> tuple[int, bool] | None:

    try:
        statement = (
            select(Document)
            .where(Document.id == document_id)
            .with_for_update()
        )

        document = db.scalars(statement).first()

        if document is None:
            db.rollback()
            return None

        existing_count = db.scalar(
            select(func.count())
            .select_from(DocumentChunk)
            .where(
                DocumentChunk.document_id
                == document_id
            )
        ) or 0

        if existing_count > 0:
            db.commit()
            return existing_count, False

        chunk_count = add_chunks(
            db,
            document,
        )

        db.commit()

        return chunk_count, True

    except Exception:
        db.rollback()
        raise
