# NexusAI Semantic Search Architecture

## Objective

Provide meaning-based retrieval across enterprise
documents using stored vector embeddings.

## API Endpoint

POST /api/v1/search

## Request Parameters

- query: User's natural-language question
- top_k: Maximum number of returned chunks
- department: Optional department filter
- min_similarity: Optional similarity threshold

## Retrieval Pipeline

1. Validate the search request.
2. Generate a query embedding.
3. Find chunks with compatible embeddings.
4. Apply optional metadata filters.
5. Calculate cosine distance using pgvector.
6. Sort and limit the results.
7. Return chunk text and source metadata.

## Ranking

Cosine similarity = 1 - cosine distance.

Higher similarity scores indicate more aligned
vector representations.

## Reliability

- Exclude missing embeddings.
- Exclude incompatible embedding models.
- Validate request parameters.
- Limit the number of returned results.
- Handle embedding generation failures.
- Support empty search results.
- Use deterministic ordering for ties.

## Testing

- Retrieval ranking
- Top-K behavior
- Department filtering
- Embedding compatibility
- Similarity threshold
- Empty results
- Request validation
- Model failure handling
- Token limit handling

## Current Limitations

- Exact vector search without an ANN index.
- No keyword or hybrid search yet.
- No reranking model.
- Department filters are not authorization.
- No automated evaluation of semantic relevance yet.

## Next Steps

Integrate an LLM with retrieved passages to
generate grounded answers and source citations.