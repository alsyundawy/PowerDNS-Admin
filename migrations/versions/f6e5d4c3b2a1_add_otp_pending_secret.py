"""Add pending TOTP enrollment secret column to user table

Revision ID: f6e5d4c3b2a1
Revises: e5f6a7b8c9d0
Create Date: 2026-11-29 00:00:01.000000

"""

import sqlalchemy as sa
from alembic import op

revision = "f6e5d4c3b2a1"
down_revision = "e5f6a7b8c9d0"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("user", schema=None) as batch_op:
        batch_op.add_column(sa.Column("otp_pending_secret", sa.String(length=64), nullable=True))


def downgrade():
    with op.batch_alter_table("user", schema=None) as batch_op:
        batch_op.drop_column("otp_pending_secret")
