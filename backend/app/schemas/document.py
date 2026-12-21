

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


Department = Literal[
    "HR",
    "Finance",
    "Engineering",
    "Operations",
]


class DocumentCreate(BaseModel):

    title: str = Field(
        min_length=1,
        max_length=200,
    )

    department: Department

    content: str = Field(min_length=1)


class DocumentResponse(DocumentCreate):

    id: int
    created_at: datetime

    original_filename: str | None = None
    file_type: str | None = None
    file_size_bytes: int | None = None
    file_sha256: str | None = None
    page_count: int | None = None

    model_config = ConfigDict(
        from_attributes=True
    )
