"""Widen user otp_secret for compliant 160-bit TOTP secrets

Revision ID: e5f6a7b8c9d0
Revises: e3f4a5b6c7d8
Create Date: 2026-11-29 00:00:00.000000

"""

import sqlalchemy as sa
from alembic import op

revision = "e5f6a7b8c9d0"
down_revision = "e3f4a5b6c7d8"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("user", schema=None) as batch_op:
        batch_op.alter_column(
            "otp_secret",
            existing_type=sa.String(length=16),
            type_=sa.String(length=64),
            nullable=True,
        )


def downgrade():
    with op.batch_alter_table("user", schema=None) as batch_op:
        batch_op.alter_column(
            "otp_secret",
            existing_type=sa.String(length=64),
            type_=sa.String(length=16),
            nullable=True,
        )
