"""Điểm khởi động ứng dụng Pomoruby.

Chạy (trong thư mục backend):  uvicorn app.main:app --reload
Mở:  http://127.0.0.1:8000   ·   Tài liệu API tự sinh: http://127.0.0.1:8000/docs
"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import DISABLE_SCHEDULER
from .routers import admin, auth, quiz, schedule, sessions, settings
from .scheduler import start_scheduler
from .seed import seed

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI):
    seed()  # tạo bảng + tài khoản demo nếu chưa có
    sched = None if DISABLE_SCHEDULER else start_scheduler()  # gửi mail nhắc định kỳ
    yield
    if sched:
        sched.shutdown(wait=False)


app = FastAPI(title="Pomoruby API", version="1.0", lifespan=lifespan)

# Cho phép tiện ích Chrome gọi API
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

for r in (auth.router, quiz.router, sessions.router, schedule.router, settings.router, admin.router):
    app.include_router(r)


@app.get("/api/health", tags=["Hệ thống"])
def health():
    return {"status": "ok"}


# Phục vụ giao diện (đặt cuối cùng để không che các đường dẫn /api)
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
