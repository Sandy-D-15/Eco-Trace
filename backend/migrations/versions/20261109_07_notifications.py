"""Add notifications structure for residents, workers, and administrators.

Revision ID: 20261109_07
Revises: 20261109_06
Create Date: 2026-11-09
"""
from alembic import op
import sqlalchemy as sa


revision = "20261109_07"
down_revision = "20261109_06"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tables = set(inspector.get_table_names())

    if "notifications" not in tables:
        op.create_table(
            "notifications",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "recipient_user_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("role", sa.String(length=30), nullable=False),
            sa.Column("notification_type", sa.String(length=50), nullable=False),
            sa.Column("title", sa.String(length=150), nullable=False),
            sa.Column("message", sa.String(length=500), nullable=False),
            sa.Column("related_entity_type", sa.String(length=40), nullable=True),
            sa.Column("related_entity_id", sa.Integer(), nullable=True),
            sa.Column(
                "is_read",
                sa.Boolean(),
                server_default=sa.false(),
                nullable=False,
            ),
            sa.Column(
                "delivery_channel",
                sa.String(length=30),
                server_default="in_app",
                nullable=False,
            ),
            sa.Column("event_key", sa.String(length=140), nullable=True),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                server_default=sa.func.current_timestamp(),
                nullable=False,
            ),
            sa.Column("read_at", sa.DateTime(timezone=True), nullable=True),
        )
        op.create_index("ix_notifications_recipient_user_id", "notifications", ["recipient_user_id"])
        op.create_index("ix_notifications_role", "notifications", ["role"])
        op.create_index("ix_notifications_is_read", "notifications", ["is_read"])
        op.create_index("ix_notifications_notification_type", "notifications", ["notification_type"])
        op.create_index("ix_notifications_event_key", "notifications", ["event_key"], unique=True)
        op.create_index("ix_notifications_created_at", "notifications", ["created_at"])


def downgrade():
    op.drop_table("notifications")

