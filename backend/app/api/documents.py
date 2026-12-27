from app.schemas.chunk import (
    ChunkResponse,
    ChunkBuildResponse,
)
from app.schemas.embedding import (
    EmbeddingBuildResponse,
)

from app.services import (
    document_embedding_service,
)

from app.services.embedding_service import (
    EmbeddingError,
    EmbeddingInputTooLongError,
)

from app.services.document_embedding_service import (
    DocumentHasNoChunksError,
)
from app.services import chunk_service

from app.services.chunking_service import (
    NoReadableTextError,
)

from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    Response,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.document import (
    Department,
    DocumentCreate,
    DocumentResponse,
)
from app.services import (
    document_service,
    ingestion_service,
)


router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Documents"],
)


# Existing manual document creation endpoint

@router.post(
    "/",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
)

@router.post(
    "/",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_document(
    document: DocumentCreate,
    db: Session = Depends(get_db),
):
    try:
        return document_service.create_document(
            db,
            document,
        )

    except NoReadableTextError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc



# New Day 3 file upload endpoint

@router.post(
    "/upload",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
def upload_document(
    file: Annotated[UploadFile, File()],
    title: Annotated[
        str,
        Form(min_length=1, max_length=200),
    ],
    department: Annotated[Department, Form()],
    db: Session = Depends(get_db),
):
    if not title.strip():
        raise HTTPException(
            status_code=422,
            detail="Document title cannot be blank.",
        )

    try:
        data = file.file.read(
            ingestion_service.MAX_FILE_SIZE + 1
        )

        ingested = ingestion_service.extract_document(
            filename=file.filename or "",
            data=data,
        )

        payload = DocumentCreate(
            title=title.strip(),
            department=department,
            content=ingested.content,
        )

        return document_service.create_document(
            db=db,
            payload=payload,
            ingested=ingested,
        )

    except ingestion_service.IngestionError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=str(exc),
        ) from exc

    except document_service.DuplicateDocumentError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc
    except NoReadableTextError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

# Existing document listing endpoint

@router.get(
    "/",
    response_model=list[DocumentResponse],
)
def list_documents(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return document_service.list_documents(
        db,
        skip,
        limit,
    )


# Existing single document retrieval endpoint



@router.post(
    "/{document_id}/chunks",
    response_model=ChunkBuildResponse,
)
def generate_document_chunks(
    document_id: int,
    db: Session = Depends(get_db),
):
    try:
        result = chunk_service.ensure_chunks(
            db,
            document_id,
        )

    except NoReadableTextError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    chunk_count, created = result

    return ChunkBuildResponse(
        document_id=document_id,
        chunk_count=chunk_count,
        created=created,
    )


@router.get(
    "/{document_id}/chunks",
    response_model=list[ChunkResponse],
)
def get_document_chunks(
    document_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
):
    document = document_service.get_document(
        db,
        document_id,
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    return chunk_service.list_chunks(
        db=db,
        document_id=document_id,
        skip=skip,
        limit=limit,
    )
@router.get(
    "/{document_id}",
    response_model=DocumentResponse,
)
def get_document(
    document_id: int,
    db: Session = Depends(get_db),
):
    document = document_service.get_document(
        db,
        document_id,
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    return document


# Existing document deletion endpoint

@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
):
    document = document_service.get_document(
        db,
        document_id,
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    document_service.delete_document(
        db,
        document,
    )

    return Response(status_code=204)
@router.post(
    "/{document_id}/embeddings",
    response_model=EmbeddingBuildResponse,
)
def generate_embeddings(
    document_id: int,
    db: Session = Depends(get_db),
):

    try:

        result = (
            document_embedding_service
            .generate_document_embeddings(
                db,
                document_id,
            )
        )

    except DocumentHasNoChunksError as exc:

        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc

    except EmbeddingInputTooLongError as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except EmbeddingError as exc:

        raise HTTPException(
            status_code=503,
            detail="Embedding generation is unavailable.",
        ) from exc

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    return result