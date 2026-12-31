"""Add administrative report review metadata and report activity history.

Revision ID: 20261104_02
Revises: 20261104_01
Create Date: 2026-11-04
"""
from alembic import op
import sqlalchemy as sa


revision = "20261104_02"
down_revision = "20261104_01"
branch_labels = None
depends_on = None


def _columns(table_name):
    return {column["name"] for column in sa.inspect(op.get_bind()).get_columns(table_name)}


def _index(table_name, name, columns):
    indexes = sa.inspect(op.get_bind()).get_indexes(table_name)
    if not any(item["name"] == name for item in indexes):
        op.create_index(name, table_name, columns)


def upgrade():
    tables = set(sa.inspect(op.get_bind()).get_table_names())
    if "waste_reports" not in tables or "users" not in tables:
        raise RuntimeError("The existing users and waste_reports tables are required.")

    report_columns = _columns("waste_reports")
    additions = {
        "reviewed_by": sa.Column(
            "reviewed_by",
            sa.Integer(),
            sa.ForeignKey(
                "users.id",
                name="fk_waste_reports_reviewed_by",
                ondelete="SET NULL",
            ),
            nullable=True,
        ),
        "reviewed_at": sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        "rejection_reason": sa.Column("rejection_reason", sa.Text(), nullable=True),
    }
    if any(column not in report_columns for column in additions):
        with op.batch_alter_table("waste_reports") as batch:
            for name, column in additions.items():
                if name not in report_columns:
                    batch.add_column(column)

    report_columns = {column["name"]: column for column in sa.inspect(op.get_bind()).get_columns("waste_reports")}
    if not report_columns["latitude"]["nullable"] or not report_columns["longitude"]["nullable"]:
        with op.batch_alter_table("waste_reports") as batch:
            batch.alter_column(
                "latitude",
                existing_type=report_columns["latitude"]["type"],
                nullable=True,
            )
            batch.alter_column(
                "longitude",
                existing_type=report_columns["longitude"]["type"],
                nullable=True,
            )

    tables = set(sa.inspect(op.get_bind()).get_table_names())
    if "report_activities" not in tables:
        op.create_table(
            "report_activities",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "report_id",
                sa.Integer(),
                sa.ForeignKey("waste_reports.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "actor_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column("action", sa.String(length=40), nullable=False),
            sa.Column("previous_status", sa.String(length=30), nullable=True),
            sa.Column("new_status", sa.String(length=30), nullable=False),
            sa.Column("reason", sa.Text(), nullable=True),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.func.now(),
            ),
        )

    _index("waste_reports", "ix_waste_reports_reviewed_by", ["reviewed_by"])
    for column in ("report_id", "actor_id", "action", "created_at"):
        _index("report_activities", f"ix_report_activities_{column}", [column])


def downgrade():
    # Keep administrative audit history and review data intact on downgrade.
    pass
