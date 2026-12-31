"""Add worker, assignment, and collection evidence structures.

Revision ID: 20261104_03
Revises: 20261104_02
Create Date: 2026-11-04
"""
from alembic import op
import sqlalchemy as sa


revision = "20261104_03"
down_revision = "20261104_02"
branch_labels = None
depends_on = None


BASE_COLUMNS = {
    "users": {"id", "full_name", "email", "password_hash", "role", "is_active"},
    "waste_reports": {"id", "status"},
    "vehicles": {"id", "registration_number", "capacity_kg", "assigned_worker_id"},
    "collection_tasks": {
        "id",
        "task_code",
        "report_id",
        "assigned_by",
        "assigned_worker_id",
        "vehicle_id",
        "status",
        "scheduled_at",
    },
}
NEW_TABLES = {
    "worker_profiles",
    "assignments",
    "collection_evidence",
    "collection_activities",
}


def _column_names(inspector, table_name):
    return {column["name"] for column in inspector.get_columns(table_name)}


def _preflight():
    inspector = sa.inspect(op.get_bind())
    tables = set(inspector.get_table_names())
    missing_tables = set(BASE_COLUMNS) - tables
    if missing_tables:
        raise RuntimeError(
            "Phase 6 migration requires existing tables: "
            + ", ".join(sorted(missing_tables))
        )

    missing_columns = []
    for table_name, required in BASE_COLUMNS.items():
        missing = required - _column_names(inspector, table_name)
        if missing:
            missing_columns.append(f"{table_name}: {', '.join(sorted(missing))}")
    if missing_columns:
        raise RuntimeError(
            "Phase 6 migration preflight failed; existing schema differs: "
            + "; ".join(missing_columns)
        )

    if tables.intersection(NEW_TABLES):
        raise RuntimeError(
            "Phase 6 tables already exist before revision 20261104_03. "
            "Inspect the partial schema before retrying; no objects were changed."
        )

    vehicle_additions = {"capacity_unit", "fuel_type"}
    task_additions = {
        "estimated_waste_quantity",
        "quantity_unit",
        "priority",
        "created_by",
    }
    if vehicle_additions.intersection(_column_names(inspector, "vehicles")):
        raise RuntimeError("Phase 6 vehicle columns already exist before this revision.")
    if task_additions.intersection(_column_names(inspector, "collection_tasks")):
        raise RuntimeError("Phase 6 task columns already exist before this revision.")


