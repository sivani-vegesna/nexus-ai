# NexusAI — Database Design

## Database Selection

PostgreSQL was selected because NexusAI requires relational data storage, transactional consistency, structured metadata and future vector search capabilities through pgvector.

## Architecture

FastAPI uses SQLAlchemy ORM and Psycopg to communicate with PostgreSQL. Database sessions are managed through FastAPI dependency injection.

## Schema Management

Alembic manages database schema migrations, allowing controlled and versioned changes without recreating the entire database.

## Current Schema

The documents table contains:

- id: Unique document identifier.
- title: Document title.
- department: Organizational department.
- content: Document text.
- created_at: Record creation timestamp.

## Engineering Decisions

- Docker provides a reproducible local database environment.
- Persistent volumes preserve database records.
- SQLAlchemy separates database operations from API logic.
- Environment variables protect configuration from being hardcoded.
- Pagination limits the number of records returned by API requests.
- A separate test database isolates automated tests from application data.

## Current Limitations

Authentication, tenant isolation, document embeddings and advanced retrieval have not yet been implemented.

## Future Enhancements

Document metadata, chunk storage, vector embeddings, hybrid retrieval, organizational access controls and production database deployment.

## Day 3 — Document Ingestion Schema Extension

The documents table has been extended with optional file metadata columns.

PDF page-level text is stored using PostgreSQL JSONB. This preserves page references for future document chunking and source citations.

A composite unique constraint on department and SHA-256 file hash enforces exact-file duplicate prevention at the database level.

These changes are managed through a second Alembic migration. Existing manually created documents remain compatible because the new metadata columns are nullable.
## Day 4 — Document Chunking Schema

The document_chunks table establishes a one-to-many relationship with the documents table through a document_id foreign key.

Each chunk preserves its original document association, sequential chunk index, page number where available, text, character count and creation timestamp.

A composite unique constraint prevents duplicate chunk indices for a document. Cascading deletion removes chunks when their parent document is deleted.

Document and chunk creation are performed within the same database transaction to preserve data consistency.

The schema change is managed through a dedicated Alembic migration.

## Day 5: Vector Embeddings

The document_chunks table now includes:

| Column | Type | Nullable |
|--------|------|----------|
| embedding | VECTOR(384) | Yes |
| embedding_model | VARCHAR(100) | Yes |

Embeddings represent the semantic meaning of
document chunks.

The model identifier is stored to support model
tracking and future re-embedding operations.

The pgvector PostgreSQL extension enables vector
storage and similarity calculations.