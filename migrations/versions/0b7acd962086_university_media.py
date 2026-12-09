"""university media

Revision ID: 0b7acd962086
Revises: c68c7d00aee8
Create Date: 2026-12-09 19:13:13.288217

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '0b7acd962086'
down_revision: Union[str, Sequence[str], None] = 'c68c7d00aee8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('university_media',
    sa.Column('university_id', sa.UUID(), nullable=False),
    sa.Column('kind', sa.String(length=16), nullable=False),
    sa.Column('key', sa.String(length=255), nullable=False),
    sa.Column('position', sa.Integer(), nullable=False),
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['university_id'], ['universities.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_university_media_university_id'), 'university_media', ['university_id'], unique=False)
    op.create_index('uq_university_media_logo', 'university_media', ['university_id'], unique=True, postgresql_where=sa.text("kind = 'logo'"))


def downgrade() -> None:
    op.drop_index('uq_university_media_logo', table_name='university_media', postgresql_where=sa.text("kind = 'logo'"))
    op.drop_index(op.f('ix_university_media_university_id'), table_name='university_media')
    op.drop_table('university_media')
