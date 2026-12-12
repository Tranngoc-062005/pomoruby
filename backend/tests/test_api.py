"""Kiểm thử tự động các API chính. Chạy trong thư mục backend:  pytest -v"""
import os
import tempfile
from datetime import datetime, timedelta

os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["DISABLE_SCHEDULER"] = "1"
os.environ["SMTP_USER"] = ""

import re

import pytest
from fastapi.testclient import TestClient

from app import mailer, scheduler
from app.config import now_vn
from app.main import app
from app.services.scoring import compute_score
from app.services.streak import compute_streak


MAILS: list[tuple[str, str]] = []  # (người nhận, tiêu đề) – thay cho gửi mail thật


@pytest.fixture(scope="module")
def client():
    original = mailer.send_mail
    mailer.send_mail = lambda to, subject, html: MAILS.append((to, subject)) or True
    with TestClient(app) as c:
        yield c
    mailer.send_mail = original


def last_otp(email):
    subj = next(s for to, s in reversed(MAILS) if to == email and "Mã xác nhận" in s)
    return re.search(r"\d{6}", subj).group()


def register(client, email, name="Test"):
    r = client.post("/api/auth/register", json={"full_name": name, "email": email, "password": "123456"})
    assert r.status_code == 200 and r.json()["need_verify"], r.text
    r = client.post("/api/auth/verify", json={"email": email, "code": last_otp(email)})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}


# AC01
def test_register_and_duplicate(client):
    h = register(client, "a@test.vn")
    me = client.get("/api/auth/me", headers=h).json()
    assert me["focus_level"] is None  # chưa làm trắc nghiệm → frontend chuyển sang trang trắc nghiệm
    r = client.post("/api/auth/register", json={"full_name": "X", "email": "a@test.vn", "password": "123456"})
    assert r.status_code == 400 and "tồn tại" in r.json()["detail"]


# AC02
def test_demo_login(client):
    r = client.post("/api/auth/login", json={"email": "user@pomoruby.vn", "password": "User@123"})
    assert r.status_code == 200
    assert client.post("/api/auth/login", json={"email": "user@pomoruby.vn", "password": "sai"}).status_code == 400


# AC03
def test_quiz(client):
    h = register(client, "quiz@test.vn")
    assert client.post("/api/quiz/submit", json={"answers": [3] * 9}, headers=h).status_code == 400
    r = client.post("/api/quiz/submit", json={"answers": [5, 1, 5, 1, 5, 1, 5, 1, 5, 5]}, headers=h).json()
    assert r["level"] == 5 and r["focus_min"] == 40
    assert compute_score([1, 5, 1, 5, 1, 5, 1, 5, 1, 1]) == 1
    assert compute_score([3] * 10) == 3


# AC05, AC06
def test_session_and_stats(client):
    h = register(client, "timer@test.vn")
    before = client.get("/api/stats?range=day", headers=h).json()["total_minutes"]
    r = client.post("/api/sessions", json={"mode": "focus", "planned_min": 1, "actual_sec": 180, "extra_sec": 120}, headers=h)
    assert r.status_code == 200
    client.post("/api/sessions", json={"mode": "short", "planned_min": 5, "actual_sec": 300}, headers=h)  # nghỉ: không tính
    after = client.get("/api/stats?range=day", headers=h).json()
    assert after["total_minutes"] - before == 3 and after["extra_minutes"] == 2
    for rg in ("week", "month", "year"):
        assert client.get(f"/api/stats?range={rg}", headers=h).status_code == 200


# AC07
def test_cannot_touch_other_users_data(client):
    ha, hb = register(client, "owner@test.vn"), register(client, "other@test.vn")
    due = (now_vn() + timedelta(days=5)).isoformat()
    aid = client.post("/api/assignments", json={"title": "BT", "due_at": due}, headers=ha).json()["id"]
    assert client.put(f"/api/assignments/{aid}", json={"done": True}, headers=hb).status_code == 404
    assert client.delete(f"/api/assignments/{aid}", headers=hb).status_code == 404
    assert all(a["id"] != aid for a in client.get("/api/assignments", headers=hb).json())


