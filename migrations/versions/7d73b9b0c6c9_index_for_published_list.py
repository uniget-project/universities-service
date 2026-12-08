"""index for published list

Revision ID: 7d73b9b0c6c9
Revises: 8b4c08dad72d
Create Date: 2026-12-08 13:00:51.812433

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '7d73b9b0c6c9'
down_revision: Union[str, Sequence[str], None] = '8b4c08dad72d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index('ix_universities_status_created', 'universities', ['status', 'created_at', 'id'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_universities_status_created', table_name='universities')
