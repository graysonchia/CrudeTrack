"""create price and forecast tables

Revision ID: 20260618_0001
Revises:
Create Date: 2026-06-18
"""
from alembic import op
import sqlalchemy as sa


revision = "20260618_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "prices",
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("open", sa.Numeric(12, 4), nullable=False),
        sa.Column("high", sa.Numeric(12, 4), nullable=False),
        sa.Column("low", sa.Numeric(12, 4), nullable=False),
        sa.Column("close", sa.Numeric(12, 4), nullable=False),
        sa.Column("volume", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("date"),
    )
    op.create_table(
        "forecasts",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("model_name", sa.String(length=32), nullable=False),
        sa.Column("predicted_price", sa.Numeric(12, 4), nullable=False),
        sa.Column("lower_bound", sa.Numeric(12, 4), nullable=False),
        sa.Column("upper_bound", sa.Numeric(12, 4), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("date", "model_name", name="uq_forecast_date_model"),
    )
    op.create_index("ix_forecasts_date", "forecasts", ["date"])
    op.create_index("ix_forecasts_model_name", "forecasts", ["model_name"])


def downgrade() -> None:
    op.drop_index("ix_forecasts_model_name", table_name="forecasts")
    op.drop_index("ix_forecasts_date", table_name="forecasts")
    op.drop_table("forecasts")
    op.drop_table("prices")
