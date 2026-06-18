import asyncio

from app.database import AsyncSessionLocal
from app.services.data_fetch import fetch_and_store_prices


async def main() -> None:
    async with AsyncSessionLocal() as session:
        count = await fetch_and_store_prices(session)
        print(f"Stored {count} Brent crude oil price rows.")


if __name__ == "__main__":
    asyncio.run(main())
