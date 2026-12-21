"""Start order IDs at 101

Revision ID: d8f4a2c61e90
Revises: c8d4e6f102ab
Create Date: 2026-12-22

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "d8f4a2c61e90"
down_revision: Union[str, Sequence[str], None] = "c8d4e6f102ab"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        sa.text(
            """
            SELECT setval(
                pg_get_serial_sequence('orders', 'id'),
                GREATEST(
                    COALESCE((SELECT MAX(id) FROM orders), 0),
                    100
                ),
                true
            )
            """
        )
    )


def downgrade() -> None:
    op.execute(
        sa.text(
            """
            SELECT setval(
                pg_get_serial_sequence('orders', 'id'),
                GREATEST(COALESCE((SELECT MAX(id) FROM orders), 1), 1),
                true
            )
            """
        )
    )
