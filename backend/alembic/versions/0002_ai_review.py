"""add DeepSeek AI review fields

Revision ID: 0002
Revises: 0001
Create Date: 2026-08-17 00:00:00
"""
from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("problem_templates") as batch_op:
        batch_op.add_column(sa.Column("reference_solution", sa.Text(), nullable=False, server_default=""))
        batch_op.add_column(sa.Column("optimal_time_complexity", sa.String(64), nullable=False, server_default=""))
        batch_op.add_column(sa.Column("optimal_space_complexity", sa.String(64), nullable=False, server_default=""))
        batch_op.add_column(sa.Column("evaluation_criteria", sa.Text(), nullable=False, server_default=""))

    with op.batch_alter_table("submissions") as batch_op:
        batch_op.add_column(sa.Column("review_score", sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column("review_json", sa.Text(), nullable=False, server_default=""))
        batch_op.add_column(sa.Column("ai_model", sa.String(64), nullable=False, server_default=""))
        batch_op.add_column(sa.Column("ai_error", sa.Text(), nullable=False, server_default=""))


def downgrade() -> None:
    with op.batch_alter_table("submissions") as batch_op:
        batch_op.drop_column("ai_error")
        batch_op.drop_column("ai_model")
        batch_op.drop_column("review_json")
        batch_op.drop_column("review_score")

    with op.batch_alter_table("problem_templates") as batch_op:
        batch_op.drop_column("evaluation_criteria")
        batch_op.drop_column("optimal_space_complexity")
        batch_op.drop_column("optimal_time_complexity")
        batch_op.drop_column("reference_solution")
