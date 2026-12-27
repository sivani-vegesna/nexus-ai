"""add chunk embeddings

Revision ID: 99b777947050
Revises: f3b9e4eb9d20
Create Date: 2026-12-26 17:59:09.884220

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import VECTOR

# revision identifiers, used by Alembic.
revision: str = '99b777947050'
down_revision: Union[str, Sequence[str], None] = 'f3b9e4eb9d20'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    op.execute(
        "CREATE EXTENSION IF NOT EXISTS vector"
    )

    op.add_column(
        "document_chunks",
        sa.Column(
            "embedding",
            VECTOR(384),
            nullable=True,
        ),
    )

    op.add_column(
        "document_chunks",
        sa.Column(
            "embedding_model",
            sa.String(length=100),
            nullable=True,
        ),
    )


def downgrade() -> None:

    op.drop_column(
        "document_chunks",
        "embedding_model",
    )

    op.drop_column(
        "document_chunks",
        "embedding",
    )
