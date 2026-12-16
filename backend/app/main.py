
from fastapi import FastAPI
from app.api.documents import router as documents_router
app = FastAPI(
    title="NexusAI",
    description="Enterprise Knowledge and Intelligence Platform",
    version="0.1.0"
)

app.include_router(documents_router)

@app.get("/")
def root():
    return {
        "message": "Welcome to NexusAI",
        "version": "0.1.0"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "nexus-ai-backend"
    }
