"""Kiểu dữ liệu vào/ra của API (Pydantic) – FastAPI dùng để kiểm tra dữ liệu tự động."""
import re
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ---------- Tài khoản ----------
class RegisterIn(BaseModel):
    full_name: str = Field(min_length=1, max_length=100)
    email: str = Field(max_length=120)
    password: str = Field(min_length=6, max_length=72)

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str) -> str:
        v = v.strip().lower()
        if "@" not in v or "." not in v.split("@")[-1]:
            raise ValueError("Email không hợp lệ")
        return v


class LoginIn(BaseModel):
    email: str
    password: str


class EmailIn(BaseModel):
    email: str


class VerifyIn(BaseModel):
    email: str
    code: str = Field(min_length=6, max_length=6)


class ResetIn(BaseModel):
    email: str
    code: str = Field(min_length=6, max_length=6)
    new_password: str = Field(min_length=6, max_length=72)


class UserOut(ORM):
    id: int
    full_name: str
    email: str
    role: str
    is_active: bool
    focus_level: int | None
    focus_min: int
    short_break_min: int
    long_break_min: int
    volume: int
    background: str


class TokenOut(BaseModel):
    token: str
    user: UserOut


# ---------- Trắc nghiệm ----------
class QuizIn(BaseModel):
    answers: list[int]


class ApplyIn(BaseModel):
    focus_min: int = Field(ge=1, le=120)
    short_break_min: int = Field(ge=1, le=60)
    long_break_min: int = Field(ge=1, le=60)


# ---------- Phiên tập trung ----------
class SessionIn(BaseModel):
    mode: Literal["focus", "short", "long"] = "focus"
    planned_min: int = Field(ge=1, le=120)
    actual_sec: int = Field(ge=1, le=6 * 3600)
    extra_sec: int = Field(default=0, ge=0, le=6 * 3600)
    source: Literal["web", "extension"] = "web"


class BeaconIn(SessionIn):
    token: str


class SessionOut(ORM):
    id: int
    mode: str
    planned_min: int
    actual_sec: int
    extra_sec: int
    started_at: datetime
    ended_at: datetime
    source: str


# ---------- Thời gian biểu ----------
class TimetableBase(BaseModel):
    weekday: int = Field(ge=0, le=6)
    period: Literal["sang", "chieu", "toi"]
    subject: str = Field(max_length=120)
    code: str = Field(default="", max_length=30)
    lesson_range: str  # dạng "Tiết 1-3"
    time_range: str  # dạng "07:00–09:30"
    room: str = Field(max_length=50)
    teacher: str = Field(default="", max_length=80)


class TimetableIn(TimetableBase):
    """Buổi học cố định hằng tuần. Bắt buộc: tên môn, thứ, ca, tiết, giờ, phòng. Không bắt buộc: mã HP, giảng viên."""

    @field_validator("subject", "room")
    @classmethod
    def not_blank(cls, v: str, info) -> str:
        if not v.strip():
            raise ValueError("Vui lòng nhập " + ("tên môn" if info.field_name == "subject" else "phòng học"))
        return v.strip()

    @field_validator("lesson_range")
    @classmethod
    def check_lessons(cls, v: str) -> str:
        m = re.fullmatch(r"Tiết (\d{1,2})-(\d{1,2})", v.strip())
        if not m or not (1 <= int(m[1]) <= int(m[2]) <= 15):
            raise ValueError("Tiết học không hợp lệ (tiết bắt đầu ≤ tiết kết thúc, trong khoảng 1–15)")
        return f"Tiết {int(m[1])}-{int(m[2])}"

    @field_validator("time_range")
    @classmethod
    def check_time(cls, v: str) -> str:
        m = re.fullmatch(r"([01]\d|2[0-3]):([0-5]\d)[–-]([01]\d|2[0-3]):([0-5]\d)", v.strip())
        if not m:
            raise ValueError("Giờ học phải có dạng HH:MM–HH:MM")
        start, end = int(m[1]) * 60 + int(m[2]), int(m[3]) * 60 + int(m[4])
        if end <= start:
            raise ValueError("Giờ kết thúc phải sau giờ bắt đầu")
        return f"{m[1]}:{m[2]}–{m[3]}:{m[4]}"


class TimetableOut(TimetableBase, ORM):
    """Dữ liệu trả về (không kiểm tra định dạng lại để dữ liệu cũ vẫn hiển thị được)."""
    id: int
    week_status: str = "normal"  # trạng thái của tuần đang xem: normal | nghi | online
    week_note: str = ""


class WeekOverrideIn(BaseModel):
    status: Literal["normal", "nghi", "online"] = "normal"
    note: str = Field(default="", max_length=255)


class NoteIn(BaseModel):
    content: str = Field(default="", max_length=5000)


class NoteOut(ORM):
    week_start: date
    content: str


class ExamIn(BaseModel):
    subject: str = Field(min_length=1, max_length=120)
    exam_at: datetime
    room: str = ""
    note: str = ""


class ExamOut(ExamIn, ORM):
    id: int


class AssignmentIn(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    content: str = ""
    due_at: datetime


class AssignmentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=150)
    content: str | None = None
    due_at: datetime | None = None
    done: bool | None = None


class AssignmentOut(ORM):
    id: int
    created_at: datetime
    title: str
    content: str
    due_at: datetime
    done: bool
    reminded_3d: bool
    reminded_1d: bool
    reminded_due: bool


# ---------- Cài đặt ----------
class SettingsIn(BaseModel):
    focus_min: int | None = Field(default=None, ge=1, le=120)
    short_break_min: int | None = Field(default=None, ge=1, le=60)
    long_break_min: int | None = Field(default=None, ge=1, le=60)
    volume: int | None = Field(default=None, ge=0, le=100)
    background: str | None = Field(default=None, max_length=50)


class PasswordIn(BaseModel):
    old_password: str
    new_password: str = Field(min_length=6, max_length=72)
    code: str = Field(min_length=6, max_length=6)  # mã OTP gửi về email


class RoleIn(BaseModel):
    role: Literal["admin", "user"]


class BroadcastIn(BaseModel):
    subject: str = Field(min_length=1, max_length=150)
    message: str = Field(min_length=1, max_length=5000)
