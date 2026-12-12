"""Chức năng quản trị (chỉ role admin)."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Assignment, FocusSession, User
from ..scheduler import check_reminders
from ..security import require_admin

router = APIRouter(prefix="/api/admin", tags=["Quản trị"])


@router.get("/overview")
def overview(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    focus = FocusSession.mode == "focus"
    return {
        "users": db.scalar(select(func.count(User.id))),
        "active_users": db.scalar(select(func.count(User.id)).where(User.is_active)),
        "sessions": db.scalar(select(func.count(FocusSession.id)).where(focus)),
        "total_hours": round((db.scalar(select(func.sum(FocusSession.actual_sec)).where(focus)) or 0) / 3600, 1),
        "assignments": db.scalar(select(func.count(Assignment.id))),
    }


@router.get("/users")
def users(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    minutes = dict(
        db.execute(
            select(FocusSession.user_id, func.sum(FocusSession.actual_sec))
            .where(FocusSession.mode == "focus")
            .group_by(FocusSession.user_id)
        ).all()
    )
    return [
        {
            "id": u.id,
            "full_name": u.full_name,
            "email": u.email,
            "role": u.role,
            "is_active": u.is_active,
            "focus_level": u.focus_level,
            "total_hours": round((minutes.get(u.id) or 0) / 3600, 1),
            "created_at": u.created_at,
        }
        for u in db.scalars(select(User).order_by(User.id)).all()
    ]


@router.put("/users/{user_id}/toggle")
def toggle(user_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    u = db.get(User, user_id)
    if not u:
        raise HTTPException(404, "Không tìm thấy người dùng")
    if u.id == admin.id:
        raise HTTPException(400, "Không thể tự khóa tài khoản của mình")
    u.is_active = not u.is_active
    db.commit()
    return {"id": u.id, "is_active": u.is_active}


@router.post("/run-reminders")
def run_reminders(admin: User = Depends(require_admin)):
    """Chạy ngay việc quét bài tập & gửi mail (dùng khi demo, không phải chờ lịch 10 phút)."""
    return {"sent": check_reminders()}
