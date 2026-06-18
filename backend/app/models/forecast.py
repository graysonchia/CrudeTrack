from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Forecast(Base):
    __tablename__ = "forecasts"
    __table_args__ = (
        UniqueConstraint("date", "model_name", name="uq_forecast_date_model"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    model_name: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    predicted_price: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    lower_bound: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    upper_bound: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
