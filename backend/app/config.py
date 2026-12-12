"""Đọc cấu hình từ biến môi trường / tệp .env."""
import os
from datetime import datetime
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-chi-dung-khi-chay-thu")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./pomoruby.db")
SMTP_USER = os.getenv("SMTP_USER", "").strip()
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "").replace(" ", "")
# Gửi mail qua HTTPS (Google Apps Script) – dùng khi host chặn SMTP (vd Render gói miễn phí)
MAIL_RELAY_URL = os.getenv("MAIL_RELAY_URL", "").strip()
MAIL_RELAY_SECRET = os.getenv("MAIL_RELAY_SECRET", "").strip()
REMINDER_CHECK_MINUTES = int(os.getenv("REMINDER_CHECK_MINUTES", "1"))
DISABLE_SCHEDULER = os.getenv("DISABLE_SCHEDULER", "0") == "1"
TOKEN_DAYS = 7

VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")


def now_vn() -> datetime:
    """Giờ Việt Nam hiện tại (không gắn tzinfo) – mọi mốc thời gian trong CSDL dùng giờ này."""
    return datetime.now(VN_TZ).replace(tzinfo=None, microsecond=0)
