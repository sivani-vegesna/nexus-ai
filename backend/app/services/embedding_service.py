import math

from functools import lru_cache


EMBEDDING_MODEL_NAME = (
    "sentence-transformers/all-MiniLM-L6-v2"
)

EMBEDDING_DIMENSION = 384
EMBEDDING_BATCH_SIZE = 32


class EmbeddingError(Exception):
    """Raised when embedding generation fails."""


class EmbeddingInputTooLongError(EmbeddingError):
    """Raised when text exceeds the model's token limit."""


@lru_cache(maxsize=1)
def get_embedding_model():

    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(
        EMBEDDING_MODEL_NAME,
        device="cpu",
    )


def embed_texts(
    texts: list[str],
) -> list[list[float]]:

    if not texts:
        return []

    try:

        if any(not text.strip() for text in texts):

            raise EmbeddingError(
                "Cannot embed empty text."
            )

        model = get_embedding_model()

        tokenized = model.tokenizer(
            texts,
            add_special_tokens=True,
            truncation=False,
            padding=False,
        )

        for index, tokens in enumerate(
            tokenized["input_ids"]
        ):

            if len(tokens) > model.max_seq_length:

                raise EmbeddingInputTooLongError(
                    f"Input {index} exceeds the "
                    "embedding model's token limit."
                )

        embeddings = model.encode(
            texts,
            batch_size=EMBEDDING_BATCH_SIZE,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )

        vectors = embeddings.tolist()

        if len(vectors) != len(texts):

            raise EmbeddingError(
                "Unexpected number of embeddings."
            )

        for vector in vectors:

            if len(vector) != EMBEDDING_DIMENSION:

                raise EmbeddingError(
                    "Unexpected embedding dimension."
                )

            if not all(
                math.isfinite(value)
                for value in vector
            ):

                raise EmbeddingError(
                    "Embedding contains invalid values."
                )

            if not any(vector):

                raise EmbeddingError(
                    "Embedding is a zero vector."
                )

        return vectors

    except EmbeddingError:

        raise

    except Exception as exc:

        raise EmbeddingError(
            "Embedding generation failed."
        ) from exc