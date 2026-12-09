"""exchange rates

Revision ID: bf80d713c3ad
Revises: 2a7f2902aa87
Create Date: 2026-12-10 12:04:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'bf80d713c3ad'
down_revision: Union[str, Sequence[str], None] = '2a7f2902aa87'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    rates = op.create_table('exchange_rates',
    sa.Column('currency', sa.String(length=3), nullable=False),
    sa.Column('rate_to_usd', sa.Numeric(precision=18, scale=10), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.PrimaryKeyConstraint('currency')
    )
    op.bulk_insert(rates, [{'currency': 'USD', 'rate_to_usd': 1}])


def downgrade() -> None:
    op.drop_table('exchange_rates')
