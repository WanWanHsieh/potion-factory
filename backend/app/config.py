"""設定值。先讀環境變數，再讀 backend/.env，都沒有才用預設值。"""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", env_file_encoding="utf-8")

    # 對應環境變數 DATABASE_URL（不分大小寫）
    database_url: str = "postgresql://potion:potion@127.0.0.1:5433/potion"


settings = Settings()
