"""Các bảng CSDL. Mỗi class = một bảng, mỗi thuộc tính = một cột."""

from datetime import UTC, datetime

from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def utcnow() -> datetime:
    """Giờ hiện tại theo UTC (lưu dạng không kèm múi giờ vì SQLite không hỗ trợ)."""
    return datetime.now(UTC).replace(tzinfo=None)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    display_name: Mapped[str] = mapped_column(String(50))

    # Lộ trình Pomodoro hiện tại (mặc định 25/5, nghỉ dài 15 sau 4 phiên)
    focus_level: Mapped[int | None] = mapped_column(
        default=None
    )  # 1–5, None = chưa đánh giá
    focus_minutes: Mapped[int] = mapped_column(default=25)
    short_break_minutes: Mapped[int] = mapped_column(default=5)
    long_break_minutes: Mapped[int] = mapped_column(default=15)
    sessions_before_long_break: Mapped[int] = mapped_column(default=4)
    daily_goal_minutes: Mapped[int] = mapped_column(default=100)

    email_reminders: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    assessments: Mapped[list["Assessment"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    focus_sessions: Mapped[list["FocusSession"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    exams: Mapped[list["Exam"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    badges: Mapped[list["UserBadge"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class Assessment(Base):
    """Một lần làm bài đánh giá mức tập trung."""

    __tablename__ = "assessments"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    answers: Mapped[str] = mapped_column(Text)  # danh sách điểm từng câu, lưu dạng JSON
    goal: Mapped[str | None] = mapped_column(
        String(30), default=None
    )  # câu 8: mục tiêu học
    score: Mapped[int]
    level: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    user: Mapped[User] = relationship(back_populates="assessments")


class FocusSession(Base):
    """Một phiên tập trung (chỉ lưu phiên tập trung, không lưu phiên nghỉ)."""

    __tablename__ = "focus_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    goal: Mapped[str | None] = mapped_column(
        String(200), default=None
    )  # "phiên này làm gì"
    planned_minutes: Mapped[int]
    actual_minutes: Mapped[int] = mapped_column(default=0)
    completed: Mapped[bool] = mapped_column(default=False)
    rating: Mapped[int | None] = mapped_column(default=None)  # tự đánh giá 1–5 sao
    distractions: Mapped[int] = mapped_column(default=0)  # số lần bấm "bị xao nhãng"
    started_at: Mapped[datetime] = mapped_column(default=utcnow)
    ended_at: Mapped[datetime | None] = mapped_column(default=None)

    user: Mapped[User] = relationship(back_populates="focus_sessions")


class Exam(Base):
    """Lịch thi để đếm ngược và gửi email nhắc."""

    __tablename__ = "exams"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    subject: Mapped[str] = mapped_column(String(100))
    exam_type: Mapped[str] = mapped_column(
        String(20), default="cuoi_ky"
    )  # giua_ky | cuoi_ky | khac
    exam_at: Mapped[datetime]  # giờ Việt Nam (UTC+7) do người dùng nhập
    location: Mapped[str | None] = mapped_column(String(100), default=None)
    reminded_3d: Mapped[bool] = mapped_column(default=False)
    reminded_1d: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    user: Mapped[User] = relationship(back_populates="exams")


class UserBadge(Base):
    """Huy hiệu người dùng đã đạt. Mỗi huy hiệu chỉ nhận một lần."""

    __tablename__ = "user_badges"
    __table_args__ = (UniqueConstraint("user_id", "badge_code"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    badge_code: Mapped[str] = mapped_column(String(30))
    earned_at: Mapped[datetime] = mapped_column(default=utcnow)

    user: Mapped[User] = relationship(back_populates="badges")
