"""Lưu phiên Pomodoro, thống kê thời gian học và chuỗi ngày."""
import calendar
from collections import defaultdict
from datetime import date, datetime, timedelta
from typing import Literal

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..config import now_vn
from ..database import get_db
from ..models import FocusSession, User
from ..schemas import BeaconIn, SessionIn, SessionOut
from ..security import get_current_user, user_from_token
from ..services.streak import compute_streak

router = APIRouter(prefix="/api", tags=["Phiên và thống kê"])


def _save(user: User, data: SessionIn, db: Session) -> FocusSession:
    # Mốc thời gian do server tính theo giờ VN để tránh lệch đồng hồ/múi giờ của máy khách
    ended = now_vn()
    s = FocusSession(
        user_id=user.id,
        mode=data.mode,
        planned_min=data.planned_min,
        actual_sec=data.actual_sec,
        extra_sec=min(data.extra_sec, data.actual_sec),
        started_at=ended - timedelta(seconds=data.actual_sec),
        ended_at=ended,
        source=data.source,
    )
    db.add(s)
    db.commit()
    return s


@router.post("/sessions", response_model=SessionOut)
def create_session(data: SessionIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _save(user, data, db)


@router.post("/sessions/beacon", status_code=204)
def beacon(data: BeaconIn, db: Session = Depends(get_db)):
    """Dùng khi người dùng đóng tab lúc đang 'học thêm' (navigator.sendBeacon không gửi được header)."""
    _save(user_from_token(data.token, db), data, db)


@router.get("/sessions/recent", response_model=list[SessionOut])
def recent(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    q = select(FocusSession).where(FocusSession.user_id == user.id).order_by(FocusSession.ended_at.desc()).limit(10)
    return db.scalars(q).all()


def _range_bounds(range_: str, offset: int, today: date):
    """Trả về (ngày bắt đầu, ngày kết thúc (không gồm), nhãn các cột, hàm xếp cột, tiêu đề)."""
    if range_ == "day":
        d = today + timedelta(days=offset)
        start = datetime.combine(d, datetime.min.time())
        return start, start + timedelta(days=1), [f"{h}h" for h in range(24)], lambda t: t.hour, d.strftime("%d/%m/%Y")
    if range_ == "week":
        monday = today - timedelta(days=today.weekday()) + timedelta(weeks=offset)
        start = datetime.combine(monday, datetime.min.time())
        labels = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]
        title = f"{monday:%d/%m} – {monday + timedelta(days=6):%d/%m/%Y}"
        return start, start + timedelta(days=7), labels, lambda t: t.weekday(), title
    if range_ == "month":
        y, m = today.year, today.month + offset
        while m < 1:
            y, m = y - 1, m + 12
        while m > 12:
            y, m = y + 1, m - 12
        days = calendar.monthrange(y, m)[1]
        start = datetime(y, m, 1)
        return start, start + timedelta(days=days), [str(i) for i in range(1, days + 1)], lambda t: t.day - 1, f"Tháng {m}/{y}"
    y = today.year + offset
    labels = [f"T{i}" for i in range(1, 13)]
    return datetime(y, 1, 1), datetime(y + 1, 1, 1), labels, lambda t: t.month - 1, f"Năm {y}"


@router.get("/stats")
def stats(
    range: Literal["day", "week", "month", "year"] = "week",
    offset: int = 0,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    start, end, labels, bucket, title = _range_bounds(range, offset, now_vn().date())
    rows = db.scalars(
        select(FocusSession).where(
            FocusSession.user_id == user.id,
            FocusSession.mode == "focus",
            FocusSession.ended_at >= start,
            FocusSession.ended_at < end,
        )
    ).all()
    values = [0.0] * len(labels)
    for s in rows:
        values[bucket(s.ended_at)] += s.actual_sec / 60
    total = sum(values)
    return {
        "range": range,
        "offset": offset,
        "title": title,
        "labels": labels,
        "minutes": [round(v, 1) for v in values],
        "total_minutes": round(total),
        "sessions": len(rows),
        "extra_minutes": round(sum(s.extra_sec for s in rows) / 60),
    }


@router.get("/stats/streak")
def streak(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.execute(
        select(FocusSession.ended_at, FocusSession.actual_sec).where(
            FocusSession.user_id == user.id, FocusSession.mode == "focus"
        )
    ).all()
    daily: dict[date, float] = defaultdict(float)
    for ended, sec in rows:
        daily[ended.date()] += sec / 60
    last_end = db.scalar(
        select(func.max(FocusSession.ended_at)).where(FocusSession.user_id == user.id, FocusSession.mode == "focus")
    )
    result = compute_streak(daily, last_end, now_vn())
    result["total_hours"] = round(sum(daily.values()) / 60, 1)
    return result
