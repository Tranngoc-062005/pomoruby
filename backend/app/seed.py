"""Tạo tài khoản demo và dữ liệu mẫu.

Chạy:  python -m app.seed          (chỉ tạo nếu chưa có)
       python -m app.seed --reset  (xóa dữ liệu mẫu của tài khoản demo rồi tạo lại theo giờ hiện tại)
"""
import random
import sys
from datetime import timedelta

from sqlalchemy import delete, select

from .config import now_vn
from .database import Base, SessionLocal, engine, migrate
from .models import Assignment, Exam, FocusSession, TimetableEntry, User, WeekNote
from .security import hash_password

DEMO_ADMIN = ("admin@pomoruby.vn", "Admin@123", "Quản trị viên")
DEMO_USER = ("user@pomoruby.vn", "User@123", "Người dùng Demo")

TIMETABLE = [
    (0, "sang", "Nguyên lý kế toán", "FIN2010", "Tiết 1-3", "07:00–09:30", "MD-308", "GV A"),
    (1, "sang", "Quản lý dự án phần mềm", "CSE3045", "Tiết 1-3", "07:00–09:30", "MD-305", "GV B"),
    (1, "chieu", "Các công cụ trong AI", "CSE3051", "Tiết 7-9", "13:00–15:30", "Online 1", "GV C"),
    (2, "sang", "Đánh giá hiệu năng hệ thống", "CSE3060", "Tiết 1-3", "07:00–09:30", "MD-306", "GV D"),
    (3, "chieu", "Học máy trong kinh tế và tài chính", "CSE3071", "Tiết 7-9", "13:00–15:30", "MD-401", "GV E"),
    (4, "chieu", "Công nghệ tài chính và ứng dụng", "CSE3080", "Tiết 7-9", "13:00–15:30", "MD-307", "GV F"),
    (5, "sang", "Lập trình nâng cao", "CSE2010", "Tiết 1-3", "07:00–09:30", "MD-307", "GV G"),
    (0, "toi", "Thực tập nghề nghiệp", "CSE3990", "Tiết 11-13", "18:00–19:50", "Phòng 2", "GV H"),
]


def _ensure_user(db, email, pw, name, role, level):
    u = db.scalar(select(User).where(User.email == email))
    if not u:
        u = User(email=email, password_hash=hash_password(pw), full_name=name, role=role, focus_level=level)
        if level:
            u.focus_min, u.short_break_min, u.long_break_min = 25, 5, 15
        db.add(u)
        db.commit()
    return u


def _sample_data(db, u: User):
    now = now_vn()
    rnd = random.Random(42)
    # 11 ngày trước + hôm nay, mỗi ngày 3–4 giờ → đạt danh hiệu "Chiến tướng"
    for days_ago in range(11, -1, -1):
        day_end = now - timedelta(days=days_ago)
        n = rnd.randint(8, 10) if days_ago else 3
        t = day_end - timedelta(minutes=n * 30 + 60)
        for _ in range(n):
            sec = 25 * 60 + rnd.choice([0, 0, 60, 180, 300])
            t += timedelta(minutes=30)
            db.add(FocusSession(user_id=u.id, mode="focus", planned_min=25, actual_sec=sec,
                                extra_sec=sec - 1500, started_at=t - timedelta(seconds=sec), ended_at=t))
    # Vài tháng trước để biểu đồ năm có dữ liệu
    for months_ago in range(1, 6):
        t = now - timedelta(days=30 * months_ago + 3)
        for _ in range(rnd.randint(20, 40)):
            db.add(FocusSession(user_id=u.id, mode="focus", planned_min=25, actual_sec=1500, extra_sec=0,
                                started_at=t - timedelta(minutes=25), ended_at=t))
            t -= timedelta(hours=7)
    for row in TIMETABLE:
        db.add(TimetableEntry(user_id=u.id, weekday=row[0], period=row[1], subject=row[2], code=row[3],
                              lesson_range=row[4], time_range=row[5], room=row[6], teacher=row[7]))
    monday = now.date() - timedelta(days=now.weekday())
    db.add(WeekNote(user_id=u.id, week_start=monday, content="- Hoàn thành báo cáo dự án cá nhân\n- Ôn tập Học máy"))
    db.add(Exam(user_id=u.id, subject="Học máy trong kinh tế", exam_at=(now + timedelta(days=5)).replace(hour=8, minute=0, second=0), room="MD-401"))
    db.add(Exam(user_id=u.id, subject="Lập trình nâng cao", exam_at=(now + timedelta(days=12)).replace(hour=13, minute=30, second=0), room="MD-307"))
    db.add(Assignment(user_id=u.id, title="Bài tập lớn Công nghệ tài chính", content="Nộp file báo cáo PDF trên LMS",
                      due_at=now + timedelta(days=2, hours=5), reminded_3d=False))
    db.add(Assignment(user_id=u.id, title="Quiz chương 5 Học máy", content="Làm quiz online 20 câu",
                      due_at=now + timedelta(hours=20), reminded_3d=True))
    db.add(Assignment(user_id=u.id, title="Đọc tài liệu Lập trình nâng cao", content="Chương 3, 4",
                      due_at=now + timedelta(days=7)))
    db.commit()


def seed(reset: bool = False):
    Base.metadata.create_all(engine)
    migrate()
    with SessionLocal() as db:
        _ensure_user(db, *DEMO_ADMIN, role="admin", level=4)
        u = _ensure_user(db, *DEMO_USER, role="user", level=4)
        if reset:
            for model in (FocusSession, TimetableEntry, WeekNote, Exam, Assignment):
                db.execute(delete(model).where(model.user_id == u.id))
            db.commit()
        has_data = db.scalar(select(FocusSession.id).where(FocusSession.user_id == u.id).limit(1))
        if not has_data:
            _sample_data(db, u)
            print("Đã tạo dữ liệu mẫu cho tài khoản demo.")


if __name__ == "__main__":
    seed(reset="--reset" in sys.argv)
    print("Xong. Tài khoản demo: admin@pomoruby.vn / Admin@123 · user@pomoruby.vn / User@123")