# AC09, AC10
def test_admin_permissions(client):
    hu = register(client, "normal@test.vn")
    assert client.get("/api/admin/users", headers=hu).status_code == 403
    tok = client.post("/api/auth/login", json={"email": "admin@pomoruby.vn", "password": "Admin@123"}).json()["token"]
    ha = {"Authorization": f"Bearer {tok}"}
    users = client.get("/api/admin/users", headers=ha).json()
    uid = next(u["id"] for u in users if u["email"] == "normal@test.vn")
    assert client.put(f"/api/admin/users/{uid}/toggle", headers=ha).json()["is_active"] is False
    assert client.post("/api/auth/login", json={"email": "normal@test.vn", "password": "123456"}).status_code == 403
    assert client.get("/api/auth/me", headers=hu).status_code == 401


# AC08
def test_reminders_and_created_mail(client):
    h = register(client, "mail@test.vn")
    now = now_vn()
    for title, delta in [("Hai ngày", timedelta(days=2)), ("Hai mươi giờ", timedelta(hours=20)),
                         ("Mười phút", timedelta(minutes=10)), ("Mười ngày", timedelta(days=10))]:
        client.post("/api/assignments", json={"title": title, "due_at": (now + delta).isoformat()}, headers=h)
    scheduler.check_reminders()
    mine = [subj for to, subj in MAILS if to == "mail@test.vn"]
    assert sum("Đã thêm bài tập" in s for s in mine) == 4  # mỗi bài đều có mail xác nhận ngay khi tạo
    assert any("3 ngày" in s and "Hai ngày" in s for s in mine)
    assert any("Sắp hết hạn" in s and "Hai mươi giờ" in s for s in mine)
    assert any("Sắp hết hạn" in s and "Mười phút" in s for s in mine)  # bài sát hạn vẫn được gửi ngay
    assert not any("Nhắc" in s and "Mười ngày" in s for s in mine)
    n = len(MAILS)
    scheduler.check_reminders()
    assert len(MAILS) == n  # không gửi trùng
    past = client.post("/api/assignments", json={"title": "Quá hạn", "due_at": (now - timedelta(hours=1)).isoformat()}, headers=h)
    assert past.status_code == 400


def test_due_mail(client):
    """Đúng giờ hạn nộp → gửi mail 'ĐÃ ĐẾN HẠN' một lần."""
    from app.database import SessionLocal
    from app.models import Assignment
    h = register(client, "due@test.vn")
    aid = client.post("/api/assignments", json={"title": "Đến hạn", "due_at": (now_vn() + timedelta(hours=2)).isoformat()}, headers=h).json()["id"]
    with SessionLocal() as db:  # giả lập thời gian trôi tới hạn
        db.get(Assignment, aid).due_at = now_vn() - timedelta(minutes=1)
        db.commit()
    scheduler.check_reminders()
    scheduler.check_reminders()
    assert sum("ĐÃ ĐẾN HẠN" in s for to, s in MAILS if to == "due@test.vn") == 1


def test_otp_flows(client):
    # Chưa xác nhận email → không đăng nhập được
    client.post("/api/auth/register", json={"full_name": "N", "email": "otp@test.vn", "password": "123456"})
    assert client.post("/api/auth/login", json={"email": "otp@test.vn", "password": "123456"}).status_code == 409
    assert client.post("/api/auth/verify", json={"email": "otp@test.vn", "code": "000000"}).status_code == 400
    tok = client.post("/api/auth/verify", json={"email": "otp@test.vn", "code": last_otp("otp@test.vn")}).json()["token"]
    h = {"Authorization": f"Bearer {tok}"}
    # Đổi mật khẩu cần OTP
    assert client.put("/api/settings/password", json={"old_password": "123456", "new_password": "abcdef", "code": "111111"}, headers=h).status_code == 400
    client.post("/api/settings/password/otp", headers=h)
    r = client.put("/api/settings/password", json={"old_password": "123456", "new_password": "abcdef", "code": last_otp("otp@test.vn")}, headers=h)
    assert r.status_code == 200
    assert client.post("/api/auth/login", json={"email": "otp@test.vn", "password": "abcdef"}).status_code == 200
    # Quên mật khẩu
    client.post("/api/auth/forgot", json={"email": "otp@test.vn"})
    r = client.post("/api/auth/reset", json={"email": "otp@test.vn", "code": last_otp("otp@test.vn"), "new_password": "zzzzzz"})
    assert r.status_code == 200
    assert client.post("/api/auth/login", json={"email": "otp@test.vn", "password": "zzzzzz"}).status_code == 200


