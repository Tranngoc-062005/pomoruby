"""Gửi email qua Gmail SMTP và các mẫu email của Pomoruby.

Chưa cấu hình SMTP (.env để trống) → in nội dung mail ra terminal (chế độ thử).
"""
import logging
import re
import smtplib
from email.mime.text import MIMEText
from html import escape

from .config import SMTP_PASSWORD, SMTP_USER

log = logging.getLogger("pomoruby.mail")


def send_mail(to: str, subject: str, html: str) -> bool:
    if not SMTP_USER or not SMTP_PASSWORD:
        text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()
        print(f"\n[MAIL THỬ] Tới: {to}\n  Tiêu đề: {subject}\n  Nội dung: {text[:300]}\n  (Chưa cấu hình SMTP nên chỉ in ra đây)\n")
        return True
    msg = MIMEText(html, "html", "utf-8")
    msg["Subject"] = subject
    msg["From"] = f"Pomoruby <{SMTP_USER}>"
    msg["To"] = to
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as smtp:
            smtp.login(SMTP_USER, SMTP_PASSWORD)
            smtp.send_message(msg)
        print(f"[MAIL] Đã gửi tới {to}: {subject}")
        return True
    except Exception as e:  # không để lỗi mail làm sập server
        log.error("Gửi mail thất bại tới %s: %s", to, e)
        print(f"[MAIL LỖI] {to}: {e}")
        return False


# ---------------- Mẫu email ----------------
def _layout(title: str, body: str) -> str:
    return f"""
    <div style="font-family:Arial,sans-serif;max-width:520px;margin:auto;border:1px solid #eee;border-radius:12px;overflow:hidden">
      <div style="background:#BA4949;color:#fff;padding:14px 20px;font-size:18px;font-weight:bold">🍅 Pomoruby</div>
      <div style="padding:20px;color:#1f2933;line-height:1.55">
        <h2 style="margin:0 0 12px;color:#BA4949;font-size:19px">{title}</h2>
        {body}
        <p style="color:#888;font-size:13px;margin-top:22px">Cùng nhau tiến về phía trước! 🍅</p>
      </div>
    </div>"""


OTP_PURPOSE = {
    "register": ("Xác nhận đăng ký tài khoản", "để hoàn tất đăng ký tài khoản Pomoruby"),
    "change_password": ("Xác nhận đổi mật khẩu", "để đổi mật khẩu tài khoản Pomoruby"),
    "reset_password": ("Đặt lại mật khẩu", "để đặt lại mật khẩu tài khoản Pomoruby"),
}


def mail_otp(to: str, name: str, code: str, purpose: str) -> bool:
    title, why = OTP_PURPOSE[purpose]
    body = f"""<p>Chào {escape(name)},</p>
      <p>Mã OTP của bạn {why} là:</p>
      <p style="font-size:32px;font-weight:bold;letter-spacing:8px;background:#fef2f2;color:#BA4949;text-align:center;padding:12px;border-radius:10px">{code}</p>
      <p>Mã có hiệu lực trong <b>10 phút</b>. Không chia sẻ mã này cho bất kỳ ai.</p>
      <p style="color:#888;font-size:13px">Nếu bạn không yêu cầu, hãy bỏ qua email này.</p>"""
    return send_mail(to, f"[Pomoruby] Mã xác nhận {code} – {title}", _layout(title, body))


def mail_welcome(to: str, name: str) -> bool:
    body = f"""<p>Chào {escape(name)},</p>
      <p>Tài khoản Pomoruby của bạn đã được xác nhận thành công 🎉</p>
      <p>Hãy làm bài trắc nghiệm 10 câu để Pomoruby gợi ý thời gian học phù hợp với bạn nhé.</p>"""
    return send_mail(to, "[Pomoruby] Chào mừng bạn đến với Pomoruby!", _layout("Đăng ký thành công", body))


def mail_password_changed(to: str, name: str) -> bool:
    body = f"""<p>Chào {escape(name)},</p><p>Mật khẩu tài khoản Pomoruby của bạn vừa được thay đổi.</p>
      <p style="color:#888;font-size:13px">Nếu không phải bạn thực hiện, hãy liên hệ quản trị viên ngay.</p>"""
    return send_mail(to, "[Pomoruby] Mật khẩu đã được thay đổi", _layout("Mật khẩu đã thay đổi", body))


def _assignment_block(title: str, content: str, due) -> str:
    return f"""<table style="width:100%;border-collapse:collapse;margin:10px 0">
      <tr><td style="padding:6px 0;color:#666;width:110px">Bài tập</td><td><b>{escape(title)}</b></td></tr>
      <tr><td style="padding:6px 0;color:#666">Hạn nộp</td><td><b>{due:%H:%M ngày %d/%m/%Y}</b></td></tr>
      <tr><td style="padding:6px 0;color:#666;vertical-align:top">Nội dung</td><td>{escape(content) or '(không có)'}</td></tr>
    </table>"""


def mail_assignment_created(to: str, name: str, title: str, content: str, due, left_text: str) -> bool:
    body = f"""<p>Chào {escape(name)},</p><p>Bạn vừa thêm một bài tập mới (<b>{left_text}</b>):</p>
      {_assignment_block(title, content, due)}
      <p>Pomoruby sẽ nhắc bạn qua email <b>trước hạn 3 ngày</b>, <b>trước hạn 24 giờ</b> và <b>đúng giờ hạn nộp</b>.</p>"""
    return send_mail(to, f"[Pomoruby] Đã thêm bài tập: {title}", _layout("✅ Đã thêm bài tập", body))


def mail_reminder(to: str, name: str, title: str, content: str, due, left_text: str, kind: str) -> bool:
    """kind: '3d' | '1d' | 'due'"""
    if kind == "due":
        subject = f"[Pomoruby] ĐÃ ĐẾN HẠN: {title}"
        heading, intro = "⏰ Đã đến hạn nộp bài!", "Bài tập dưới đây <b style='color:#BA4949'>đã đến hạn nộp</b>. Nếu đã nộp, hãy đánh dấu “Đã xong” trên Pomoruby."
    elif kind == "1d":
        subject = f"[Pomoruby] Sắp hết hạn ({left_text}): {title}"
        heading, intro = "⚠️ Sắp hết hạn", f"Bài tập dưới đây sắp đến hạn – <b style='color:#BA4949'>{left_text}</b>."
    else:
        subject = f"[Pomoruby] Nhắc trước 3 ngày ({left_text}): {title}"
        heading, intro = "📌 Nhắc hạn bài tập", f"Bài tập dưới đây sẽ đến hạn – <b style='color:#BA4949'>{left_text}</b>."
    body = f"<p>Chào {escape(name)},</p><p>{intro}</p>{_assignment_block(title, content, due)}"
    return send_mail(to, subject, _layout(heading, body))
