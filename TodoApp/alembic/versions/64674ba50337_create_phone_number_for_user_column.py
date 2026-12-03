"""Create phone number for user column

Revision ID: 64674ba50337 #main id  for running the migration
Revises: 46ee8bd9c719
Create Date: 2026-11-19 19:20:05.620105

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '64674ba50337'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("users",sa.Column("phone_number",sa.String(),nullable=True))#upgrade function to add the phone_number column to the users table
    


def downgrade() -> None:
    op.drop_column("users","phone_number")#downgrade function to drop the phone_number column from the users table
