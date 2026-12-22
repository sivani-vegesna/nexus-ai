
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ChunkResponse(BaseModel):

    id: int
    document_id: int
    chunk_index: int
    chunk_text: str
    page_number: int | None
    char_count: int
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )


class ChunkBuildResponse(BaseModel):

    document_id: int
    chunk_count: int
    created: bool
