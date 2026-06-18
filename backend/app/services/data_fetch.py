import asyncio
from datetime import date
from decimal import Decimal

import pandas as pd
import yfinance as yf
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.price import Price


def _download_prices(period: str) -> pd.DataFrame:
    data = yf.download("BZ=F", period=period, auto_adjust=False, progress=False)
    if data.empty:
        raise RuntimeError("yfinance returned no Brent crude oil data")
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)
    return data.dropna(subset=["Open", "High", "Low", "Close"])


async def fetch_and_store_prices(
    db: AsyncSession,
    period: str = "5y",
) -> int:
    data = await asyncio.to_thread(_download_prices, period)
    rows = []
    for index, row in data.iterrows():
        volume = row.get("Volume", 0)
        rows.append({
            "date": index.date() if hasattr(index, "date") else date.fromisoformat(str(index)),
            "open": Decimal(str(round(float(row["Open"]), 4))),
            "high": Decimal(str(round(float(row["High"]), 4))),
            "low": Decimal(str(round(float(row["Low"]), 4))),
            "close": Decimal(str(round(float(row["Close"]), 4))),
            "volume": 0 if pd.isna(volume) else int(volume),
        })
    statement = insert(Price).values(rows)
    statement = statement.on_conflict_do_update(
        index_elements=[Price.date],
        set_={
            "open": statement.excluded.open,
            "high": statement.excluded.high,
            "low": statement.excluded.low,
            "close": statement.excluded.close,
            "volume": statement.excluded.volume,
        },
    )
    await db.execute(statement)
    await db.commit()
    return len(rows)
