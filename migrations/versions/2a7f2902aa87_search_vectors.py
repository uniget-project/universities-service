"""search vectors

Revision ID: 2a7f2902aa87
Revises: a179993995a3
Create Date: 2026-12-10 12:03:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = '2a7f2902aa87'
down_revision: Union[str, Sequence[str], None] = 'a179993995a3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('universities', sa.Column('search_vector', postgresql.TSVECTOR(), sa.Computed("setweight(to_tsvector('simple', name_ru || ' ' || name_en), 'A') || setweight(to_tsvector('russian', coalesce(description_ru, '')), 'B') || setweight(to_tsvector('english', coalesce(description_en, '')), 'B')", persisted=True), nullable=True))
    op.create_index('ix_universities_search_vector', 'universities', ['search_vector'], unique=False, postgresql_using='gin')
    op.add_column('programs', sa.Column('search_vector', postgresql.TSVECTOR(), sa.Computed("setweight(to_tsvector('russian', name_ru), 'B') || setweight(to_tsvector('english', name_en), 'B')", persisted=True), nullable=True))
    op.create_index('ix_programs_search_vector', 'programs', ['search_vector'], unique=False, postgresql_using='gin')


def downgrade() -> None:
    op.drop_index('ix_programs_search_vector', table_name='programs', postgresql_using='gin')
    op.drop_column('programs', 'search_vector')
    op.drop_index('ix_universities_search_vector', table_name='universities', postgresql_using='gin')
    op.drop_column('universities', 'search_vector')
