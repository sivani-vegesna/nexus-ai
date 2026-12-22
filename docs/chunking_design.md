# NexusAI — Document Chunking Design

## Objective

Prepare enterprise documents for efficient retrieval and vector embedding generation by dividing extracted text into smaller, meaningful chunks.

## Chunking Strategy

NexusAI uses LangChain's RecursiveCharacterTextSplitter.

Configuration:

- Chunk size: 800 characters.
- Target chunk overlap: 120 characters.
- Length measurement: character count.
- Separators: paragraph boundaries, newlines, spaces and individual characters.

PDF documents are processed page by page to preserve source-page metadata. Text files and manually entered documents do not have physical page numbers.

## Database Architecture

A new document_chunks table stores the chunk index, text, page number, character count and creation timestamp.

The document_id foreign key establishes a one-to-many relationship with the documents table.

A composite unique constraint prevents duplicate chunk indices within the same document. ON DELETE CASCADE removes child chunks when their parent document is deleted.

## Application Workflow

New documents automatically generate chunks during document creation.

Existing documents can be processed using an idempotent chunk generation endpoint without re-uploading the original files.

The parent document and its chunks are saved within a single database transaction.

## API Endpoints

POST /api/v1/documents/{document_id}/chunks

Generates missing document chunks.

GET /api/v1/documents/{document_id}/chunks

Retrieves stored chunks with pagination.

## Engineering Decisions

- Separate text processing from database persistence.
- Preserve PDF page information for future citations.
- Maintain stable chunk identifiers.
- Use database constraints and row-level locking to prevent duplicate chunk generation.
- Validate the complete pipeline using unit and integration tests.

## Current Limitations

- Character-based chunking rather than model-specific token-based chunking.
- Fixed chunking configuration has not yet been benchmarked.
- Processing occurs synchronously.
- Existing chunks are not automatically regenerated when configuration changes.
- Vector embeddings and semantic retrieval have not yet been implemented.

## Next Milestone

Generate vector embeddings for document chunks and store them using PostgreSQL and pgvector.