"""Tạo và kiểm tra mã OTP 6 số (lưu dạng băm, hết hạn sau 10 phút, tối đa 5 lần nhập sai)."""
import hashlib
import secrets
from datetime import timedelta

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from ..config import SECRET_KEY, now_vn
from ..models import OtpCode

TTL = timedelta(minutes=10)
RESEND_AFTER = timedelta(seconds=60)
MAX_ATTEMPTS = 5


def _hash(code: str) -> str:
    return hashlib.sha256((SECRET_KEY + code).encode()).hexdigest()


def create_otp(db: Session, email: str, purpose: str) -> str:
    """Tạo mã mới (hủy mã cũ cùng mục đích). Chặn gửi lại quá nhanh (< 60 giây)."""
    now = now_vn()
    last = db.scalar(
        select(OtpCode).where(OtpCode.email == email, OtpCode.purpose == purpose).order_by(OtpCode.created_at.desc()).limit(1)
    )
    if last and not last.used and now - last.created_at < RESEND_AFTER:
        wait = int((RESEND_AFTER - (now - last.created_at)).total_seconds())
        raise HTTPException(429, f"Vui lòng đợi {wait} giây rồi gửi lại mã")
    db.execute(update(OtpCode).where(OtpCode.email == email, OtpCode.purpose == purpose).values(used=True))
    code = f"{secrets.randbelow(10**6):06d}"
    db.add(OtpCode(email=email, purpose=purpose, code_hash=_hash(code), expires_at=now + TTL))
    db.commit()
    return code


def verify_otp(db: Session, email: str, purpose: str, code: str) -> None:
    """Báo lỗi 400 nếu mã sai / hết hạn / nhập sai quá nhiều; đúng thì đánh dấu đã dùng."""
    otp = db.scalar(
        select(OtpCode)
        .where(OtpCode.email == email, OtpCode.purpose == purpose, OtpCode.used.is_(False))
        .order_by(OtpCode.created_at.desc())
        .limit(1)
    )
    if not otp or otp.expires_at < now_vn():
        raise HTTPException(400, "Mã OTP đã hết hạn hoặc chưa được gửi. Vui lòng bấm “Gửi lại mã”")
    if otp.attempts >= MAX_ATTEMPTS:
        raise HTTPException(400, "Nhập sai quá nhiều lần. Vui lòng gửi lại mã mới")
    if otp.code_hash != _hash((code or "").strip()):
        otp.attempts += 1
        db.commit()
        raise HTTPException(400, f"Mã OTP không đúng (còn {MAX_ATTEMPTS - otp.attempts} lần thử)")
    otp.used = True
    db.commit()
