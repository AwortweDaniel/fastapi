"""create post table

Revision ID: e559bfae3a23
Revises: 
Create Date: 2026-12-11 16:22:27.752698

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e559bfae3a23'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table("posts",
        sa.Column("id", sa.Integer, primary_key=True, index=True, nullable=False),
        sa.Column("title", sa.String, index=True, nullable=False),
        sa.Column("content", sa.String, nullable=False),
        sa.Column("published", sa.Boolean, server_default="FALSE", nullable=False),
        sa.Column("created_at", sa.TIMESTAMP, server_default=sa.text('now()'), nullable=False)
    )
    pass


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("posts")
    pass
