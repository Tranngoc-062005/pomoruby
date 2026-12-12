"""Chức năng quản trị (chỉ role admin): tổng quan, quản lý người dùng, email."""
import secrets
from collections import defaultdict
from datetime import date, datetime, timedelta

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import delete, func, or_, select
from sqlalchemy.orm import Session

from .. import mailer
from ..config import now_vn
from ..database import get_db
from ..models import (
    Assignment, Exam, FocusSession, MailLog, OtpCode, QuizResult, TimetableEntry, TimetableOverride, User, WeekNote,
)
from ..scheduler import check_reminders
from ..schemas import BroadcastIn, RoleIn
from ..security import hash_password, require_admin
from ..services.streak import compute_streak

router = APIRouter(prefix="/api/admin", tags=["Quản trị"])
FOCUS = FocusSession.mode == "focus"


def _get_user(db: Session, user_id: int) -> User:
    u = db.get(User, user_id)
    if not u:
        raise HTTPException(404, "Không tìm thấy người dùng")
    return u


def _not_self(u: User, admin: User, action: str):
    if u.id == admin.id:
        raise HTTPException(400, f"Không thể {action} tài khoản của chính mình")


# ---------------- Tổng quan ----------------
@router.get("/overview")
def overview(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    now = now_vn()
    today = datetime.combine(now.date(), datetime.min.time())
    return {
        "users": db.scalar(select(func.count(User.id)).where(User.role == "user")),
        "active_users": db.scalar(select(func.count(User.id)).where(User.role == "user", User.is_active)),
        "new_users_7d": db.scalar(select(func.count(User.id)).where(User.role == "user", User.created_at >= now - timedelta(days=7))),
        "sessions": db.scalar(select(func.count(FocusSession.id)).where(FOCUS)),
        "sessions_today": db.scalar(select(func.count(FocusSession.id)).where(FOCUS, FocusSession.ended_at >= today)),
        "total_hours": round((db.scalar(select(func.sum(FocusSession.actual_sec)).where(FOCUS)) or 0) / 3600, 1),
        "assignments": db.scalar(select(func.count(Assignment.id)).where(Assignment.done.is_(False))),
        "mails_today": db.scalar(select(func.count(MailLog.id)).where(MailLog.created_at >= today)),
        "mails_failed_today": db.scalar(select(func.count(MailLog.id)).where(MailLog.created_at >= today, MailLog.ok.is_(False))),
    }


@router.get("/activity")
def activity(days: int = 14, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    """Số giờ học và số người dùng mới theo từng ngày (toàn hệ thống)."""
    days = max(7, min(days, 60))
    start_day = now_vn().date() - timedelta(days=days - 1)
    start = datetime.combine(start_day, datetime.min.time())
    minutes, newcomers = defaultdict(float), defaultdict(int)
    for ended, sec in db.execute(select(FocusSession.ended_at, FocusSession.actual_sec).where(FOCUS, FocusSession.ended_at >= start)):
        minutes[ended.date()] += sec / 60
    for (created,) in db.execute(select(User.created_at).where(User.role == "user", User.created_at >= start)):
        newcomers[created.date()] += 1
    labels = [start_day + timedelta(days=i) for i in range(days)]
    return {
        "labels": [d.strftime("%d/%m") for d in labels],
        "hours": [round(minutes[d] / 60, 1) for d in labels],
        "new_users": [newcomers[d] for d in labels],
    }


@router.get("/top")
def top(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    """Top 5 người học nhiều nhất 7 ngày qua."""
    since = now_vn() - timedelta(days=7)
    rows = db.execute(
        select(User.full_name, User.email, func.sum(FocusSession.actual_sec).label("sec"))
        .join(FocusSession, FocusSession.user_id == User.id)
        .where(FOCUS, FocusSession.ended_at >= since, User.role == "user")
        .group_by(User.id).order_by(func.sum(FocusSession.actual_sec).desc()).limit(5)
    ).all()
    return [{"full_name": n, "email": e, "hours": round(sec / 3600, 1)} for n, e, sec in rows]


# ---------------- Người dùng ----------------
@router.get("/users")
def users(q: str = "", admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    stats = {
        uid: (sec, cnt, last)
        for uid, sec, cnt, last in db.execute(
            select(FocusSession.user_id, func.sum(FocusSession.actual_sec), func.count(FocusSession.id), func.max(FocusSession.ended_at))
            .where(FOCUS).group_by(FocusSession.user_id)
        )
    }
    query = select(User).order_by(User.id)
    if q.strip():
        like = f"%{q.strip().lower()}%"
        query = query.where(or_(func.lower(User.full_name).like(like), func.lower(User.email).like(like)))
    result = []
    for u in db.scalars(query).all():
        sec, cnt, last = stats.get(u.id, (0, 0, None))
        result.append({
            "id": u.id, "full_name": u.full_name, "email": u.email, "role": u.role,
            "is_active": u.is_active, "email_verified": u.email_verified, "focus_level": u.focus_level,
            "total_hours": round((sec or 0) / 3600, 1), "sessions": cnt, "last_active": last, "created_at": u.created_at,
        })
    return result


@router.get("/users/{user_id}")
def user_detail(user_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    u = _get_user(db, user_id)
    daily: dict[date, float] = defaultdict(float)
    rows = db.execute(select(FocusSession.ended_at, FocusSession.actual_sec).where(FOCUS, FocusSession.user_id == u.id)).all()
    for ended, sec in rows:
        daily[ended.date()] += sec / 60
    last = max((e for e, _ in rows), default=None)
    streak = compute_streak(daily, last, now_vn())
    return {
        "id": u.id, "full_name": u.full_name, "email": u.email, "role": u.role, "is_active": u.is_active,
        "email_verified": u.email_verified, "focus_level": u.focus_level, "created_at": u.created_at,
        "settings": {"focus_min": u.focus_min, "short_break_min": u.short_break_min, "long_break_min": u.long_break_min},
        "total_hours": round(sum(daily.values()) / 60, 1), "sessions": len(rows), "last_active": last,
        "streak": streak["streak"], "rank": streak["rank"],
        "assignments_open": db.scalar(select(func.count(Assignment.id)).where(Assignment.user_id == u.id, Assignment.done.is_(False))),
        "quiz_count": db.scalar(select(func.count(QuizResult.id)).where(QuizResult.user_id == u.id)),
    }


@router.put("/users/{user_id}/toggle")
def toggle(user_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    u = _get_user(db, user_id)
    _not_self(u, admin, "khóa")
    u.is_active = not u.is_active
    db.commit()
    return {"id": u.id, "is_active": u.is_active}


@router.put("/users/{user_id}/role")
def set_role(user_id: int, data: RoleIn, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    u = _get_user(db, user_id)
    _not_self(u, admin, "đổi vai trò")
    u.role = data.role
    if data.role == "admin" and not u.focus_level:
        u.focus_level = 3  # admin không cần làm trắc nghiệm
    db.commit()
    return {"id": u.id, "role": u.role}


@router.post("/users/{user_id}/reset-password")
def reset_password(user_id: int, bg: BackgroundTasks, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    """Đặt mật khẩu tạm ngẫu nhiên và gửi qua email của người dùng (admin không nhìn thấy mật khẩu)."""
    u = _get_user(db, user_id)
    _not_self(u, admin, "đặt lại mật khẩu")
    temp = secrets.token_urlsafe(6)
    u.password_hash = hash_password(temp)
    db.commit()
    bg.add_task(mailer.mail_temp_password, u.email, u.full_name, temp)
    return {"message": f"Đã gửi mật khẩu tạm tới {u.email}"}


@router.delete("/users/{user_id}")
def delete_user(user_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    u = _get_user(db, user_id)
    _not_self(u, admin, "xóa")
    for model in (TimetableOverride, TimetableEntry, WeekNote, Exam, Assignment, FocusSession, QuizResult):
        db.execute(delete(model).where(model.user_id == u.id))
    db.execute(delete(OtpCode).where(OtpCode.email == u.email))
    db.delete(u)
    db.commit()
    return {"message": f"Đã xóa tài khoản {u.email}"}


# ---------------- Email ----------------
@router.get("/mails")
def mails(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    rows = db.scalars(select(MailLog).order_by(MailLog.created_at.desc(), MailLog.id.desc()).limit(100)).all()
    return [{"to": m.to, "subject": m.subject, "ok": m.ok, "created_at": m.created_at} for m in rows]


@router.post("/run-reminders")
def run_reminders(admin: User = Depends(require_admin)):
    """Chạy ngay việc quét bài tập & gửi mail (không phải chờ lịch mỗi phút)."""
    return {"sent": check_reminders()}


def _broadcast(subject: str, message: str, recipients: list[tuple[str, str]]):
    for email, name in recipients:
        mailer.mail_announcement(email, name, subject, message)


@router.post("/broadcast")
def broadcast(data: BroadcastIn, bg: BackgroundTasks, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    """Gửi thông báo qua email tới mọi người dùng đang hoạt động và đã xác nhận email."""
    recipients = db.execute(
        select(User.email, User.full_name).where(User.role == "user", User.is_active, User.email_verified)
    ).all()
    bg.add_task(_broadcast, data.subject.strip(), data.message, [tuple(r) for r in recipients])
    return {"message": f"Đang gửi thông báo tới {len(recipients)} người dùng", "count": len(recipients)}
