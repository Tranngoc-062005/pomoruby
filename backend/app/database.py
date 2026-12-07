"""Kết nối CSDL bằng SQLAlchemy (ORM)."""

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import settings

is_sqlite = settings.database_url.startswith("sqlite")

engine = create_engine(
    settings.database_url,
    # SQLite mặc định chỉ cho một luồng dùng kết nối; FastAPI chạy nhiều luồng nên tắt kiểm tra này.
    connect_args={"check_same_thread": False} if is_sqlite else {},
)

if is_sqlite:

    @event.listens_for(engine, "connect")
    def _bat_khoa_ngoai(dbapi_connection, _record):
        # SQLite mặc định KHÔNG kiểm tra khóa ngoại; bật lên để dữ liệu nhất quán.
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Lớp cha của mọi model: mỗi class con ứng với một bảng."""


def get_db():
    """Mỗi request mở một phiên CSDL và luôn đóng lại khi xong."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
