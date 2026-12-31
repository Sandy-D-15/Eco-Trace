"""Add duplicate review metadata without dropping existing report data.

Revision ID: 20261104_01
Revises:
Create Date: 2026-11-04
"""
from alembic import op
import sqlalchemy as sa


revision = "20261104_01"
down_revision = None
branch_labels = None
depends_on = None


def _column_names(table_name):
    return {column["name"] for column in sa.inspect(op.get_bind()).get_columns(table_name)}


def _ensure_index(table_name, index_name, columns):
    indexes = sa.inspect(op.get_bind()).get_indexes(table_name)
    if not any(index["name"] == index_name for index in indexes):
        op.create_index(index_name, table_name, columns)


def upgrade():
    inspector = sa.inspect(op.get_bind())
    tables = set(inspector.get_table_names())
    if "waste_reports" not in tables:
        raise RuntimeError(
            "The Phase 1-3 waste_reports table must exist before applying this migration."
        )

    report_columns = _column_names("waste_reports")
    required_report_columns = {
        "duplicate_status",
        "possible_duplicate_of",
        "duplicate_checked_at",
    }
    if not required_report_columns.issubset(report_columns):
        with op.batch_alter_table("waste_reports") as batch_op:
            if "duplicate_status" not in report_columns:
                batch_op.add_column(sa.Column("duplicate_status", sa.String(length=40), nullable=True))
            if "possible_duplicate_of" not in report_columns:
                batch_op.add_column(
                    sa.Column(
                        "possible_duplicate_of",
                        sa.Integer(),
                        sa.ForeignKey(
                            "waste_reports.id",
                            name="fk_waste_reports_possible_duplicate_of",
                            ondelete="SET NULL",
                        ),
                        nullable=True,
                    )
                )
            if "duplicate_checked_at" not in report_columns:
                batch_op.add_column(
                    sa.Column("duplicate_checked_at", sa.DateTime(timezone=True), nullable=True)
                )

    tables = set(sa.inspect(op.get_bind()).get_table_names())
    if "duplicate_report_matches" not in tables:
        op.create_table(
            "duplicate_report_matches",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "source_report_id",
                sa.Integer(),
                sa.ForeignKey("waste_reports.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "matched_report_id",
                sa.Integer(),
                sa.ForeignKey("waste_reports.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("pair_key", sa.String(length=50), nullable=True),
            sa.Column("text_similarity", sa.Float(), nullable=False, server_default="0"),
            sa.Column("geo_similarity", sa.Float(), nullable=False, server_default="0"),
            sa.Column("category_similarity", sa.Float(), nullable=False, server_default="0"),
            sa.Column("time_similarity", sa.Float(), nullable=False, server_default="0"),
            sa.Column("distance_meters", sa.Float(), nullable=True),
            sa.Column("overall_score", sa.Float(), nullable=False),
            sa.Column(
                "review_status",
                sa.String(length=40),
                nullable=False,
                server_default="Pending Review",
            ),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column(
                "reviewed_by",
                sa.Integer(),
                sa.ForeignKey(
                    "users.id",
                    name="fk_duplicate_report_matches_reviewed_by",
                    ondelete="SET NULL",
                ),
                nullable=True,
            ),
            sa.UniqueConstraint(
                "source_report_id",
                "matched_report_id",
                name="uq_report_duplicate_pair",
            ),
            sa.UniqueConstraint("pair_key", name="uq_duplicate_report_pair_key"),
        )

    match_columns = _column_names("duplicate_report_matches")
    missing_match_columns = {
        "distance_meters": sa.Column("distance_meters", sa.Float(), nullable=True),
        "pair_key": sa.Column("pair_key", sa.String(length=50), nullable=True),
        "reviewed_at": sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        "reviewed_by": sa.Column(
            "reviewed_by",
            sa.Integer(),
            sa.ForeignKey(
                "users.id",
                name="fk_duplicate_report_matches_reviewed_by",
                ondelete="SET NULL",
            ),
            nullable=True,
        ),
    }
    if any(name not in match_columns for name in missing_match_columns):
        with op.batch_alter_table("duplicate_report_matches") as batch_op:
            for name, column in missing_match_columns.items():
                if name not in match_columns:
                    batch_op.add_column(column)

    _ensure_index("waste_reports", "ix_waste_reports_duplicate_status", ["duplicate_status"])
    for column in ("source_report_id", "matched_report_id", "overall_score", "review_status"):
        _ensure_index(
            "duplicate_report_matches",
            f"ix_duplicate_report_matches_{column}",
            [column],
        )

    connection = op.get_bind()
    existing_pairs = connection.execute(
        sa.text(
            "SELECT id, source_report_id, matched_report_id, pair_key "
            "FROM duplicate_report_matches ORDER BY id"
        )
    ).all()
    seen_pair_keys = set()
    for row in existing_pairs:
        pair_key = f"{min(row.source_report_id, row.matched_report_id)}:{max(row.source_report_id, row.matched_report_id)}"
        if pair_key in seen_pair_keys:
            continue
        seen_pair_keys.add(pair_key)
        if row.pair_key is not None:
            continue
        connection.execute(
            sa.text(
                "UPDATE duplicate_report_matches SET pair_key = :pair_key WHERE id = :id"
            ),
            {"pair_key": pair_key, "id": row.id},
        )

    unique_constraints = sa.inspect(op.get_bind()).get_unique_constraints(
        "duplicate_report_matches"
    )
    if not any(
        constraint.get("name") == "uq_duplicate_report_pair_key"
        for constraint in unique_constraints
    ):
        if op.get_bind().dialect.name == "sqlite":
            with op.batch_alter_table("duplicate_report_matches") as batch_op:
                batch_op.create_unique_constraint(
                    "uq_duplicate_report_pair_key",
                    ["pair_key"],
                )
        else:
            op.create_unique_constraint(
                "uq_duplicate_report_pair_key",
                "duplicate_report_matches",
                ["pair_key"],
            )

    unique_constraints = sa.inspect(op.get_bind()).get_unique_constraints(
        "duplicate_report_matches"
    )
    if not any(
        constraint.get("name") == "uq_report_duplicate_pair"
        for constraint in unique_constraints
    ):
        if op.get_bind().dialect.name == "sqlite":
            with op.batch_alter_table("duplicate_report_matches") as batch_op:
                batch_op.create_unique_constraint(
                    "uq_report_duplicate_pair",
                    ["source_report_id", "matched_report_id"],
                )
        else:
            op.create_unique_constraint(
                "uq_report_duplicate_pair",
                "duplicate_report_matches",
                ["source_report_id", "matched_report_id"],
            )


def downgrade():
    # Keep duplicate review history and its schema intact on downgrade.
    pass
