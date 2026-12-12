// Trang đăng nhập / đăng ký (xác nhận OTP) / quên mật khẩu
const $ = id => document.getElementById(id);
let mode = 'login';           // login | register
let pendingEmail = '';        // email đang chờ nhập OTP
let resendTimer = null;

if (Auth.token()) location.href = (Auth.user() || {}).role === 'admin' ? 'admin.html' : 'app.html';

const VIEWS = { auth: 'authForm', verify: 'verifyForm', forgot: 'forgotForm' };
function show(view, title, slogan) {
  Object.entries(VIEWS).forEach(([k, id]) => $(id).classList.toggle('hidden', k !== view));
  $('title').textContent = title;
  $('slogan').textContent = slogan || 'Cùng nhau tiến về phía trước';
}

function setMode(m) {
  mode = m;
  const reg = m === 'register';
  show('auth', reg ? 'Đăng ký' : 'Đăng nhập');
  $('nameBox').classList.toggle('hidden', !reg);
  $('forgot').classList.toggle('hidden', reg);
  $('demoBox').classList.toggle('hidden', reg);
  $('submitBtn').textContent = reg ? '✨ Tạo tài khoản' : '🔒 Đăng nhập';
  $('switchText').textContent = reg ? 'Đã có tài khoản?' : 'Chưa có tài khoản?';
  $('switchLink').textContent = reg ? 'Đăng nhập' : 'Đăng ký';
  $('password').autocomplete = reg ? 'new-password' : 'current-password';
  $('err').textContent = '';
}

// Đếm ngược nút "Gửi lại mã" (60 giây)
function startResendCountdown(link, seconds = 60) {
  clearInterval(resendTimer);
  let left = seconds;
  const tick = () => {
    link.textContent = left > 0 ? `Gửi lại mã (${left}s)` : 'Gửi lại mã';
    link.classList.toggle('disabled-link', left > 0);
    if (left-- <= 0) clearInterval(resendTimer);
  };
  tick();
  resendTimer = setInterval(tick, 1000);
}

function goVerify(email, msg) {
  pendingEmail = email;
  $('verifyEmail').textContent = email;
  $('verifyCode').value = '';
  $('verifyErr').textContent = '';
  show('verify', 'Xác nhận email', 'Nhập mã OTP để kích hoạt tài khoản');
  startResendCountdown($('resend'));
  if (msg) snack(msg);
  $('verifyCode').focus();
}

function afterLogin(data) {
  Auth.save(data.token, data.user);
  if (data.user.role === 'admin') { location.href = 'admin.html'; return; } // admin chỉ dùng trang quản trị
  location.href = data.user.focus_level ? 'app.html' : 'quiz.html'; // chưa làm trắc nghiệm → trang trắc nghiệm
}

// ----- Sự kiện chung -----
$('switchLink').onclick = e => { e.preventDefault(); setMode(mode === 'login' ? 'register' : 'login'); };
document.querySelectorAll('.toggle-pw').forEach(b => (b.onclick = () => {
  const p = b.previousElementSibling; p.type = p.type === 'password' ? 'text' : 'password';
}));
document.querySelectorAll('.back-login').forEach(a => (a.onclick = e => { e.preventDefault(); setMode('login'); }));
document.querySelectorAll('.otp-input').forEach(i => (i.oninput = () => (i.value = i.value.replace(/\D/g, '').slice(0, 6))));
document.querySelectorAll('[data-email]').forEach(b => (b.onclick = () => {
  $('email').value = b.dataset.email; $('password').value = b.dataset.pw; $('err').textContent = '';
}));

// ----- Đăng nhập / Đăng ký -----
$('authForm').onsubmit = async e => {
  e.preventDefault();
  const email = $('email').value.trim().toLowerCase(), password = $('password').value, full_name = $('fullName').value.trim();
  if (mode === 'register' && !full_name) return ($('err').textContent = 'Vui lòng nhập họ tên');
  if (!/^\S+@\S+\.\S+$/.test(email)) return ($('err').textContent = 'Email không hợp lệ');
  if (password.length < 6) return ($('err').textContent = 'Mật khẩu cần ít nhất 6 ký tự');

  $('submitBtn').disabled = true;
  try {
    if (mode === 'register') {
      const r = await api('/auth/register', { method: 'POST', body: { full_name, email, password } });
      goVerify(r.email, r.message);
    } else {
      afterLogin(await api('/auth/login', { method: 'POST', body: { email, password } }));
    }
  } catch (err) {
    if (err.status === 409) goVerify(email, err.message); // tài khoản chưa xác nhận email
    else $('err').textContent = err.message;
  } finally {
    $('submitBtn').disabled = false;
  }
};

// ----- Xác nhận OTP -----
$('verifyForm').onsubmit = async e => {
  e.preventDefault();
  const code = $('verifyCode').value.trim();
  if (code.length !== 6) return ($('verifyErr').textContent = 'Mã OTP gồm 6 chữ số');
  try { afterLogin(await api('/auth/verify', { method: 'POST', body: { email: pendingEmail, code } })); }
  catch (err) { $('verifyErr').textContent = err.message; }
};
$('resend').onclick = async e => {
  e.preventDefault();
  if ($('resend').classList.contains('disabled-link')) return;
  try { const r = await api('/auth/resend', { method: 'POST', body: { email: pendingEmail } }); snack(r.message); startResendCountdown($('resend')); }
  catch (err) { $('verifyErr').textContent = err.message; }
};

// ----- Quên mật khẩu -----
$('forgot').onclick = e => {
  e.preventDefault();
  $('fpEmail').value = $('email').value.trim();
  $('fpStep2').classList.add('hidden'); $('fpSubmit').classList.add('hidden'); $('fpErr').textContent = '';
  show('forgot', 'Quên mật khẩu', 'Nhận mã OTP qua email để đặt lại mật khẩu');
};
$('fpSend').onclick = async () => {
  const email = $('fpEmail').value.trim().toLowerCase();
  if (!/^\S+@\S+\.\S+$/.test(email)) return ($('fpErr').textContent = 'Email không hợp lệ');
  $('fpSend').disabled = true;
  try {
    const r = await api('/auth/forgot', { method: 'POST', body: { email } });
    snack(r.message); $('fpErr').textContent = '';
    $('fpStep2').classList.remove('hidden'); $('fpSubmit').classList.remove('hidden'); $('fpCode').focus();
    let left = 60; const t = setInterval(() => { $('fpSend').textContent = left > 0 ? `${left}s` : 'Gửi lại'; if (left-- <= 0) { clearInterval(t); $('fpSend').disabled = false; } }, 1000);
  } catch (err) { $('fpErr').textContent = err.message; $('fpSend').disabled = false; }
};
$('forgotForm').onsubmit = async e => {
  e.preventDefault();
  const email = $('fpEmail').value.trim().toLowerCase(), code = $('fpCode').value.trim();
  const p1 = $('fpPass').value, p2 = $('fpPass2').value;
  if (code.length !== 6) return ($('fpErr').textContent = 'Mã OTP gồm 6 chữ số');
  if (p1.length < 6) return ($('fpErr').textContent = 'Mật khẩu mới cần ít nhất 6 ký tự');
  if (p1 !== p2) return ($('fpErr').textContent = 'Nhập lại mật khẩu không khớp');
  try {
    const r = await api('/auth/reset', { method: 'POST', body: { email, code, new_password: p1 } });
    setMode('login'); $('email').value = email; $('password').value = ''; snack(r.message);
  } catch (err) { $('fpErr').textContent = err.message; }
};
