from app.models.document_chunk import DocumentChunk
import pytest
from sqlalchemy import text

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import make_url

from app.core.config import settings
from app.core.database import Base, get_db
from app.main import app
from app.models.document import Document


test_url = make_url(
    settings.database_url
).set(database="nexus_test_db")


test_engine = create_engine(test_url)

TestSessionLocal = sessionmaker(
    bind=test_engine,
    expire_on_commit=False,
)


@pytest.fixture
def client():
    with test_engine.begin() as connection:
        connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))

    Base.metadata.create_all(test_engine)

    def override_get_db():
        db = TestSessionLocal()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = (
        override_get_db
    )

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(test_engine)

@pytest.fixture
def db_session(client):
    with TestSessionLocal() as db:
        yield db
