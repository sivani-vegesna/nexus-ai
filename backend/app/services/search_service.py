from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.services import embedding_service


def search_chunks(
    db: Session,
    query: str,
    top_k: int = 5,
    department: str | None = None,
    min_similarity: float | None = None,
) -> list[dict]:

    query_vector = embedding_service.embed_texts(
        [query]
    )[0]

    distance = DocumentChunk.embedding.cosine_distance(
        query_vector
    )

    statement = (
        select(
            DocumentChunk.id.label("chunk_id"),
            DocumentChunk.document_id,
            Document.title.label("document_title"),
            Document.department,
            Document.original_filename,
            DocumentChunk.chunk_index,
            DocumentChunk.page_number,
            DocumentChunk.chunk_text,
            distance.label("distance"),
        )
        .select_from(DocumentChunk)
        .join(
            Document,
            Document.id == DocumentChunk.document_id,
        )
        .where(
            DocumentChunk.embedding.is_not(None),
            DocumentChunk.embedding_model
            == embedding_service.EMBEDDING_MODEL_NAME,
        )
    )

    if department is not None:

        statement = statement.where(
            Document.department == department
        )

    if min_similarity is not None:

        statement = statement.where(
            distance <= 1.0 - min_similarity
        )

    statement = (
        statement
        .order_by(
            distance.asc(),
            DocumentChunk.id.asc(),
        )
        .limit(top_k)
    )

    rows = db.execute(statement).all()

    results = []

    for row in rows:

        similarity = 1.0 - float(row.distance)

        similarity = max(
            -1.0,
            min(1.0, similarity),
        )

        results.append(
            {
                "chunk_id": row.chunk_id,
                "document_id": row.document_id,
                "document_title": row.document_title,
                "department": row.department,
                "original_filename": row.original_filename,
                "chunk_index": row.chunk_index,
                "page_number": row.page_number,
                "chunk_text": row.chunk_text,
                "similarity_score": similarity,
            }
        )

    return results