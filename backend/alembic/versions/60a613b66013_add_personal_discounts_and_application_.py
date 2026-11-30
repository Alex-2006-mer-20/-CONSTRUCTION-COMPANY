"""add personal discounts and application user relation

Revision ID: 60a613b66013
Revises: 0410fc1ac437
Create Date: 2026-11-29 22:23:09.054020

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '60a613b66013'
down_revision: Union[str, Sequence[str], None] = '0410fc1ac437'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('applications', sa.Column('user_id', sa.Integer(), nullable=True))
    op.create_index(op.f('ix_applications_user_id'),'applications',['user_id'], unique=False)
    op.create_foreign_key('fk_applications_user_id', 'applications','users',['user_id'],['id'])
    op.add_column('users',sa.Column('discount_percent',sa.Integer(),server_default='0',nullable=False))
    op.create_check_constraint('ck_users_discount_percent','users','discount_percent BETWEEN 0 AND 100')


def downgrade() -> None:
    op.drop_constraint('ck_users_discount_percent','users',type_='check')
    op.drop_column('users', 'discount_percent')
    op.drop_constraint('fk_applications_user_id','applications', type_='foreignkey')
    op.drop_index( op.f('ix_applications_user_id'),table_name='applications')
    op.drop_column('applications', 'user_id')