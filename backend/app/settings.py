from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel


BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent
load_dotenv(BACKEND_DIR / ".env")


class Settings(BaseModel):
    database_url: str
    secret_key: str
    models_dir: Path


@lru_cache
def get_settings() -> Settings:
    import os

    return Settings(
        database_url=os.getenv(
            "DATABASE_URL",
            "postgresql+asyncpg://postgres:postgres@localhost:5432/crudetrack",
        ),
        secret_key=os.getenv("SECRET_KEY", "development-only-secret"),
        models_dir=PROJECT_ROOT / "ml" / "models",
    )


settings = get_settings()
