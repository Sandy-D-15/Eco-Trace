"""Add QR code verification and resident reward points structures.

Revision ID: 20261109_06
Revises: 20261109_05
Create Date: 2026-11-09
"""
from alembic import op
import sqlalchemy as sa


revision = "20261109_06"
down_revision = "20261109_05"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tables = set(inspector.get_table_names())

    # 1. qr_codes table
    if "qr_codes" not in tables:
        op.create_table(
            "qr_codes",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("code", sa.String(length=64), nullable=False),
            sa.Column("label", sa.String(length=120), nullable=False),
            sa.Column(
                "qr_type",
                sa.String(length=30),
                server_default="Collection Point",
                nullable=False,
            ),
            sa.Column("latitude", sa.Float(), nullable=True),
            sa.Column("longitude", sa.Float(), nullable=True),
            sa.Column("address", sa.String(length=255), nullable=True),
            sa.Column(
                "collection_task_id",
                sa.Integer(),
                sa.ForeignKey("collection_tasks.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column(
                "is_active",
                sa.Boolean(),
                server_default=sa.true(),
                nullable=False,
            ),
            sa.Column(
                "created_by",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                server_default=sa.func.current_timestamp(),
                nullable=False,
            ),
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=True),
                server_default=sa.func.current_timestamp(),
                nullable=False,
            ),
            sa.Column("deactivated_at", sa.DateTime(timezone=True), nullable=True),
        )
        op.create_index("ix_qr_codes_code", "qr_codes", ["code"], unique=True)
        op.create_index("ix_qr_codes_is_active", "qr_codes", ["is_active"])
        op.create_index("ix_qr_codes_collection_task_id", "qr_codes", ["collection_task_id"])

    # 2. qr_verifications table
    if "qr_verifications" not in tables:
        op.create_table(
            "qr_verifications",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "qr_code_id",
                sa.Integer(),
                sa.ForeignKey("qr_codes.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column("scanned_code", sa.String(length=128), nullable=False),
            sa.Column(
                "worker_id",
                sa.Integer(),
                sa.ForeignKey("worker_profiles.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "assignment_id",
                sa.Integer(),
                sa.ForeignKey("assignments.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "collection_task_id",
                sa.Integer(),
                sa.ForeignKey("collection_tasks.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("latitude", sa.Float(), nullable=True),
            sa.Column("longitude", sa.Float(), nullable=True),
            sa.Column("distance_meters", sa.Float(), nullable=True),
            sa.Column(
                "verification_status",
                sa.String(length=30),
                server_default="Verified",
                nullable=False,
            ),
            sa.Column(
                "verification_method",
                sa.String(length=30),
                server_default="Camera Scan",
                nullable=False,
            ),
            sa.Column("failure_reason", sa.String(length=255), nullable=True),
            sa.Column(
                "verified_at",
                sa.DateTime(timezone=True),
                server_default=sa.func.current_timestamp(),
                nullable=False,
            ),
        )
        op.create_index("ix_qr_verifications_worker_id", "qr_verifications", ["worker_id"])
        op.create_index("ix_qr_verifications_assignment_id", "qr_verifications", ["assignment_id"])
        op.create_index("ix_qr_verifications_collection_task_id", "qr_verifications", ["collection_task_id"])
        op.create_index("ix_qr_verifications_status", "qr_verifications", ["verification_status"])

    # 3. reward_accounts table
    if "reward_accounts" not in tables:
        op.create_table(
            "reward_accounts",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "user_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("points_balance", sa.Integer(), server_default="0", nullable=False),
            sa.Column("total_points_earned", sa.Integer(), server_default="0", nullable=False),
            sa.Column("total_points_redeemed", sa.Integer(), server_default="0", nullable=False),
            sa.Column(
                "tier",
                sa.String(length=30),
                server_default="Bronze",
                nullable=False,
            ),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                server_default=sa.func.current_timestamp(),
                nullable=False,
            ),
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=True),
                server_default=sa.func.current_timestamp(),
                nullable=False,
            ),
        )
        op.create_index("ix_reward_accounts_user_id", "reward_accounts", ["user_id"], unique=True)

    # 4. reward_transactions table
    if "reward_transactions" not in tables:
        op.create_table(
            "reward_transactions",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "account_id",
                sa.Integer(),
                sa.ForeignKey("reward_accounts.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "user_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "report_id",
                sa.Integer(),
                sa.ForeignKey("waste_reports.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column("points", sa.Integer(), nullable=False),
            sa.Column(
                "transaction_type",
                sa.String(length=30),
                server_default="Earned",
                nullable=False,
            ),
            sa.Column("reference_key", sa.String(length=120), nullable=False),
            sa.Column("description", sa.String(length=255), nullable=False),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                server_default=sa.func.current_timestamp(),
                nullable=False,
            ),
        )
        op.create_index("ix_reward_transactions_account_id", "reward_transactions", ["account_id"])
        op.create_index("ix_reward_transactions_user_id", "reward_transactions", ["user_id"])
        op.create_index("ix_reward_transactions_report_id", "reward_transactions", ["report_id"])
        op.create_index("ix_reward_transactions_reference_key", "reward_transactions", ["reference_key"], unique=True)


def downgrade():
    op.drop_table("reward_transactions")
    op.drop_table("reward_accounts")
    op.drop_table("qr_verifications")
    op.drop_table("qr_codes")

