import json

import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.forecast import Forecast
from app.models.price import Price
from app.schemas.forecast import ForecastResponse
from app.services.model_loader import ModelLoader
from app.settings import settings


router = APIRouter(prefix="/api/forecast", tags=["forecast"])
model_loader = ModelLoader(settings.models_dir)


@router.get("/metrics")
async def get_model_metrics() -> dict[str, dict[str, float]]:
    metrics_path = settings.models_dir / "metrics.json"
    if not metrics_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Model metrics are unavailable; run the training notebook first",
        )
    with metrics_path.open(encoding="utf-8") as metrics_file:
        return json.load(metrics_file)


@router.get("", response_model=list[ForecastResponse])
async def get_forecast(
    model: str = Query(default="xgboost", pattern="^(arima|xgboost|lstm)$"),
    db: AsyncSession = Depends(get_db),
) -> list[Forecast]:
    latest_price_date = await db.scalar(select(Price.date).order_by(Price.date.desc()).limit(1))
    if latest_price_date is None:
        raise HTTPException(status_code=404, detail="No historical prices are stored")

    cached_statement = (
        select(Forecast)
        .where(Forecast.model_name == model, Forecast.date > latest_price_date)
        .order_by(Forecast.date)
        .limit(30)
    )
    cached = list((await db.scalars(cached_statement)).all())
    if len(cached) == 30:
        return cached

    price_rows = list(
        (
            await db.scalars(
                select(Price).order_by(Price.date.desc()).limit(500)
            )
        ).all()
    )
    price_rows.reverse()
    if len(price_rows) < 60:
        raise HTTPException(status_code=422, detail="At least 60 price records are required")

    frame = pd.DataFrame(
        [{"date": row.date, "close": float(row.close)} for row in price_rows]
    )
    try:
        results = model_loader.forecast(model, frame)
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    await db.execute(
        delete(Forecast).where(
            Forecast.model_name == model,
            Forecast.date > latest_price_date,
        )
    )
    statement = insert(Forecast).values(results)
    statement = statement.on_conflict_do_update(
        constraint="uq_forecast_date_model",
        set_={
            "predicted_price": statement.excluded.predicted_price,
            "lower_bound": statement.excluded.lower_bound,
            "upper_bound": statement.excluded.upper_bound,
        },
    )
    await db.execute(statement)
    await db.commit()
    return list(
        (
            await db.scalars(
                select(Forecast)
                .where(
                    Forecast.model_name == model,
                    Forecast.date > latest_price_date,
                )
                .order_by(Forecast.date)
                .limit(30)
            )
        ).all()
    )
