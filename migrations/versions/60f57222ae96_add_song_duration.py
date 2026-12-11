"""add song duration

Revision ID: 60f57222ae96
Revises: f669b896b8db
Create Date: 2026-12-10 21:33:44.641585

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "60f57222ae96"
down_revision: str | Sequence[str] | None = "f669b896b8db"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    # Songs saved before this change get 3 min 30 s, a typical length.
    op.add_column(
        "songs",
        sa.Column("duration_sec", sa.Integer(), nullable=False, server_default="210"),
    )
    op.alter_column("songs", "duration_sec", server_default=None)
    op.create_check_constraint(
        "ck_songs_duration_positive", "songs", "duration_sec > 0"
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("ck_songs_duration_positive", "songs", type_="check")
    op.drop_column("songs", "duration_sec")
