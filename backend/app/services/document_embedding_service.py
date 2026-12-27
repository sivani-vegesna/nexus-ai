from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.document_chunk import DocumentChunk

from app.services import embedding_service


class DocumentHasNoChunksError(Exception):
    """Raised when a document has no chunks."""


def generate_document_embeddings(
    db: Session,
    document_id: int,
) -> dict | None:

    try:

        document = db.scalar(
            select(Document)
            .where(Document.id == document_id)
            .with_for_update()
        )

        if document is None:

            db.rollback()
            return None

        chunks = db.scalars(
            select(DocumentChunk)
            .where(
                DocumentChunk.document_id == document_id
            )
            .order_by(DocumentChunk.chunk_index)
        ).all()

        if not chunks:

            raise DocumentHasNoChunksError(
                "Document has no chunks."
            )

        pending_chunks = [
            chunk
            for chunk in chunks
            if (
                chunk.embedding is None
                or chunk.embedding_model
                != embedding_service.EMBEDDING_MODEL_NAME
            )
        ]

        total_chunks = len(chunks)
        embedded_now = len(pending_chunks)

        if pending_chunks:

            texts = [
                chunk.chunk_text
                for chunk in pending_chunks
            ]

            vectors = embedding_service.embed_texts(
                texts
            )

            if len(vectors) != len(pending_chunks):

                raise embedding_service.EmbeddingError(
                    "Embedding count does not match chunk count."
                )

            for chunk, vector in zip(
                pending_chunks,
                vectors,
            ):

                chunk.embedding = vector

                chunk.embedding_model = (
                    embedding_service.EMBEDDING_MODEL_NAME
                )

        db.commit()

        return {
            "document_id": document_id,
            "total_chunks": total_chunks,
            "embedded_now": embedded_now,
            "already_embedded": (
                total_chunks - embedded_now
            ),
            "embedding_model": (
                embedding_service.EMBEDDING_MODEL_NAME
            ),
            "dimensions": (
                embedding_service.EMBEDDING_DIMENSION
            ),
        }

    except Exception:

        db.rollback()
        raise