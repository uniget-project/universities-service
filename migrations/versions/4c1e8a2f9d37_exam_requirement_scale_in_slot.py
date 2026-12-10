"""exam requirement scale in slot

Revision ID: 4c1e8a2f9d37
Revises: bf80d713c3ad
Create Date: 2026-12-10 18:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '4c1e8a2f9d37'
down_revision: Union[str, Sequence[str], None] = 'bf80d713c3ad'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint('exam_requirements_program_id_academic_year_citizenship_exam_key', 'exam_requirements', type_='unique')
    op.create_index('uq_exam_requirements_exam', 'exam_requirements', ['program_id', 'academic_year', 'citizenship', 'exam', 'subject'], unique=True, postgresql_where=sa.text("exam <> 'gpa'"), postgresql_nulls_not_distinct=True)
    op.create_index('uq_exam_requirements_gpa', 'exam_requirements', ['program_id', 'academic_year', 'citizenship', 'exam', 'max_score'], unique=True, postgresql_where=sa.text("exam = 'gpa'"), postgresql_nulls_not_distinct=True)


def downgrade() -> None:
    op.drop_index('uq_exam_requirements_gpa', table_name='exam_requirements')
    op.drop_index('uq_exam_requirements_exam', table_name='exam_requirements')
    op.create_unique_constraint('exam_requirements_program_id_academic_year_citizenship_exam_key', 'exam_requirements', ['program_id', 'academic_year', 'citizenship', 'exam', 'subject'], postgresql_nulls_not_distinct=True)
