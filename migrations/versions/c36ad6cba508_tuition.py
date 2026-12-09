"""tuition

Revision ID: c36ad6cba508
Revises: 7d73b9b0c6c9
Create Date: 2026-12-09 02:14:44.961871

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'c36ad6cba508'
down_revision: Union[str, Sequence[str], None] = '7d73b9b0c6c9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('tuition',
    sa.Column('program_id', sa.UUID(), nullable=False),
    sa.Column('academic_year', sa.SmallInteger(), nullable=False),
    sa.Column('citizenship', sa.String(length=16), nullable=False),
    sa.Column('amount_per_year', sa.Numeric(precision=12, scale=2), nullable=False),
    sa.Column('currency', sa.String(length=3), nullable=False),
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['program_id'], ['programs.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('program_id', 'academic_year', 'citizenship')
    )


def downgrade() -> None:
    op.drop_table('tuition')
