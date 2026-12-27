from pydantic import BaseModel, ConfigDict, Field


class SearchRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    query: str = Field(
        min_length=1,
        max_length=1000,
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=20,
    )

    department: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )

    min_similarity: float | None = Field(
        default=None,
        ge=-1.0,
        le=1.0,
    )


class SearchResult(BaseModel):

    chunk_id: int
    document_id: int
    document_title: str
    department: str
    original_filename: str | None
    chunk_index: int
    page_number: int | None
    chunk_text: str
    similarity_score: float


class SearchResponse(BaseModel):

    query: str
    top_k: int
    total_results: int
    embedding_model: str
    results: list[SearchResult]