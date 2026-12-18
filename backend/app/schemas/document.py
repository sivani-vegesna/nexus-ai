
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class DocumentCreate(BaseModel):
    title: str = Field(
        min_length=1,
        max_length=200,
    )

    department: Literal[
        "HR",
        "Finance",
        "Engineering",
        "Operations",
    ]

    content: str = Field(min_length=1)


class DocumentResponse(DocumentCreate):
    id: int
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )
