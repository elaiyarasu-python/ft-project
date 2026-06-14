"""config schedule and admin tables

Revision ID: 202606100002
Revises: 202606100001
Create Date: 2026-06-10
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "202606100002"
down_revision: Union[str, None] = "202606100001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "dropdown_options",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("module", sa.String(length=50), nullable=False),
        sa.Column("field_key", sa.String(length=50), nullable=False),
        sa.Column("label", sa.String(length=100), nullable=False),
        sa.Column("value", sa.String(length=100), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_dropdown_options_module", "dropdown_options", ["module"])
    op.create_index("ix_dropdown_options_field_key", "dropdown_options", ["field_key"])

    op.create_table(
        "tenant_module_toggles",
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("admissions_enabled", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("rta_enabled", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("discharge_enabled", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("addon_enabled", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("csr_enabled", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("scheduling_enabled", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("chat_enabled", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("reports_enabled", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenant.id"]),
        sa.PrimaryKeyConstraint("tenant_id"),
    )

    op.create_table(
        "notification_settings",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=100), nullable=False),
        sa.Column("label", sa.String(length=255), nullable=False),
        sa.Column("hours_before", sa.Integer(), nullable=False),
        sa.Column("channel", sa.String(length=50), nullable=False),
        sa.Column("enabled", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )

    op.create_table(
        "schedule_entries",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("provider_id", sa.Uuid(), nullable=False),
        sa.Column("schedule_date", sa.Date(), nullable=False),
        sa.Column("facility_group", sa.String(length=100), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["provider_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenant.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_schedule_entries_tenant_id", "schedule_entries", ["tenant_id"])
    op.create_index("ix_schedule_entries_provider_id", "schedule_entries", ["provider_id"])
    op.create_index("ix_schedule_entries_schedule_date", "schedule_entries", ["schedule_date"])

    op.add_column("tasks", sa.Column("notes", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("tasks", "notes")
    op.drop_index("ix_schedule_entries_schedule_date", table_name="schedule_entries")
    op.drop_index("ix_schedule_entries_provider_id", table_name="schedule_entries")
    op.drop_index("ix_schedule_entries_tenant_id", table_name="schedule_entries")
    op.drop_table("schedule_entries")
    op.drop_table("notification_settings")
    op.drop_table("tenant_module_toggles")
    op.drop_index("ix_dropdown_options_field_key", table_name="dropdown_options")
    op.drop_index("ix_dropdown_options_module", table_name="dropdown_options")
    op.drop_table("dropdown_options")
