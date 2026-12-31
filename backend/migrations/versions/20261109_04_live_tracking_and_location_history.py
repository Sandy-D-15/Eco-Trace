"""Add location history and real-time tracking structures.

Revision ID: 20261109_04
Revises: 20261104_03
Create Date: 2026-11-09
"""
from alembic import op
import sqlalchemy as sa


revision = "20261109_04"
down_revision = "20261104_03"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tables = set(inspector.get_table_names())

    if "location_history" not in tables:
        op.create_table(
            "location_history",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "vehicle_id",
                sa.Integer(),
                sa.ForeignKey("vehicles.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column(
                "worker_id",
                sa.Integer(),
                sa.ForeignKey("worker_profiles.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "assignment_id",
                sa.Integer(),
                sa.ForeignKey("assignments.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column("latitude", sa.Float(), nullable=False),
            sa.Column("longitude", sa.Float(), nullable=False),
            sa.Column("accuracy", sa.Float(), nullable=True),
            sa.Column("speed", sa.Float(), nullable=True),
            sa.Column("heading", sa.Float(), nullable=True),
            sa.Column(
                "recorded_at",
                sa.DateTime(timezone=True),
                server_default=sa.text("CURRENT_TIMESTAMP"),
                nullable=False,
            ),
        )
        op.create_index(
            "ix_location_history_vehicle_id",
            "location_history",
            ["vehicle_id"],
        )
        op.create_index(
            "ix_location_history_worker_id",
            "location_history",
            ["worker_id"],
        )
        op.create_index(
            "ix_location_history_assignment_id",
            "location_history",
            ["assignment_id"],
        )
        op.create_index(
            "ix_location_history_recorded_at",
            "location_history",
            ["recorded_at"],
        )


def downgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tables = set(inspector.get_table_names())

    if "location_history" in tables:
        op.drop_index("ix_location_history_recorded_at", table_name="location_history")
        op.drop_index("ix_location_history_assignment_id", table_name="location_history")
        op.drop_index("ix_location_history_worker_id", table_name="location_history")
        op.drop_index("ix_location_history_vehicle_id", table_name="location_history")
        op.drop_table("location_history")

