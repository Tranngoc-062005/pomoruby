"""Đọc cấu hình từ file .env (không đưa file .env lên Git)."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # Khóa bí mật dùng để ký token đăng nhập (JWT). Bắt buộc đổi trong .env.
    secret_key: str = "chua-dat-secret-key-trong-env"
    # SQLite: một file CSDL nằm trong thư mục backend.
    database_url: str = "sqlite:///./focus.db"
    # Token đăng nhập hết hạn sau 7 ngày.
    access_token_expire_minutes: int = 60 * 24 * 7


settings = Settings()
