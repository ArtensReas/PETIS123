"""animal special marks table

Revision ID: 0003_animal_special_mark_table
Revises: 0002_status_machine_reason
Create Date: 2026-02-19
"""

from alembic import op
import sqlalchemy as sa

revision = "0003_animal_special_mark_table"
down_revision = "0002_status_machine_reason"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "animal_special_mark",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("animal_id", sa.Integer(), sa.ForeignKey("animal.id", ondelete="CASCADE"), nullable=False),
        sa.Column("mark", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_animal_special_mark_animal_id", "animal_special_mark", ["animal_id"])


def downgrade() -> None:
    op.drop_index("ix_animal_special_mark_animal_id", table_name="animal_special_mark")
    op.drop_table("animal_special_mark")
