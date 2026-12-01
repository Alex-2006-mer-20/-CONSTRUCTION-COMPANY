"""support flexible service units and decimal pricing

Revision ID: e84aac45ee3d
Revises: 60a613b66013
Create Date: 2026-11-30 11:23:17.967895

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e84aac45ee3d'
down_revision: Union[str, Sequence[str], None] = '60a613b66013'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("services", "price_per_sqm",new_column_name="price_per_unit",existing_type=sa.Float(),existing_nullable=False)
    op.alter_column("services","price_per_unit",existing_type=sa.Float(),type_=sa.Numeric(12, 2),
        existing_nullable=False,
        postgresql_using="price_per_unit::numeric(12,2)")
    op.add_column("services",sa.Column("unit", sa.String(20), nullable=False, server_default="м²"))
    op.create_check_constraint("ck_services_positive_price","services","price_per_unit > 0")
    op.create_check_constraint("ck_services_valid_unit","services","unit IN ('м²', 'м³', 'пог. м', 'шт.')")

def downgrade() -> None:
    """Downgrade schema."""

    op.drop_constraint("ck_services_valid_unit","services",type_="check")
    op.drop_constraint("ck_services_positive_price","services",type_="check")
    op.drop_column("services", "unit")
    op.alter_column("services","price_per_unit",existing_type=sa.Numeric(12, 2),type_=sa.Float(),
        existing_nullable=False,
        postgresql_using="price_per_unit::double precision")
    op.alter_column("services", "price_per_unit", new_column_name="price_per_unit",existing_type=sa.Float(), existing_nullable=False)