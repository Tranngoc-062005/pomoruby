"""Điểm khởi động ứng dụng FastAPI.

Chạy thử:  uv run uvicorn app.main:app --reload   (đứng trong thư mục backend)
Tài liệu API tự sinh: http://127.0.0.1:8000/docs
"""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from . import models  # noqa: F401  (import để SQLAlchemy biết các bảng trước khi tạo)
from .database import Base, engine
from .routers import auth

# backend/app/main.py -> lên 2 cấp là thư mục gốc repo -> frontend/
FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Tạo các bảng nếu chưa có (chưa dùng công cụ migration vì phạm vi dự án nhỏ).
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Focus Pomodoro API", version="0.1.0", lifespan=lifespan)

app.include_router(auth.router)


@app.get("/api/health", tags=["Hệ thống"])
def health():
    """Dùng để kiểm tra dịch vụ còn sống (curl trên VPS)."""
    return {"status": "ok"}


# Phục vụ giao diện (HTML/CSS/JS) ở cùng địa chỉ với API -> không cần cấu hình CORS.
# Phải đặt SAU các router để các đường dẫn /api/... được xử lý trước.
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
