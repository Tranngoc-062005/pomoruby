"""Tính chuỗi ngày học liên tiếp và danh hiệu (docs/DESIGN.md §6)."""
from datetime import date, datetime, timedelta

MIN_DAY_MINUTES = 25  # một ngày được tính vào chuỗi khi học ≥ 25 phút
LOSE_AFTER = timedelta(hours=24)  # quá 24h kể từ phiên cuối không học → mất chuỗi

# (tên, biểu tượng, số ngày tối thiểu, số giờ tối thiểu mỗi ngày) – xếp từ cao xuống thấp
RANKS = [
    ("Chiến tướng", "👑", 10, 3),
    ("Dũng sĩ", "⚔️", 7, 2),
    ("Chiến binh", "🛡️", 3, 1),
    ("Tân binh", "🌱", 1, 0),
]


def compute_streak(daily_minutes: dict[date, float], last_end: datetime | None, now: datetime) -> dict:
    """daily_minutes: {ngày: số phút tập trung}; last_end: lúc kết thúc phiên tập trung gần nhất."""
    today = now.date()
    streak_days: list[date] = []
    lost = last_end is None or now - last_end > LOSE_AFTER

    if not lost:
        # Hôm nay chưa đủ 25 phút thì bắt đầu đếm từ hôm qua (chuỗi vẫn giữ)
        day = today if daily_minutes.get(today, 0) >= MIN_DAY_MINUTES else today - timedelta(days=1)
        while daily_minutes.get(day, 0) >= MIN_DAY_MINUTES:
            streak_days.append(day)
            day -= timedelta(days=1)

    length = len(streak_days)
    # Hôm nay chưa kết thúc nên không dùng để xét số giờ tối thiểu (trừ khi chuỗi chỉ có hôm nay)
    judged = [d for d in streak_days if d != today] or streak_days
    min_hours = min((daily_minutes[d] / 60 for d in judged), default=0)

    rank = None
    for name, icon, need_days, need_hours in RANKS:
        if length >= need_days and min_hours >= need_hours:
            rank = {"name": name, "icon": icon}
            break

    # Danh hiệu kế tiếp (để hiện tiến độ)
    next_rank = None
    for name, icon, need_days, need_hours in reversed(RANKS):
        if not (length >= need_days and min_hours >= need_hours):
            next_rank = {"name": name, "icon": icon, "days": need_days, "hours": need_hours}
            break

    hours_left = None
    if last_end and not lost:
        hours_left = round((LOSE_AFTER - (now - last_end)).total_seconds() / 3600, 1)

    return {
        "streak": length,
        "today_minutes": round(daily_minutes.get(today, 0)),
        "today_counted": daily_minutes.get(today, 0) >= MIN_DAY_MINUTES,
        "min_day_minutes": MIN_DAY_MINUTES,
        "rank": rank,
        "next_rank": next_rank,
        "hours_before_lose": hours_left,
        "ranks": [{"name": n, "icon": i, "days": d, "hours": h} for n, i, d, h in reversed(RANKS)],
    }
