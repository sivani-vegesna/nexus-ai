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