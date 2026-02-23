"""bid-animal many-to-many

Revision ID: 0004_bid_animal_m2m
Revises: 0003_animal_special_mark_table
Create Date: 2026-02-20
"""

from alembic import op
import sqlalchemy as sa

revision = "0004_bid_animal_m2m"
down_revision = "0003_animal_special_mark_table"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1) Create association table (idempotent-ish: will fail if exists, so we guard)
    bind = op.get_bind()
    insp = sa.inspect(bind)

    existing_tables = set(insp.get_table_names())
    if "bid_animal" not in existing_tables:
        op.create_table(
            "bid_animal",
            sa.Column("bid_id", sa.Integer(), sa.ForeignKey("bid.id", ondelete="CASCADE"), primary_key=True),
            sa.Column("animal_id", sa.Integer(), sa.ForeignKey("animal.id", ondelete="CASCADE"), primary_key=True),
        )
        op.create_index("ix_bid_animal_bid_id", "bid_animal", ["bid_id"])
        op.create_index("ix_bid_animal_animal_id", "bid_animal", ["animal_id"])

    # 2) If legacy column bid.animal_id exists, backfill and drop the column.
    cols = {c["name"] for c in insp.get_columns("bid")}
    if "animal_id" in cols:
        # backfill (skip nulls; ignore duplicates)
        op.execute("""
            INSERT INTO bid_animal (bid_id, animal_id)
            SELECT id AS bid_id, animal_id
            FROM bid
            WHERE animal_id IS NOT NULL
            ON CONFLICT DO NOTHING
        """)
        # drop column safely; FK constraint will be dropped automatically with the column
        op.execute("ALTER TABLE bid DROP COLUMN IF EXISTS animal_id")


def downgrade() -> None:
    # Re-create legacy animal_id column (nullable) and backfill first match per bid.
    bind = op.get_bind()
    insp = sa.inspect(bind)

    cols = {c["name"] for c in insp.get_columns("bid")}
    if "animal_id" not in cols:
        op.add_column("bid", sa.Column("animal_id", sa.Integer(), nullable=True))
        op.create_foreign_key("fk_bid_animal_id_animal", "bid", "animal", ["animal_id"], ["id"], ondelete="SET NULL")

    existing_tables = set(insp.get_table_names())
    if "bid_animal" in existing_tables:
        # backfill: pick smallest animal_id per bid
        op.execute("""
            UPDATE bid b
            SET animal_id = sub.animal_id
            FROM (
                SELECT bid_id, MIN(animal_id) AS animal_id
                FROM bid_animal
                GROUP BY bid_id
            ) sub
            WHERE b.id = sub.bid_id
        """)

        # drop association table
        op.drop_index("ix_bid_animal_animal_id", table_name="bid_animal")
        op.drop_index("ix_bid_animal_bid_id", table_name="bid_animal")
        op.drop_table("bid_animal")
