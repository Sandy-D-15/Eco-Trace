import importlib.util
from pathlib import Path

from alembic.migration import MigrationContext
from alembic.operations import Operations
import pytest
from sqlalchemy import create_engine, inspect, text


def _migration_module():
    migration_file = (
        Path(__file__).parents[1]
        / "migrations"
        / "versions"
        / "20261104_03_phase6_operations.py"
    )
    spec = importlib.util.spec_from_file_location("phase6_operations_migration", migration_file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_phase6_migration_adds_schema_and_preserves_legacy_rows():
    engine = create_engine("sqlite:///:memory:")
    with engine.begin() as connection:
        connection.exec_driver_sql(
            "CREATE TABLE users (id INTEGER PRIMARY KEY, full_name VARCHAR(120), "
            "email VARCHAR(150), password_hash VARCHAR(255), role VARCHAR(40), is_active BOOLEAN)"
        )
        connection.exec_driver_sql(
            "CREATE TABLE waste_reports (id INTEGER PRIMARY KEY, status VARCHAR(30))"
        )
        connection.exec_driver_sql(
            "CREATE TABLE vehicles (id INTEGER PRIMARY KEY, registration_number VARCHAR(30), "
            "capacity_kg FLOAT, assigned_worker_id INTEGER)"
        )
        connection.exec_driver_sql(
            "CREATE TABLE collection_tasks (id INTEGER PRIMARY KEY, task_code VARCHAR(30), "
            "report_id INTEGER, assigned_by INTEGER, assigned_worker_id INTEGER, "
            "vehicle_id INTEGER, status VARCHAR(30), scheduled_at DATETIME)"
        )
        connection.execute(
            text(
                "INSERT INTO users VALUES "
                "(1, 'Legacy worker', 'legacy@example.test', 'hash', 'worker', 1)"
            )
        )
        connection.execute(text("INSERT INTO waste_reports VALUES (1, 'Approved')"))
        connection.execute(
            text("INSERT INTO vehicles VALUES (1, 'LEGACY-01', 500, 1)")
        )
        connection.execute(
            text(
                "INSERT INTO collection_tasks "
                "(id, task_code, report_id, status) VALUES (1, 'LEGACY-TASK', 1, 'Queued')"
            )
        )

        migration = _migration_module()
        context = MigrationContext.configure(connection)
        with Operations.context(context):
            migration.upgrade()

        inspector = inspect(connection)
        tables = set(inspector.get_table_names())
        assert {
            "worker_profiles",
            "assignments",
            "collection_evidence",
            "collection_activities",
        } <= tables
        assert {"capacity_unit", "fuel_type"} <= {
            column["name"] for column in inspector.get_columns("vehicles")
        }
        assert {
            "estimated_waste_quantity",
            "quantity_unit",
            "priority",
            "created_by",
        } <= {
            column["name"] for column in inspector.get_columns("collection_tasks")
        }
        worker_fks = {
            tuple(fk["constrained_columns"]): fk["referred_table"]
            for fk in inspector.get_foreign_keys("worker_profiles")
        }
        assignment_fks = {
            tuple(fk["constrained_columns"]): fk["referred_table"]
            for fk in inspector.get_foreign_keys("assignments")
        }
        evidence_fks = {
            tuple(fk["constrained_columns"]): fk["referred_table"]
            for fk in inspector.get_foreign_keys("collection_evidence")
        }
        activity_fks = {
            tuple(fk["constrained_columns"]): fk["referred_table"]
            for fk in inspector.get_foreign_keys("collection_activities")
        }
        assert worker_fks[("user_id",)] == "users"
        assert assignment_fks == {
            ("collection_request_id",): "collection_tasks",
            ("worker_id",): "worker_profiles",
            ("vehicle_id",): "vehicles",
            ("assigned_by",): "users",
        }
        assert evidence_fks[("assignment_id",)] == "assignments"
        assert activity_fks == {
            ("collection_request_id",): "collection_tasks",
            ("assignment_id",): "assignments",
            ("actor_id",): "users",
        }
        assert {
            tuple(item["column_names"])
            for item in inspector.get_unique_constraints("worker_profiles")
        } == {("user_id",), ("employee_code",)}
        assert {
            tuple(item["column_names"])
            for item in inspector.get_unique_constraints("collection_evidence")
        } == {("assignment_id",)}
        assert connection.execute(
            text("SELECT registration_number, capacity_unit, fuel_type FROM vehicles WHERE id = 1")
        ).one() == ("LEGACY-01", "kg", None)
        assert connection.execute(
            text("SELECT task_code, status, priority, created_by FROM collection_tasks WHERE id = 1")
        ).one() == ("LEGACY-TASK", "Queued", "Normal", None)
        with pytest.raises(RuntimeError, match="restore a verified database backup"):
            migration.downgrade()
    engine.dispose()
