from pydantic import BaseModel


class EmbeddingBuildResponse(BaseModel):

    document_id: int

    total_chunks: int

    embedded_now: int

    already_embedded: int

    embedding_model: str

    dimensions: int