def upgrade():
    _preflight()

    with op.batch_alter_table("vehicles") as batch:
        batch.add_column(
            sa.Column(
                "capacity_unit",
                sa.String(length=20),
                nullable=False,
                server_default="kg",
            )
        )
        batch.add_column(sa.Column("fuel_type", sa.String(length=30), nullable=True))

    with op.batch_alter_table("collection_tasks") as batch:
        batch.add_column(
            sa.Column("estimated_waste_quantity", sa.Numeric(10, 2), nullable=True)
        )
        batch.add_column(sa.Column("quantity_unit", sa.String(length=20), nullable=True))
        batch.add_column(
            sa.Column(
                "priority",
                sa.String(length=20),
                nullable=False,
                server_default="Normal",
            )
        )
        batch.add_column(
            sa.Column(
                "created_by",
                sa.Integer(),
                sa.ForeignKey(
                    "users.id",
                    name="fk_collection_tasks_created_by",
                    ondelete="SET NULL",
                ),
                nullable=True,
            )
        )
        batch.create_index("ix_collection_tasks_created_by", ["created_by"])

    op.create_table(
        "worker_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey(
                "users.id",
                name="fk_worker_profiles_user_id",
                ondelete="RESTRICT",
            ),
            nullable=False,
        ),
        sa.Column("employee_code", sa.String(length=30), nullable=False),
        sa.Column("department", sa.String(length=100), nullable=True),
        sa.Column("designation", sa.String(length=100), nullable=True),
        sa.Column("joining_date", sa.Date(), nullable=True),
        sa.Column(
            "availability_status",
            sa.String(length=20),
            nullable=False,
            server_default="Available",
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.current_timestamp(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.current_timestamp(),
        ),
        sa.UniqueConstraint("user_id", name="uq_worker_profiles_user_id"),
        sa.UniqueConstraint("employee_code", name="uq_worker_profiles_employee_code"),
    )
    op.create_index(
        "ix_worker_profiles_availability_status",
        "worker_profiles",
        ["availability_status"],
    )

    op.create_table(
        "assignments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "collection_request_id",
            sa.Integer(),
            sa.ForeignKey(
                "collection_tasks.id",
                name="fk_assignments_collection_request_id",
                ondelete="RESTRICT",
            ),
            nullable=False,
        ),
        sa.Column(
            "worker_id",
            sa.Integer(),
            sa.ForeignKey(
                "worker_profiles.id",
                name="fk_assignments_worker_id",
                ondelete="RESTRICT",
            ),
            nullable=False,
        ),
        sa.Column(
            "vehicle_id",
            sa.Integer(),
            sa.ForeignKey(
                "vehicles.id",
                name="fk_assignments_vehicle_id",
                ondelete="RESTRICT",
            ),
            nullable=False,
        ),
        sa.Column(
            "assigned_by",
            sa.Integer(),
            sa.ForeignKey(
                "users.id",
                name="fk_assignments_assigned_by",
                ondelete="SET NULL",
            ),
            nullable=True,
        ),
        sa.Column(
            "assigned_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.current_timestamp(),
        ),
        sa.Column("accepted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "assignment_status",
            sa.String(length=30),
            nullable=False,
            server_default="Assigned",
        ),
        sa.Column("admin_notes", sa.Text(), nullable=True),
        sa.Column("reassignment_reason", sa.Text(), nullable=True),
    )
    op.create_index(
        "ix_assignments_collection_request_status",
        "assignments",
        ["collection_request_id", "assignment_status"],
    )
    op.create_index(
        "ix_assignments_worker_status",
        "assignments",
        ["worker_id", "assignment_status"],
    )
    op.create_index(
        "ix_assignments_vehicle_status",
        "assignments",
        ["vehicle_id", "assignment_status"],
    )
    op.create_index("ix_assignments_assigned_by", "assignments", ["assigned_by"])
    op.create_index(
        "ix_assignments_assignment_status",
        "assignments",
        ["assignment_status"],
    )

    op.create_table(
        "collection_evidence",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "assignment_id",
            sa.Integer(),
            sa.ForeignKey(
                "assignments.id",
                name="fk_collection_evidence_assignment_id",
                ondelete="RESTRICT",
            ),
            nullable=False,
        ),
        sa.Column("before_image_path", sa.String(length=512), nullable=False),
        sa.Column("after_image_path", sa.String(length=512), nullable=False),
        sa.Column("collected_quantity", sa.Numeric(10, 2), nullable=False),
        sa.Column("quantity_unit", sa.String(length=20), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("latitude", sa.Float(), nullable=True),
        sa.Column("longitude", sa.Float(), nullable=True),
        sa.Column(
            "submitted_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.current_timestamp(),
        ),
        sa.Column(
            "verified_by",
            sa.Integer(),
            sa.ForeignKey(
                "users.id",
                name="fk_collection_evidence_verified_by",
                ondelete="SET NULL",
            ),
            nullable=True,
        ),
        sa.Column(
            "verification_status",
            sa.String(length=20),
            nullable=False,
            server_default="Pending",
        ),
        sa.Column("verification_reason", sa.Text(), nullable=True),
        sa.UniqueConstraint("assignment_id", name="uq_collection_evidence_assignment_id"),
    )
    op.create_index(
        "ix_collection_evidence_verification_status",
        "collection_evidence",
        ["verification_status"],
    )
    op.create_index(
        "ix_collection_evidence_submitted_at",
        "collection_evidence",
        ["submitted_at"],
    )

    op.create_table(
        "collection_activities",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "collection_request_id",
            sa.Integer(),
            sa.ForeignKey(
                "collection_tasks.id",
                name="fk_collection_activities_request_id",
                ondelete="RESTRICT",
            ),
            nullable=False,
        ),
        sa.Column(
            "assignment_id",
            sa.Integer(),
            sa.ForeignKey(
                "assignments.id",
                name="fk_collection_activities_assignment_id",
                ondelete="SET NULL",
            ),
            nullable=True,
        ),
        sa.Column(
            "actor_id",
            sa.Integer(),
            sa.ForeignKey(
                "users.id",
                name="fk_collection_activities_actor_id",
                ondelete="SET NULL",
            ),
            nullable=True,
        ),
        sa.Column("action", sa.String(length=40), nullable=False),
        sa.Column("previous_status", sa.String(length=30), nullable=True),
        sa.Column("new_status", sa.String(length=30), nullable=True),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.current_timestamp(),
        ),
    )
    op.create_index(
        "ix_collection_activities_request_id",
        "collection_activities",
        ["collection_request_id"],
    )
    op.create_index(
        "ix_collection_activities_assignment_id",
        "collection_activities",
        ["assignment_id"],
    )
    op.create_index(
        "ix_collection_activities_actor_id",
        "collection_activities",
        ["actor_id"],
    )
    op.create_index(
        "ix_collection_activities_action",
        "collection_activities",
        ["action"],
    )
    op.create_index(
        "ix_collection_activities_created_at",
        "collection_activities",
        ["created_at"],
    )


def downgrade():
    raise RuntimeError(
        "Phase 6 schema contains operational data; restore a verified database "
        "backup to roll back the migration."
    )
