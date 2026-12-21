

from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Document(Base):
    __tablename__ = "documents"

    __table_args__ = (
        CheckConstraint(
            "department IN "
            "('HR', 'Finance', 'Engineering', 'Operations')",
            name="ck_documents_department",
        ),
        UniqueConstraint(
            "department",
            "file_sha256",
            name="uq_documents_department_file_sha256",
        ),
    )

    # Existing Day 2 columns

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    department: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # New Day 3 columns

    original_filename: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    file_type: Mapped[str | None] = mapped_column(
        String(10),
        nullable=True,
    )

    file_size_bytes: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    file_sha256: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
    )

    page_count: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    page_texts: Mapped[list[dict] | None] = mapped_column(
        JSONB(none_as_null=True),
        nullable=True,
    )
