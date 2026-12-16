from typing import Literal
from pydantic import BaseModel, Field

class DocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    department: Literal[
        "HR","Finance","Engineering","Operations"
    ]
    content : str = Field(min_length=1)


class DocumentResponse(DocumentCreate)  :
    id:int  
