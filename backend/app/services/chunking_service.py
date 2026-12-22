
from dataclasses import dataclass

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
)


CHUNK_SIZE = 800
CHUNK_OVERLAP = 120


class NoReadableTextError(Exception):
    pass


@dataclass(frozen=True)
class ChunkDraft:
    chunk_index: int
    chunk_text: str
    page_number: int | None
    char_count: int


def build_chunks(
    content: str,
    page_texts: list[dict] | None = None,
) -> list[ChunkDraft]:

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", " ", ""],
    )

    chunks: list[ChunkDraft] = []

    if page_texts:
        sources = [
            (
                page["page_number"],
                page["text"],
            )
            for page in page_texts
        ]

    else:
        sources = [
            (None, content)
        ]

    for page_number, text in sources:

        if not text.strip():
            continue

        split_texts = splitter.split_text(text)

        for chunk_text in split_texts:

            chunk_text = chunk_text.strip()

            if not chunk_text:
                continue

            chunk = ChunkDraft(
                chunk_index=len(chunks),
                chunk_text=chunk_text,
                page_number=page_number,
                char_count=len(chunk_text),
            )

            chunks.append(chunk)

    if not chunks:
        raise NoReadableTextError(
            "The document contains no readable text "
            "to generate chunks."
        )

    return chunks
