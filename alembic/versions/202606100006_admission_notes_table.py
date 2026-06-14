"""admission notes separate table

Revision ID: 202606100006
Revises: 202606100005
Create Date: 2026-06-11
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "202606100006"
down_revision: Union[str, None] = "202606100005"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "admission_notes",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("admission_id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("note_type", sa.String(length=50), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("attachment_file_name", sa.String(length=255), nullable=True),
        sa.Column("attachment_stored_name", sa.String(length=255), nullable=True),
        sa.Column("attachment_content_type", sa.String(length=100), nullable=True),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["admission_id"], ["admissions.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenant.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_admission_notes_admission_id", "admission_notes", ["admission_id"])
    op.create_index("ix_admission_notes_tenant_id", "admission_notes", ["tenant_id"])

    bind = op.get_bind()
    inspector = sa.inspect(bind)
    admission_columns = {column["name"] for column in inspector.get_columns("admissions")}

    if "notes_summary" in admission_columns:
        op.execute(
            sa.text(
                """
                INSERT INTO admission_notes (
                    id,
                    admission_id,
                    tenant_id,
                    note_type,
                    summary,
                    attachment_file_name,
                    attachment_stored_name,
                    attachment_content_type,
                    created_by,
                    created_at,
                    updated_at
                )
                SELECT
                    gen_random_uuid(),
                    id,
                    tenant_id,
                    'notes_ready',
                    notes_summary,
                    notes_attachment_file_name,
                    notes_attachment_stored_name,
                    notes_attachment_content_type,
                    created_by,
                    COALESCE(updated_at, created_at, now()),
                    COALESCE(updated_at, created_at, now())
                FROM admissions
                WHERE notes_summary IS NOT NULL
                """
            )
        )
        op.drop_column("admissions", "notes_attachment_content_type")
        op.drop_column("admissions", "notes_attachment_stored_name")
        op.drop_column("admissions", "notes_attachment_file_name")
        op.drop_column("admissions", "notes_summary")


def downgrade() -> None:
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

    op.execute(
        sa.text(
            """
            UPDATE admissions AS a
            SET
                notes_summary = n.summary,
                notes_attachment_file_name = n.attachment_file_name,
                notes_attachment_stored_name = n.attachment_stored_name,
                notes_attachment_content_type = n.attachment_content_type
            FROM (
                SELECT DISTINCT ON (admission_id)
                    admission_id,
                    summary,
                    attachment_file_name,
                    attachment_stored_name,
                    attachment_content_type
                FROM admission_notes
                WHERE note_type = 'notes_ready'
                ORDER BY admission_id, created_at DESC
            ) AS n
            WHERE a.id = n.admission_id
            """
        )
    )

    op.drop_index("ix_admission_notes_tenant_id", table_name="admission_notes")
    op.drop_index("ix_admission_notes_admission_id", table_name="admission_notes")
    op.drop_table("admission_notes")
