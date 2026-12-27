# NexusAI — Enterprise Knowledge & Intelligence Platform

## Overview

NexusAI is an enterprise AI platform designed to unify organizational knowledge across documents, databases and external APIs, providing intelligent responses with source citations and secure access controls.

## Business Problem

Enterprise information is distributed across multiple systems, making it difficult for employees to retrieve accurate information efficiently.

## Planned Features

- Enterprise document ingestion
- Retrieval-Augmented Generation (RAG)
- Semantic and hybrid search
- AI-generated answers with citations
- Role-based access control
- Multiple enterprise data connectors
- AI evaluation and observability
- AWS cloud deployment

## Technology Stack

Python, FastAPI, PostgreSQL, pgvector, React, TypeScript, LangChain, Docker and AWS.

## Current Progress

### Day 1 — Backend Foundations
- FastAPI REST APIs
- Pydantic request validation
- Initial automated tests
- Customer requirements documentation

### Day 2 — Database Integration
- PostgreSQL running in Docker
- SQLAlchemy ORM and Psycopg
- Alembic database migrations
- Persistent document storage
- Pagination and database readiness checks
- Isolated database integration testing

### Day 3 — Document Ingestion
- Multipart PDF and TXT file upload API
- PDF text extraction and page-level metadata
- Text normalization and file validation
- SHA-256 duplicate detection
- Database schema extension
- Automated ingestion and regression tests

### Next Milestone
Document chunking and preparation for vector embedding generation.
### Day 4 — Document Chunking

- Implemented recursive character-based text chunking using LangChain.
- Preserved PDF page metadata for future source citations.
- Introduced a relational document_chunks table.
- Implemented automatic chunk generation during document ingestion.
- Added idempotent backfill for existing documents.
- Added paginated chunk retrieval APIs.
- Implemented atomic document and chunk persistence.
- Added automated chunking and database integration tests.

### Day 5 - Embedding Integration

- Integrated Sentence Transformers for local inference.
- Generated 384-dimensional document embeddings.
- Extended PostgreSQL with pgvector storage.
- Implemented batch embedding generation.
- Added idempotent processing and retry handling.
- Added automated API and database integration tests.
- Prepared document chunks for semantic retrieval.

### Day 6 - Semantic Search

- Implemented semantic search using pgvector.
- Added cosine similarity-based ranking.
- Implemented Top-K retrieval.
- Added department and similarity filters.
- Returned document metadata and source passages.
- Added automated semantic search integration tests.
- Prepared the retrieval layer for RAG integration.

### Next Milestone

Embedding generation, pgvector integration and vector similarity search.