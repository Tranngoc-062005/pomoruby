"""Khuôn dữ liệu vào/ra của API (Pydantic tự kiểm tra và báo lỗi 422 nếu sai)."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=72)
    display_name: str = Field(min_length=1, max_length=50)

    @field_validator("password")
    @classmethod
    def mat_khau_toi_da_72_byte(cls, value: str) -> str:
        # bcrypt chỉ xử lý tối đa 72 byte; chữ có dấu chiếm nhiều byte hơn 1 ký tự.
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Mật khẩu quá dài (tối đa 72 byte)")
        return value

    @field_validator("display_name")
    @classmethod
    def bo_khoang_trang(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Tên hiển thị không được để trống")
        return value


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    display_name: str
    focus_level: int | None
    focus_minutes: int
    short_break_minutes: int
    long_break_minutes: int
    sessions_before_long_break: int
    daily_goal_minutes: int
    email_reminders: bool
    created_at: datetime
