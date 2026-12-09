"""university email domains

Revision ID: 50ffca22df67
Revises: dd9aafcd431e
Create Date: 2026-12-10 12:01:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = '50ffca22df67'
down_revision: Union[str, Sequence[str], None] = 'dd9aafcd431e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('universities', sa.Column('email_domains', postgresql.ARRAY(sa.String(length=253)), server_default='{}', nullable=False))
    op.create_index('ix_universities_email_domains', 'universities', ['email_domains'], unique=False, postgresql_using='gin')


def downgrade() -> None:
    op.drop_index('ix_universities_email_domains', table_name='universities', postgresql_using='gin')
    op.drop_column('universities', 'email_domains')
