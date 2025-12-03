import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DB_PATH: str = os.getenv("DB_PATH", "./amazon_crawler.db")
    APP_ENV: str = os.getenv("APP_ENV", "dev")

    @property
    def DATABASE_URL_ASYNC(self) -> str:
        return f"sqlite+aiosqlite:///{self.DB_PATH}"

settings = Settings()
