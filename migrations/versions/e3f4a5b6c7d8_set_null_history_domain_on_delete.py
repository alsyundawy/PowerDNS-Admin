"""Set preserved history domain references to null on delete and add composite indexes

Revision ID: e3f4a5b6c7d8
Revises: d2e3f4a5b6c7
Create Date: 2026-08-02 00:00:00.000000

"""

import sqlalchemy as sa
from alembic import op

revision = "e3f4a5b6c7d8"
down_revision = "d2e3f4a5b6c7"
branch_labels = None
depends_on = None

COMPOSITE_INDEXES = (
    ("history", "ix_history_domain_id_created_on", ["domain_id", "created_on"]),
    ("domain_user", "ix_domain_user_user_domain", ["user_id", "domain_id"]),
    ("account_user", "ix_account_user_user_account", ["user_id", "account_id"]),
    ("domain_setting", "ix_domain_setting_domain_setting", ["domain_id", "setting"]),
)


def _has_index(inspector, table_name, index_name, columns):
    for idx in inspector.get_indexes(table_name):
        if idx.get("name") == index_name or idx.get("column_names") == columns:
            return True
    return False


def _drop_domain_fk(inspector):
    fks = inspector.get_foreign_keys("history")
    named = [fk["name"] for fk in fks if fk.get("constrained_columns") == ["domain_id"] and fk.get("name")]
    with op.batch_alter_table("history", schema=None) as batch_op:
        for fk_name in named:
            batch_op.drop_constraint(fk_name, type_="foreignkey")
        batch_op.create_foreign_key(
            "fk_domain_id",
            "domain",
            ["domain_id"],
            ["id"],
            ondelete="SET NULL",
        )


def upgrade():
    # SQLite commonly runs without FK enforcement; clean up dangling rows first
    # so recreating the foreign key succeeds across SQLite, MySQL, and PostgreSQL.
    op.execute(
        sa.text(
            """
            UPDATE history
            SET domain_id = NULL
            WHERE domain_id IS NOT NULL
              AND NOT EXISTS (
                  SELECT 1
                  FROM domain
                  WHERE domain.id = history.domain_id
              )
            """
        )
    )

    inspector = sa.inspect(op.get_bind())
    _drop_domain_fk(inspector)

    inspector = sa.inspect(op.get_bind())
    for table_name, index_name, columns in COMPOSITE_INDEXES:
        if not _has_index(inspector, table_name, index_name, columns):
            op.create_index(index_name, table_name, columns, unique=False)


def downgrade():
    inspector = sa.inspect(op.get_bind())
    for table_name, index_name, _columns in COMPOSITE_INDEXES:
        existing_names = {idx.get("name") for idx in inspector.get_indexes(table_name)}
        if index_name in existing_names:
            op.drop_index(index_name, table_name=table_name)

    inspector = sa.inspect(op.get_bind())
    fks = inspector.get_foreign_keys("history")
    named = [fk["name"] for fk in fks if fk.get("constrained_columns") == ["domain_id"] and fk.get("name")]
    with op.batch_alter_table("history", schema=None) as batch_op:
        for fk_name in named:
            batch_op.drop_constraint(fk_name, type_="foreignkey")
        batch_op.create_foreign_key(
            "fk_domain_id",
            "domain",
            ["domain_id"],
            ["id"],
        )
