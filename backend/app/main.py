

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.documents import router as documents_router
from app.core.database import get_db
from app.api.search import router as search_router


app = FastAPI(
    title="NexusAI",
    description="Enterprise Knowledge and Intelligence Platform",
    version="0.2.0",
)

app.include_router(documents_router)
app.include_router(search_router)

@app.get("/")
def root():
    return {
        "message": "Welcome to NexusAI",
        "version": "0.2.0",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "nexus-ai-backend",
    }


@app.get("/ready")
def readiness_check(
    db: Session = Depends(get_db),
):
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        )

    return {
        "status": "ready",
        "database": "connected",
    }
