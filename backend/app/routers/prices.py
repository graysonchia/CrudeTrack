from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.price import Price
from app.schemas.price import PriceResponse


router = APIRouter(prefix="/api/prices", tags=["prices"])


@router.get("", response_model=list[PriceResponse])
async def get_prices(
    days: int = Query(default=365, ge=1, le=3650),
    db: AsyncSession = Depends(get_db),
) -> list[Price]:
    statement = select(Price).order_by(Price.date.desc()).limit(days)
    prices = list((await db.scalars(statement)).all())
    prices.reverse()
    return prices
