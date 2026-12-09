"""admission stats and other requirements

Revision ID: dd9aafcd431e
Revises: 0b7acd962086
Create Date: 2026-12-10 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'dd9aafcd431e'
down_revision: Union[str, Sequence[str], None] = '0b7acd962086'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('admission_stats',
    sa.Column('program_id', sa.UUID(), nullable=False),
    sa.Column('academic_year', sa.SmallInteger(), nullable=False),
    sa.Column('citizenship', sa.String(length=16), nullable=True),
    sa.Column('exam', sa.String(length=16), nullable=False),
    sa.Column('max_score', sa.Numeric(precision=6, scale=2), nullable=False),
    sa.Column('passing_score', sa.Numeric(precision=6, scale=2), nullable=True),
    sa.Column('avg_score', sa.Numeric(precision=6, scale=2), nullable=True),
    sa.Column('places', sa.Integer(), nullable=True),
    sa.Column('applicants', sa.Integer(), nullable=True),
    sa.Column('admitted', sa.Integer(), nullable=True),
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['program_id'], ['programs.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('program_id', 'academic_year', 'citizenship', 'exam', postgresql_nulls_not_distinct=True)
    )
    op.create_table('other_requirements',
    sa.Column('program_id', sa.UUID(), nullable=False),
    sa.Column('academic_year', sa.SmallInteger(), nullable=False),
    sa.Column('citizenship', sa.String(length=16), nullable=True),
    sa.Column('kind', sa.String(length=32), nullable=False),
    sa.Column('note_ru', sa.Text(), nullable=True),
    sa.Column('note_en', sa.Text(), nullable=True),
    sa.Column('amount', sa.Numeric(precision=12, scale=2), nullable=True),
    sa.Column('currency', sa.String(length=3), nullable=True),
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint('(amount IS NULL) = (currency IS NULL)', name='ck_other_requirements_amount_currency'),
    sa.ForeignKeyConstraint(['program_id'], ['programs.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('program_id', 'academic_year', 'citizenship', 'kind', postgresql_nulls_not_distinct=True)
    )


def downgrade() -> None:
    op.drop_table('other_requirements')
    op.drop_table('admission_stats')
