"""scholarships

Revision ID: c68c7d00aee8
Revises: 0e0a86f269db
Create Date: 2026-12-09 18:34:45.724039

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'c68c7d00aee8'
down_revision: Union[str, Sequence[str], None] = '0e0a86f269db'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('scholarships',
    sa.Column('program_id', sa.UUID(), nullable=False),
    sa.Column('academic_year', sa.SmallInteger(), nullable=False),
    sa.Column('citizenship', sa.String(length=16), nullable=True),
    sa.Column('kind', sa.String(length=16), nullable=False),
    sa.Column('name_ru', sa.String(length=255), nullable=False),
    sa.Column('name_en', sa.String(length=255), nullable=False),
    sa.Column('coverage_percent', sa.SmallInteger(), nullable=False),
    sa.Column('places', sa.Integer(), nullable=True),
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['program_id'], ['programs.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_scholarships_program_id'), 'scholarships', ['program_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_scholarships_program_id'), table_name='scholarships')
    op.drop_table('scholarships')
