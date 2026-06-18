from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import forecast, prices


@asynccontextmanager
async def lifespan(_: FastAPI):
    yield


app = FastAPI(
    title="CrudeTrack API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(prices.router)
app.include_router(forecast.router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
