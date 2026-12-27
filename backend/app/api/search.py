from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.schemas.search import (
    SearchRequest,
    SearchResponse,
)

from app.services import (
    search_service,
    embedding_service,
)

from app.services.embedding_service import (
    EmbeddingError,
    EmbeddingInputTooLongError,
)

from app.core.database import get_db


router = APIRouter(
    prefix="/api/v1",
    tags=["Search"],
)


@router.post(
    "/search",
    response_model=SearchResponse,
)
def semantic_search(
    request: SearchRequest,
    db: Session = Depends(get_db),
):

    try:
        results = search_service.search_chunks(
            db=db,
            query=request.query,
            top_k=request.top_k,
            department=request.department,
            min_similarity=request.min_similarity,
        )

    except EmbeddingInputTooLongError as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except EmbeddingError as exc:

        raise HTTPException(
            status_code=503,
            detail="Search embedding generation is unavailable.",
        ) from exc

    return SearchResponse(
        query=request.query,
        top_k=request.top_k,
        total_results=len(results),
        embedding_model=embedding_service.EMBEDDING_MODEL_NAME,
        results=results,
    )