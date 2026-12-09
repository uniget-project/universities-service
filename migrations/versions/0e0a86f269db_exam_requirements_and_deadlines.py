"""exam requirements and deadlines

Revision ID: 0e0a86f269db
Revises: c36ad6cba508
Create Date: 2026-12-09 15:20:54.180205

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '0e0a86f269db'
down_revision: Union[str, Sequence[str], None] = 'c36ad6cba508'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('deadlines',
    sa.Column('program_id', sa.UUID(), nullable=False),
    sa.Column('academic_year', sa.SmallInteger(), nullable=False),
    sa.Column('kind', sa.String(length=32), nullable=False),
    sa.Column('citizenship', sa.String(length=16), nullable=True),
    sa.Column('due_on', sa.Date(), nullable=False),
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['program_id'], ['programs.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('program_id', 'academic_year', 'kind', 'citizenship', postgresql_nulls_not_distinct=True)
    )
    op.create_table('exam_requirements',
    sa.Column('program_id', sa.UUID(), nullable=False),
    sa.Column('academic_year', sa.SmallInteger(), nullable=False),
    sa.Column('citizenship', sa.String(length=16), nullable=True),
    sa.Column('exam', sa.String(length=16), nullable=False),
    sa.Column('subject', sa.String(length=64), nullable=True),
    sa.Column('min_score', sa.Numeric(precision=6, scale=2), nullable=False),
    sa.Column('max_score', sa.Numeric(precision=6, scale=2), nullable=False),
    sa.Column('alt_group', sa.SmallInteger(), nullable=False),
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['program_id'], ['programs.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('program_id', 'academic_year', 'citizenship', 'exam', 'subject', postgresql_nulls_not_distinct=True)
    )


def downgrade() -> None:
    op.drop_table('exam_requirements')
    op.drop_table('deadlines')
