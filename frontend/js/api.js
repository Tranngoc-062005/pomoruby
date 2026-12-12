// Hàm dùng chung: gọi API, lưu token, thông báo nhỏ, định dạng thời gian
const API = '/api';

const Auth = {
  token: () => localStorage.getItem('pomoruby_token'),
  user: () => JSON.parse(localStorage.getItem('pomoruby_user') || 'null'),
  save(token, user) {
    localStorage.setItem('pomoruby_token', token);
    localStorage.setItem('pomoruby_user', JSON.stringify(user));
  },
  setUser(user) { localStorage.setItem('pomoruby_user', JSON.stringify(user)); },
  logout() {
    localStorage.removeItem('pomoruby_token');
    localStorage.removeItem('pomoruby_user');
    location.href = 'index.html';
  },
};

function errorMessage(data) {
  if (typeof data.detail === 'string') return data.detail;
  if (Array.isArray(data.detail)) return 'Dữ liệu chưa hợp lệ: ' + data.detail.map(d => (d.msg || '').replace('Value error, ', '')).join('; ');
  return 'Có lỗi xảy ra, vui lòng thử lại';
}

async function api(path, { method = 'GET', body } = {}) {
  const headers = { 'Content-Type': 'application/json' };
  const token = Auth.token();
  if (token) headers.Authorization = 'Bearer ' + token;
  let res;
  try {
    res = await fetch(API + path, { method, headers, body: body !== undefined ? JSON.stringify(body) : undefined });
  } catch (e) {
    throw new Error('Không kết nối được máy chủ');
  }
  if (res.status === 401 && token && !path.startsWith('/auth/')) { Auth.logout(); return; }
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) { const err = new Error(errorMessage(data)); err.status = res.status; throw err; }
  return data;
}

function requireLogin() {
  if (!Auth.token()) { location.href = 'index.html'; return false; }
  return true;
}

function snack(msg, isError = false) {
  let el = document.getElementById('snack');
  if (!el) { el = document.createElement('div'); el.id = 'snack'; document.body.appendChild(el); }
  el.textContent = msg;
  el.className = 'show' + (isError ? ' error' : '');
  clearTimeout(el._t);
  el._t = setTimeout(() => (el.className = ''), 2600);
}

function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

const pad = n => String(n).padStart(2, '0');
function fmtDateTime(iso) {
  const d = new Date(iso);
  return `${pad(d.getHours())}:${pad(d.getMinutes())} ${pad(d.getDate())}/${pad(d.getMonth() + 1)}/${d.getFullYear()}`;
}
function fmtDate(d) { return `${pad(d.getDate())}/${pad(d.getMonth() + 1)}/${d.getFullYear()}`; }
function isoDate(d) { return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`; }

// "còn 2 ngày 05:12:09" / "đã qua"
function countdownText(iso) {
  let ms = new Date(iso) - Date.now();
  if (ms <= 0) return { text: 'Đã qua hạn', past: true };
  const s = Math.floor(ms / 1000);
  const d = Math.floor(s / 86400), h = Math.floor((s % 86400) / 3600), m = Math.floor((s % 3600) / 60), sec = s % 60;
  return { text: `Còn ${d ? d + ' ngày ' : ''}${pad(h)}:${pad(m)}:${pad(sec)}`, past: false };
}

function fmtMinutes(min) {
  min = Math.round(min);
  const h = Math.floor(min / 60), m = min % 60;
  return h ? `${h} giờ ${m} phút` : `${m} phút`;
}

// Hình nền (dùng ở app và cài đặt)
const BACKGROUNDS = {
  'mac-dinh': { name: 'Theo chế độ', css: null },
  'hoang-hon': { name: 'Hoàng hôn', css: 'linear-gradient(135deg,#f6d365,#fda085)' },
  'dai-duong': { name: 'Đại dương', css: 'linear-gradient(135deg,#2193b0,#6dd5ed)' },
  'rung-xanh': { name: 'Rừng xanh', css: 'linear-gradient(135deg,#134e5e,#71b280)' },
  'dem-sao': { name: 'Đêm sao', css: 'linear-gradient(135deg,#0f2027,#203a43,#2c5364)' },
  'hong-dao': { name: 'Hồng đào', css: 'linear-gradient(135deg,#ff9a9e,#fad0c4)' },
  'oai-huong': { name: 'Oải hương', css: 'linear-gradient(135deg,#667eea,#764ba2)' },
};
