"""Baseline: separate schemas for the audit log and call content.

Revision ID: 0001
Revises:
"""

from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA audit")
    op.execute("CREATE SCHEMA content")


def downgrade() -> None:
    op.execute("DROP SCHEMA content")
    op.execute("DROP SCHEMA audit")
