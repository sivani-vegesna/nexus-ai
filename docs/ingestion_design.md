# NexusAI — Document Ingestion Design

## Objective

Enable enterprise users to upload existing PDF and TXT documents rather than manually entering their contents.

## Architecture

The ingestion pipeline consists of a FastAPI multipart upload endpoint, an independent document ingestion service, a document persistence service, SQLAlchemy ORM models and PostgreSQL storage.

## Processing Workflow

1. Receive the file, document title and department.
2. Validate filename, file extension and file size.
3. Extract text using pypdf or UTF-8 decoding.
4. Normalize whitespace while preserving paragraph structure.
5. Preserve individual PDF page numbers and text.
6. Generate a SHA-256 hash of the original file bytes.
7. Construct a validated document payload.
8. Store extracted text and metadata in PostgreSQL.
9. Return a structured API response.

## Supported File Types

- PDF documents with extractable text
- UTF-8 encoded TXT documents

## Resource Limits

- Maximum file size: 10 MiB
- Maximum PDF pages: 100
- Maximum extracted text: 1,000,000 characters

## Database Changes

Added original filename, file type, file size, SHA-256 hash, page count and page-level text metadata.

An Alembic migration extends the existing documents table while preserving previously stored records.

## Duplicate Detection

A composite unique constraint on department and file hash prevents identical files from being stored multiple times within the same department.

## Error Handling

Unsupported files, corrupted PDFs, empty documents, oversized files and duplicate uploads return appropriate HTTP error responses.

## Current Limitations

- Scanned PDFs require future OCR support.
- Original binary files are not retained.
- Authentication and tenant isolation have not yet been implemented.
- Processing is synchronous.
- Application-level limits do not provide complete protection from malicious uploads.
- Complex document layouts may require more advanced text extraction.
- File hashing identifies exact binary duplicates rather than semantic duplicates.

## Future Enhancements

Document chunking, embedding generation, vector indexing, background ingestion jobs, object storage, OCR and additional enterprise data connectors.