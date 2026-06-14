"""admission notes summary and attachment fields

Revision ID: 202606100005
Revises: 202606100004
Create Date: 2026-06-10
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "202606100005"
down_revision: Union[str, None] = "202606100004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("admissions", sa.Column("notes_summary", sa.Text(), nullable=True))
    op.add_column(
        "admissions",
        sa.Column("notes_attachment_file_name", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "admissions",
        sa.Column("notes_attachment_stored_name", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "admissions",
        sa.Column("notes_attachment_content_type", sa.String(length=100), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("admissions", "notes_attachment_content_type")
    op.drop_column("admissions", "notes_attachment_stored_name")
    op.drop_column("admissions", "notes_attachment_file_name")
    op.drop_column("admissions", "notes_summary")
