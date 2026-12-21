
import hashlib
import re
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader


MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_PDF_PAGES = 100
MAX_TEXT_CHARS = 1_000_000

ALLOWED_EXTENSIONS = {".pdf", ".txt"}


class IngestionError(Exception):

    def __init__(
        self,
        message: str,
        status_code: int = 422,
    ):
        super().__init__(message)
        self.status_code = status_code


@dataclass
class IngestedDocument:
    content: str
    original_filename: str
    file_type: str
    file_size_bytes: int
    file_sha256: str
    page_count: int | None
    page_texts: list[dict] | None


def normalize_text(text: str) -> str:

    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")
    text = text.replace("\x00", "")

    text = re.sub(r"[ \t]+", " ", text)

    text = "\n".join(
        line.strip()
        for line in text.split("\n")
    )

    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def extract_pdf(
    data: bytes,
) -> tuple[str, int, list[dict]]:

    if not data.startswith(b"%PDF-"):
        raise IngestionError(
            "The uploaded file is not a valid PDF."
        )

    try:
        reader = PdfReader(BytesIO(data))

        if reader.is_encrypted:
            raise IngestionError(
                "Password-protected PDFs are not supported."
            )

        page_count = len(reader.pages)

        if page_count > MAX_PDF_PAGES:
            raise IngestionError(
                "PDF exceeds the 100-page limit.",
                status_code=413,
            )

        page_texts = []
        total_chars = 0

        for page_number, page in enumerate(
            reader.pages,
            start=1,
        ):
            text = normalize_text(
                page.extract_text() or ""
            )

            total_chars += len(text)

            if total_chars > MAX_TEXT_CHARS:
                raise IngestionError(
                    "Extracted text exceeds the allowed limit.",
                    status_code=413,
                )

            page_texts.append({
                "page_number": page_number,
                "text": text,
            })

        content = "\n\n".join(
            page["text"]
            for page in page_texts
        ).strip()

        if not content:
            raise IngestionError(
                "No readable text was found. "
                "Scanned PDFs may require OCR."
            )

        return content, page_count, page_texts

    except IngestionError:
        raise

    except Exception as exc:
        raise IngestionError(
            "Unable to read the PDF. "
            "The file may be corrupted or unsupported."
        ) from exc


def extract_txt(data: bytes) -> str:

    try:
        text = data.decode("utf-8-sig")

    except UnicodeDecodeError as exc:
        raise IngestionError(
            "TXT files must use UTF-8 encoding."
        ) from exc

    if any(
        ord(char) < 32 and char not in "\n\r\t"
        for char in text
    ):
        raise IngestionError(
            "The TXT file contains unsupported control characters."
        )

    return normalize_text(text)


def extract_document(
    filename: str,
    data: bytes,
) -> IngestedDocument:

    filename = filename.replace("\\", "/").split("/")[-1]

    if (
        not filename.strip()
        or len(filename) > 255
        or any(ord(char) < 32 for char in filename)
    ):
        raise IngestionError(
            "Invalid filename.",
            status_code=400,
        )

    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise IngestionError(
            "Only PDF and TXT files are supported.",
            status_code=415,
        )

    if not data:
        raise IngestionError(
            "The uploaded file is empty.",
            status_code=400,
        )

    if len(data) > MAX_FILE_SIZE:
        raise IngestionError(
            "File exceeds the 10 MiB size limit.",
            status_code=413,
        )

    page_count = None
    page_texts = None

    if extension == ".pdf":
        content, page_count, page_texts = extract_pdf(
            data
        )

    else:
        content = extract_txt(data)

    if not content.strip():
        raise IngestionError(
            "The document contains no readable text."
        )

    if len(content) > MAX_TEXT_CHARS:
        raise IngestionError(
            "Extracted text exceeds the allowed limit.",
            status_code=413,
        )

    file_hash = hashlib.sha256(data).hexdigest()

    return IngestedDocument(
        content=content,
        original_filename=filename,
        file_type=extension.lstrip("."),
        file_size_bytes=len(data),
        file_sha256=file_hash,
        page_count=page_count,
        page_texts=page_texts,
    )
