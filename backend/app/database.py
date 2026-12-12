"""Kết nối CSDL qua SQLAlchemy."""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import DATABASE_URL

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """Dependency của FastAPI: mở một phiên CSDL cho mỗi request rồi đóng lại."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def migrate():
    """Thêm cột mới vào CSDL SQLite đã có (create_all không tự thêm cột cho bảng cũ)."""
    if not DATABASE_URL.startswith("sqlite"):
        return
    added = {
        "users": [("email_verified", "BOOLEAN NOT NULL DEFAULT 1")],
        "assignments": [("reminded_due", "BOOLEAN NOT NULL DEFAULT 0")],
    }
    with engine.begin() as conn:
        for table, cols in added.items():
            existing = {row[1] for row in conn.exec_driver_sql(f"PRAGMA table_info({table})")}
            for name, ddl in cols:
                if existing and name not in existing:
                    conn.exec_driver_sql(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}")
