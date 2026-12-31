"""Add route optimization and stop sequence structures.

Revision ID: 20261109_05
Revises: 20261109_04
Create Date: 2026-11-09
"""
from alembic import op
import sqlalchemy as sa


revision = "20261109_05"
down_revision = "20261109_04"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tables = set(inspector.get_table_names())

    if "optimized_routes" not in tables:
        op.create_table(
            "optimized_routes",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("route_code", sa.String(length=32), nullable=False),
            sa.Column(
                "vehicle_id",
                sa.Integer(),
                sa.ForeignKey("vehicles.id", ondelete="RESTRICT"),
                nullable=False,
            ),
            sa.Column(
                "worker_id",
                sa.Integer(),
                sa.ForeignKey("worker_profiles.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column(
                "created_by",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column(
                "status",
                sa.String(length=30),
                server_default="Planned",
                nullable=False,
            ),
            sa.Column("start_latitude", sa.Float(), nullable=False),
            sa.Column("start_longitude", sa.Float(), nullable=False),
            sa.Column("total_distance_km", sa.Float(), nullable=False, default=0.0),
            sa.Column("total_duration_minutes", sa.Float(), nullable=False, default=0.0),
            sa.Column("original_distance_km", sa.Float(), nullable=True),
            sa.Column("distance_saved_km", sa.Float(), nullable=True, default=0.0),
            sa.Column("distance_saved_percent", sa.Float(), nullable=True, default=0.0),
            sa.Column("total_waste_kg", sa.Float(), nullable=True, default=0.0),
            sa.Column("optimization_algorithm", sa.String(length=60), nullable=False),
            sa.Column("routing_engine", sa.String(length=60), nullable=False),
            sa.Column("geometry_geojson", sa.Text(), nullable=True),
            sa.Column("notes", sa.Text(), nullable=True),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                server_default=sa.text("CURRENT_TIMESTAMP"),
                nullable=False,
            ),
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=True),
                server_default=sa.text("CURRENT_TIMESTAMP"),
                nullable=False,
            ),
        )
        op.create_index("ix_optimized_routes_route_code", "optimized_routes", ["route_code"], unique=True)
        op.create_index("ix_optimized_routes_vehicle_id", "optimized_routes", ["vehicle_id"])
        op.create_index("ix_optimized_routes_worker_id", "optimized_routes", ["worker_id"])
        op.create_index("ix_optimized_routes_status", "optimized_routes", ["status"])

    if "optimized_route_stops" not in tables:
        op.create_table(
            "optimized_route_stops",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "route_id",
                sa.Integer(),
                sa.ForeignKey("optimized_routes.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "collection_task_id",
                sa.Integer(),
                sa.ForeignKey("collection_tasks.id", ondelete="RESTRICT"),
                nullable=False,
            ),
            sa.Column("stop_order", sa.Integer(), nullable=False),
            sa.Column("latitude", sa.Float(), nullable=False),
            sa.Column("longitude", sa.Float(), nullable=False),
            sa.Column("address", sa.String(length=255), nullable=True),
            sa.Column("waste_category", sa.String(length=50), nullable=True),
            sa.Column("priority", sa.String(length=20), nullable=False, server_default="Normal"),
            sa.Column("estimated_quantity", sa.Float(), nullable=True),
            sa.Column("quantity_unit", sa.String(length=20), nullable=True, server_default="kg"),
            sa.Column("distance_from_prev_km", sa.Float(), nullable=False, default=0.0),
            sa.Column("duration_from_prev_mins", sa.Float(), nullable=False, default=0.0),
            sa.Column(
                "status",
                sa.String(length=30),
                server_default="Pending",
                nullable=False,
            ),
            sa.Column("visited_at", sa.DateTime(timezone=True), nullable=True),
        )
        op.create_index("ix_optimized_route_stops_route_id", "optimized_route_stops", ["route_id"])
        op.create_index("ix_optimized_route_stops_collection_task_id", "optimized_route_stops", ["collection_task_id"])
        op.create_index("ix_optimized_route_stops_status", "optimized_route_stops", ["status"])


def downgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tables = set(inspector.get_table_names())

    if "optimized_route_stops" in tables:
        op.drop_index("ix_optimized_route_stops_status", table_name="optimized_route_stops")
        op.drop_index("ix_optimized_route_stops_collection_task_id", table_name="optimized_route_stops")
        op.drop_index("ix_optimized_route_stops_route_id", table_name="optimized_route_stops")
        op.drop_table("optimized_route_stops")

    if "optimized_routes" in tables:
        op.drop_index("ix_optimized_routes_status", table_name="optimized_routes")
        op.drop_index("ix_optimized_routes_worker_id", table_name="optimized_routes")
        op.drop_index("ix_optimized_routes_vehicle_id", table_name="optimized_routes")
        op.drop_index("ix_optimized_routes_route_code", table_name="optimized_routes")
        op.drop_table("optimized_routes")

