# NexusAI Embedding Architecture

## Objective

Convert document chunks into numerical
representations suitable for semantic retrieval.

## Embedding Model

- Model: sentence-transformers/all-MiniLM-L6-v2
- Dimensions: 384
- Execution: Local CPU
- Batch size: 32
- Normalized embeddings: Enabled

## Database Design

The document_chunks table contains two additional
fields:

- embedding: VECTOR(384)
- embedding_model: VARCHAR(100)

Both fields allow NULL values to support previously
created chunks.

## API Endpoint

POST /api/v1/documents/{document_id}/embeddings

The endpoint generates embeddings for chunks
without vectors or chunks using a different model.

## Reliability

- Input validation
- Embedding dimension validation
- Token limit validation
- Database transactions
- Row-level locking
- Idempotent processing
- Retry support

## Testing Strategy

- Mock model inference in automated tests
- Test PostgreSQL persistence
- Verify idempotency
- Verify model failure handling
- Check existing API functionality

## Current Limitations

- Embeddings are generated synchronously.
- Generation is manually triggered through an API.
- Large documents require background processing.
- Chunking uses character counts instead of tokens.
- Semantic retrieval is not implemented yet.
- Model version and revision should be pinned
  before production deployment.

## Next Steps

Implement semantic search using cosine distance
and retrieve relevant document chunks.