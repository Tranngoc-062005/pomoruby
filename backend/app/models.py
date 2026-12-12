"""Các bảng dữ liệu (ORM). Xem thiết kế ở docs/DESIGN.md §4."""
from datetime import date, datetime

from sqlalchemy import JSON, Boolean, Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .config import now_vn
from .database import Base


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(200))
    role: Mapped[str] = mapped_column(String(10), default="user")  # admin | user
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    email_verified: Mapped[bool] = mapped_column(Boolean, default=True)  # tài khoản đăng ký mới = False cho tới khi nhập OTP
    # Kết quả trắc nghiệm + cài đặt
    focus_level: Mapped[int | None] = mapped_column(Integer, nullable=True)  # None = chưa làm trắc nghiệm
    focus_min: Mapped[int] = mapped_column(Integer, default=25)
    short_break_min: Mapped[int] = mapped_column(Integer, default=5)
    long_break_min: Mapped[int] = mapped_column(Integer, default=15)
    volume: Mapped[int] = mapped_column(Integer, default=70)
    background: Mapped[str] = mapped_column(String(50), default="mac-dinh")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now_vn)


class QuizResult(Base):
    __tablename__ = "quiz_results"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    answers: Mapped[list] = mapped_column(JSON)
    score: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now_vn)


class FocusSession(Base):
    __tablename__ = "focus_sessions"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    mode: Mapped[str] = mapped_column(String(10), default="focus")  # focus | short | long
    planned_min: Mapped[int] = mapped_column(Integer)
    actual_sec: Mapped[int] = mapped_column(Integer)  # tổng thời gian thực, đã gồm phần học thêm
    extra_sec: Mapped[int] = mapped_column(Integer, default=0)  # phần học thêm sau khi hết giờ
    started_at: Mapped[datetime] = mapped_column(DateTime)
    ended_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    source: Mapped[str] = mapped_column(String(10), default="web")  # web | extension


class TimetableEntry(Base):
    __tablename__ = "timetable_entries"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    weekday: Mapped[int] = mapped_column(Integer)  # 0 = Thứ 2 ... 6 = Chủ nhật
    period: Mapped[str] = mapped_column(String(10))  # sang | chieu | toi
    subject: Mapped[str] = mapped_column(String(120))
    code: Mapped[str] = mapped_column(String(30), default="")
    lesson_range: Mapped[str] = mapped_column(String(30), default="")
    time_range: Mapped[str] = mapped_column(String(30), default="")
    room: Mapped[str] = mapped_column(String(50), default="")
    teacher: Mapped[str] = mapped_column(String(80), default="")


class TimetableOverride(Base):
    """Thay đổi của một buổi học trong MỘT tuần (nghỉ / online / ghi chú). Tuần sau tự về bình thường."""
    __tablename__ = "timetable_overrides"
    __table_args__ = (UniqueConstraint("entry_id", "week_start"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    entry_id: Mapped[int] = mapped_column(ForeignKey("timetable_entries.id", ondelete="CASCADE"), index=True)
    week_start: Mapped[date] = mapped_column(Date)  # thứ Hai của tuần áp dụng
    status: Mapped[str] = mapped_column(String(10), default="normal")  # normal | nghi | online
    note: Mapped[str] = mapped_column(String(255), default="")


class WeekNote(Base):
    __tablename__ = "week_notes"
    __table_args__ = (UniqueConstraint("user_id", "week_start"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    week_start: Mapped[date] = mapped_column(Date)
    content: Mapped[str] = mapped_column(Text, default="")


class Exam(Base):
    __tablename__ = "exams"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    subject: Mapped[str] = mapped_column(String(120))
    exam_at: Mapped[datetime] = mapped_column(DateTime)
    room: Mapped[str] = mapped_column(String(50), default="")
    note: Mapped[str] = mapped_column(String(255), default="")


class Assignment(Base):
    __tablename__ = "assignments"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(150))
    content: Mapped[str] = mapped_column(Text, default="")
    due_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    done: Mapped[bool] = mapped_column(Boolean, default=False)
    reminded_3d: Mapped[bool] = mapped_column(Boolean, default=False)
    reminded_1d: Mapped[bool] = mapped_column(Boolean, default=False)
    reminded_due: Mapped[bool] = mapped_column(Boolean, default=False)  # đã gửi mail "đã đến hạn"
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now_vn)


class OtpCode(Base):
    """Mã OTP 6 số gửi qua email: xác nhận đăng ký, đổi mật khẩu, quên mật khẩu."""
    __tablename__ = "otp_codes"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(120), index=True)
    purpose: Mapped[str] = mapped_column(String(20))  # register | change_password | reset_password
    code_hash: Mapped[str] = mapped_column(String(64))
    expires_at: Mapped[datetime] = mapped_column(DateTime)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    used: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now_vn)


class MailLog(Base):
    """Nhật ký email đã gửi (cho trang quản trị)."""
    __tablename__ = "mail_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    to: Mapped[str] = mapped_column(String(120), index=True)
    subject: Mapped[str] = mapped_column(String(255))
    ok: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now_vn, index=True)