def test_timetable_validation_and_week_override(client):
    h = register(client, "tkb@test.vn")
    ok = {"weekday": 2, "period": "sang", "subject": "Đánh giá hiệu năng", "lesson_range": "Tiết 1-3",
          "time_range": "07:00–09:30", "room": "MD-508"}
    for bad in ({"time_range": "9h - 12h"}, {"time_range": "10:00–09:00"}, {"lesson_range": "Tiết 5-2"}, {"room": " "}):
        assert client.post("/api/timetable", json={**ok, **bad}, headers=h).status_code == 422
    e = client.post("/api/timetable", json=ok, headers=h).json()
    this_week, next_week = now_vn().date(), now_vn().date() + timedelta(days=7)
    r = client.put(f"/api/timetable/{e['id']}/week/{this_week}", json={"status": "nghi", "note": "GV bận"}, headers=h)
    assert r.json()["week_status"] == "nghi"
    now_list = client.get(f"/api/timetable?week={this_week}", headers=h).json()
    next_list = client.get(f"/api/timetable?week={next_week}", headers=h).json()
    assert now_list[0]["week_status"] == "nghi" and now_list[0]["week_note"] == "GV bận"
    assert next_list[0]["week_status"] == "normal"  # tuần sau tự về bình thường


def test_streak_rules():
    now = datetime(2026, 12, 11, 20, 0)
    daily = {(now - timedelta(days=i)).date(): 200 for i in range(10)}
    r = compute_streak(daily, now - timedelta(hours=1), now)
    assert r["streak"] == 10 and r["rank"]["name"] == "Chiến tướng"
    lost = compute_streak(daily, now - timedelta(hours=25), now)
    assert lost["streak"] == 0 and lost["rank"] is None
    short = compute_streak({now.date(): 30}, now, now)
    assert short["streak"] == 1 and short["rank"]["name"] == "Tân binh"


def test_admin_features(client):
    tok = client.post("/api/auth/login", json={"email": "admin@pomoruby.vn", "password": "Admin@123"}).json()["token"]
    ha = {"Authorization": f"Bearer {tok}"}
    hu = register(client, "managed@test.vn", "Người Được Quản Lý")
    client.post("/api/sessions", json={"mode": "focus", "planned_min": 25, "actual_sec": 1500}, headers=hu)
    uid = next(u["id"] for u in client.get("/api/admin/users?q=managed", headers=ha).json())
    assert client.get("/api/admin/overview", headers=ha).json()["users"] >= 1
    assert len(client.get("/api/admin/activity", headers=ha).json()["labels"]) == 14
    assert any(t["email"] == "managed@test.vn" for t in client.get("/api/admin/top", headers=ha).json())
    detail = client.get(f"/api/admin/users/{uid}", headers=ha).json()
    assert detail["sessions"] == 1 and detail["total_hours"] == 0.4
    # Đặt lại mật khẩu → mail mật khẩu tạm; mật khẩu cũ hết hiệu lực
    client.post(f"/api/admin/users/{uid}/reset-password", headers=ha)
    assert any(to == "managed@test.vn" and "đặt lại" in s for to, s in MAILS)
    assert client.post("/api/auth/login", json={"email": "managed@test.vn", "password": "123456"}).status_code == 400
    # Đổi vai trò, không tự thao tác với chính mình
    assert client.put(f"/api/admin/users/{uid}/role", json={"role": "admin"}, headers=ha).json()["role"] == "admin"
    me = client.get("/api/auth/me", headers=ha).json()["id"]
    assert client.delete(f"/api/admin/users/{me}", headers=ha).status_code == 400
    # Gửi thông báo + xóa tài khoản
    assert client.post("/api/admin/broadcast", json={"subject": "Bảo trì", "message": "Tối nay bảo trì"}, headers=ha).status_code == 200
    assert client.delete(f"/api/admin/users/{uid}", headers=ha).status_code == 200
    assert client.get(f"/api/admin/users/{uid}", headers=ha).status_code == 404
    assert client.get("/api/admin/mails", headers=hu).status_code in (401, 403)
