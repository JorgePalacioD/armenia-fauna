"""add animal name

Revision ID: 0002
Revises: None
Create Date: 2026-12-17
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("animals", sa.Column("name", sa.String(length=120), nullable=True))
    op.alter_column("animals", "photo_url", existing_type=sa.String(length=500), type_=sa.Text(), existing_nullable=True)


def downgrade() -> None:
    op.alter_column("animals", "photo_url", existing_type=sa.Text(), type_=sa.String(length=500), existing_nullable=True)
    op.drop_column("animals", "name")
