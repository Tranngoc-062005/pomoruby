"""Cài đặt cá nhân và đổi mật khẩu."""
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import mailer
from ..database import get_db
from ..models import User
from ..schemas import PasswordIn, SettingsIn, UserOut
from ..security import get_current_user, hash_password, verify_password
from ..services.otp import create_otp, verify_otp

router = APIRouter(prefix="/api/settings", tags=["Cài đặt"])


@router.put("", response_model=UserOut)
def update_settings(data: SettingsIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    for k, v in data.model_dump(exclude_none=True).items():
        setattr(user, k, v)
    db.commit()
    return user


@router.post("/password/otp")
def password_otp(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Bước 1 đổi mật khẩu: gửi mã OTP về email của tài khoản."""
    code = create_otp(db, user.email, "change_password")
    if not mailer.mail_otp(user.email, user.full_name, code, "change_password"):
        raise HTTPException(502, "Không gửi được email. Vui lòng thử lại sau")
    return {"message": f"Đã gửi mã OTP tới {user.email}"}


@router.put("/password")
def change_password(data: PasswordIn, bg: BackgroundTasks, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Bước 2: kiểm tra mật khẩu cũ + mã OTP rồi mới đổi."""
    if not verify_password(data.old_password, user.password_hash):
        raise HTTPException(400, "Mật khẩu cũ không đúng")
    verify_otp(db, user.email, "change_password", data.code)
    user.password_hash = hash_password(data.new_password)
    db.commit()
    bg.add_task(mailer.mail_password_changed, user.email, user.full_name)
    return {"message": "Đổi mật khẩu thành công"}
