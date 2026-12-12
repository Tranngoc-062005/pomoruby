"""Việc chạy nền: quét bài tập và gửi email nhắc trước 3 ngày, trước 24 giờ và đúng giờ hạn nộp."""
from datetime import timedelta

from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy import select

from . import mailer
from .config import REMINDER_CHECK_MINUTES, now_vn
from .database import SessionLocal
from .models import Assignment, User


def left_text(left: timedelta) -> str:
    """Thời gian còn lại dạng chữ: 'còn 2 ngày 5 giờ', 'còn 3 giờ 20 phút', 'còn 9 phút'."""
    mins = max(1, int(left.total_seconds() // 60))
    d, h, m = mins // 1440, (mins % 1440) // 60, mins % 60
    if d:
        return f"còn {d} ngày {h} giờ"
    if h:
        return f"còn {h} giờ {m} phút"
    return f"còn {m} phút"


def _remind(user: User, a: Assignment, kind: str, left: timedelta) -> bool:
    return mailer.mail_reminder(user.email, user.full_name, a.title, a.content, a.due_at, left_text(left), kind)


def check_reminders() -> int:
    """Gửi mail cho bài tập chưa xong: còn ≤ 3 ngày, còn ≤ 24 giờ, và khi đã đến hạn. Trả về số mail đã gửi."""
    sent = 0
    now = now_vn()
    with SessionLocal() as db:
        rows = db.execute(
            select(Assignment, User)
            .join(User, User.id == Assignment.user_id)
            .where(
                Assignment.done.is_(False),
                Assignment.reminded_due.is_(False),
                Assignment.due_at > now - timedelta(days=1),  # bỏ qua bài quá hạn lâu, tránh gửi dồn
                User.is_active.is_(True),
            )
        ).all()
        for a, user in rows:
            left = a.due_at - now
            if left <= timedelta(0):
                if _remind(user, a, "due", left):
                    a.reminded_due = a.reminded_1d = a.reminded_3d = True
                    sent += 1
            elif left <= timedelta(days=1) and not a.reminded_1d:
                # Gồm cả bài sát hạn (vd còn 10 phút): gửi ngay ở lần quét đầu tiên
                if _remind(user, a, "1d", left):
                    a.reminded_1d = a.reminded_3d = True
                    sent += 1
            elif left <= timedelta(days=3) and not a.reminded_3d:
                if _remind(user, a, "3d", left):
                    a.reminded_3d = True
                    sent += 1
        db.commit()
    return sent


def start_scheduler() -> BackgroundScheduler:
    sched = BackgroundScheduler(timezone="Asia/Ho_Chi_Minh")
    sched.add_job(check_reminders, "interval", minutes=REMINDER_CHECK_MINUTES, id="reminders", next_run_time=now_vn())
    sched.start()
    return sched
