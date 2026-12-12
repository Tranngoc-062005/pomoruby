"""Đăng ký (xác nhận email bằng OTP), đăng nhập, quên mật khẩu, thông tin tài khoản."""
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import mailer
from ..database import get_db
from ..models import User
from ..schemas import EmailIn, LoginIn, RegisterIn, ResetIn, TokenOut, UserOut, VerifyIn
from ..security import create_token, get_current_user, hash_password, verify_password
from ..services.otp import create_otp, verify_otp

router = APIRouter(prefix="/api/auth", tags=["Tài khoản"])

# Mã lỗi riêng để giao diện biết cần chuyển sang bước nhập OTP
NOT_VERIFIED = "Email chưa được xác nhận. Mã OTP mới đã được gửi tới email của bạn"


def _send_otp(db: Session, user: User, purpose: str):
    code = create_otp(db, user.email, purpose)
    if not mailer.mail_otp(user.email, user.full_name, code, purpose):
        raise HTTPException(502, "Không gửi được email. Vui lòng kiểm tra cấu hình Gmail hoặc thử lại sau")


@router.post("/register")
def register(data: RegisterIn, db: Session = Depends(get_db)):
    """Bước 1: tạo tài khoản (chưa kích hoạt) và gửi mã OTP tới email."""
    user = db.scalar(select(User).where(User.email == data.email))
    if user and user.email_verified:
        raise HTTPException(400, "Email đã tồn tại")
    if user:  # đăng ký lại khi chưa xác nhận: cập nhật thông tin
        user.full_name, user.password_hash = data.full_name.strip(), hash_password(data.password)
    else:
        user = User(full_name=data.full_name.strip(), email=data.email,
                    password_hash=hash_password(data.password), email_verified=False)
        db.add(user)
    db.commit()
    _send_otp(db, user, "register")
    return {"need_verify": True, "email": user.email, "message": "Đã gửi mã OTP tới email của bạn"}


@router.post("/verify", response_model=TokenOut)
def verify(data: VerifyIn, bg: BackgroundTasks, db: Session = Depends(get_db)):
    """Bước 2: nhập đúng mã OTP → kích hoạt tài khoản và đăng nhập luôn."""
    user = db.scalar(select(User).where(User.email == data.email.strip().lower()))
    if not user:
        raise HTTPException(404, "Không tìm thấy tài khoản")
    verify_otp(db, user.email, "register", data.code)
    user.email_verified = True
    db.commit()
    bg.add_task(mailer.mail_welcome, user.email, user.full_name)
    return {"token": create_token(user.id), "user": user}


@router.post("/resend")
def resend(data: EmailIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.strip().lower()))
    if not user or user.email_verified:
        raise HTTPException(400, "Tài khoản không cần xác nhận")
    _send_otp(db, user, "register")
    return {"message": "Đã gửi lại mã OTP"}


@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.strip().lower()))
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(400, "Sai email hoặc mật khẩu")
    if not user.is_active:
        raise HTTPException(403, "Tài khoản đã bị khóa. Vui lòng liên hệ quản trị viên")
    if not user.email_verified:
        try:
            _send_otp(db, user, "register")
        except HTTPException as e:
            if e.status_code != 429:  # vừa gửi mã trong 60 giây → dùng mã cũ
                raise
        raise HTTPException(409, NOT_VERIFIED)
    return {"token": create_token(user.id), "user": user}


@router.post("/forgot")
def forgot(data: EmailIn, db: Session = Depends(get_db)):
    """Quên mật khẩu: gửi OTP nếu email tồn tại (luôn trả cùng thông báo để không lộ email nào đã đăng ký)."""
    user = db.scalar(select(User).where(User.email == data.email.strip().lower()))
    if user and user.is_active:
        _send_otp(db, user, "reset_password")
    return {"message": "Nếu email đã đăng ký, mã OTP đã được gửi tới hộp thư"}


@router.post("/reset")
def reset(data: ResetIn, bg: BackgroundTasks, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.strip().lower()))
    if not user:
        raise HTTPException(400, "Mã OTP không đúng")
    verify_otp(db, user.email, "reset_password", data.code)
    user.password_hash = hash_password(data.new_password)
    user.email_verified = True  # nhận được mã qua email nghĩa là email đúng
    db.commit()
    bg.add_task(mailer.mail_password_changed, user.email, user.full_name)
    return {"message": "Đặt lại mật khẩu thành công. Hãy đăng nhập bằng mật khẩu mới"}


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
