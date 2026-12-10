"""favorites

Revision ID: 31483a382d3d
Revises: 4c1e8a2f9d37
Create Date: 2026-12-10 18:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '31483a382d3d'
down_revision: Union[str, Sequence[str], None] = '4c1e8a2f9d37'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('favorites',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('user_id', sa.UUID(), nullable=False),
    sa.Column('program_id', sa.UUID(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['program_id'], ['programs.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('user_id', 'program_id')
    )
    op.create_index(op.f('ix_favorites_program_id'), 'favorites', ['program_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_favorites_program_id'), table_name='favorites')
    op.drop_table('favorites')
