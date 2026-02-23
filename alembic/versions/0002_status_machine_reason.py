"""status machine enums + history reason

Revision ID: 0002_status_machine_reason
Revises: 0001_init
Create Date: 2026-02-18
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "0002_status_machine_reason"
down_revision = "0001_init"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Idempotent change: some DBs already have 'reason' column.
    # PostgreSQL supports IF NOT EXISTS on ADD COLUMN.
    op.execute("ALTER TABLE animal_status_history ADD COLUMN IF NOT EXISTS reason TEXT")


def downgrade() -> None:
    # Idempotent downgrade (PostgreSQL)
    op.execute("ALTER TABLE animal_status_history DROP COLUMN IF EXISTS reason")
