from pathlib import Path
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    APP_NAME: str = "ERP 进销存系统"
    VERSION: str = "0.1.0"
    DEBUG: bool = True

    DATABASE_URL: str = f"sqlite+aiosqlite:///{BASE_DIR / 'data' / 'erp.db'}"

    SECRET_KEY: str = "change-this-to-a-random-secret-key-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480

    # WeChat Mini Program
    WX_APPID: str = ""
    WX_SECRET: str = ""

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"]

    class Config:
        env_file = ".env"


settings = Settings()
