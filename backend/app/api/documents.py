from fastapi import APIRouter, HTTPException, status

from app.schemas.document import (
    DocumentCreate,
    DocumentResponse
)
router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Documents"]
)
documents: list[DocumentResponse] = []

@router.post(
    "/",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_document(document: DocumentCreate):
    new_document = DocumentResponse(
        id=len(documents) + 1,
        **document.model_dump()
    )

    documents.append(new_document)

    return new_document
@router.get(
    "/",
    response_model=list[DocumentResponse]
)
def list_documents():
    return documents

@router.get(
    "/{document_id}",
    response_model=DocumentResponse
)
def get_document(document_id: int):
    for document in documents:
        if document.id == document_id:
            return document

    raise HTTPException(
        status_code=404,
        detail="Document not found"
    )