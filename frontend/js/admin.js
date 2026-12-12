// Trang quản trị: tổng quan, người dùng, email & thông báo
const $ = id => document.getElementById(id);
let me = null, chart = null, searchTimer = null;

const fmtShort = iso => iso ? fmtDateTime(iso) : '—';
const kpi = (v, l) => `<div class="kpi"><div class="v">${v}</div><div class="l">${l}</div></div>`;

// ---------- Tổng quan ----------
async function loadOverview() {
  const o = await api('/admin/overview');
  $('kpis').innerHTML = [
    kpi(o.users, 'Người dùng'), kpi(o.active_users, 'Đang hoạt động'), kpi('+' + o.new_users_7d, 'Mới trong 7 ngày'),
    kpi(o.total_hours + ' giờ', 'Tổng thời gian học'), kpi(o.sessions_today, 'Phiên tập trung hôm nay'),
    kpi(o.assignments, 'Bài tập chưa xong'),
    kpi(`${o.mails_today}${o.mails_failed_today ? ` <span style="color:#b91c1c;font-size:16px">(${o.mails_failed_today} lỗi)</span>` : ''}`, 'Email gửi hôm nay'),
  ].join('');

  const a = await api('/admin/activity?days=14');
  if (typeof Chart !== 'undefined') {
    if (chart) chart.destroy();
    chart = new Chart($('activityChart'), {
      data: {
        labels: a.labels,
        datasets: [
          { type: 'bar', label: 'Giờ học', data: a.hours, backgroundColor: '#BA4949', borderRadius: 4, yAxisID: 'y' },
          { type: 'line', label: 'Người dùng mới', data: a.new_users, borderColor: '#397097', backgroundColor: '#397097', tension: .3, yAxisID: 'y1' },
        ],
      },
      options: {
        maintainAspectRatio: false,
        scales: {
          y: { beginAtZero: true, title: { display: true, text: 'Giờ học' } },
          y1: { beginAtZero: true, position: 'right', grid: { display: false }, ticks: { precision: 0 }, title: { display: true, text: 'Người mới' } },
        },
      },
    });
  }

  const top = await api('/admin/top');
  $('topList').innerHTML = top.length
    ? top.map((t, i) => `<li><span class="medal">${['🥇', '🥈', '🥉', '4', '5'][i]}</span><div><b>${esc(t.full_name)}</b><div class="muted">${esc(t.email)}</div></div><b>${t.hours} giờ</b></li>`).join('')
    : '<li class="muted">Chưa có dữ liệu.</li>';
}

// ---------- Người dùng ----------
async function loadUsers() {
  const list = await api('/admin/users?q=' + encodeURIComponent($('search').value.trim()));
  $('users').innerHTML = list.map(u => `
    <tr>
      <td>${u.id}</td>
      <td><a href="#" data-detail="${u.id}"><b>${esc(u.full_name)}</b></a>${u.email_verified ? '' : ' <span class="pill off" title="Chưa xác nhận email">chưa xác nhận</span>'}</td>
      <td>${esc(u.email)}</td>
      <td>${u.role === 'admin' ? '<span class="pill" style="background:#ede9fe;color:#5b21b6">Quản trị</span>' : 'Người dùng'}</td>
      <td>${u.total_hours} giờ</td>
      <td>${fmtShort(u.last_active)}</td>
      <td><span class="pill ${u.is_active ? 'on' : 'off'}">${u.is_active ? 'Hoạt động' : 'Đã khóa'}</span></td>
      <td style="text-align:right;white-space:nowrap">
        <button class="btn btn-light btn-sm" data-detail="${u.id}">Chi tiết</button>
        ${u.id === me.id ? '<span class="muted">(bạn)</span>' : `<button class="btn btn-sm ${u.is_active ? 'btn-light' : ''}" data-toggle="${u.id}">${u.is_active ? 'Khóa' : 'Mở khóa'}</button>`}
      </td>
    </tr>`).join('') || '<tr><td colspan="8" class="muted">Không tìm thấy tài khoản.</td></tr>';
  document.querySelectorAll('[data-detail]').forEach(b => (b.onclick = e => { e.preventDefault(); openDetail(+b.dataset.detail); }));
  document.querySelectorAll('[data-toggle]').forEach(b => (b.onclick = () => act(() => api(`/admin/users/${b.dataset.toggle}/toggle`, { method: 'PUT' }), 'Đã cập nhật trạng thái')));
}

async function act(fn, okMsg, closeModal = false) {
  try {
    const r = await fn();
    snack((r && r.message) || okMsg);
    if (closeModal) $('userModal').classList.add('hidden');
    loadUsers(); loadOverview();
    return r;
  } catch (e) { snack(e.message, true); }
}

async function openDetail(id) {
  const u = await api(`/admin/users/${id}`);
  $('mdName').textContent = u.full_name;
  $('mdEmail').textContent = `${u.email} · ${u.role === 'admin' ? 'Quản trị viên' : 'Người dùng'} · ${u.is_active ? 'Hoạt động' : 'Đã khóa'}`;
  $('mdKpis').innerHTML = [kpi(u.total_hours + ' giờ', 'Tổng giờ học'), kpi(u.sessions, 'Phiên tập trung'),
    kpi(`🔥 ${u.streak}`, 'Chuỗi ngày'), kpi(u.assignments_open, 'Bài tập chưa xong')].join('');
  $('mdInfo').innerHTML = `
    Danh hiệu: <b>${u.rank ? u.rank.icon + ' ' + u.rank.name : 'Chưa có'}</b><br>
    Mức tập trung: <b>${u.focus_level ? u.focus_level + '/5' : 'Chưa làm trắc nghiệm'}</b> (đã làm ${u.quiz_count} lần) ·
    Thời lượng: ${u.settings.focus_min}/${u.settings.short_break_min}/${u.settings.long_break_min} phút<br>
    Email: ${u.email_verified ? '✅ đã xác nhận' : '⚠️ chưa xác nhận'} · Tạo lúc: ${fmtShort(u.created_at)} · Hoạt động gần nhất: ${fmtShort(u.last_active)}`;
  const self = u.id === me.id;
  $('mdActions').innerHTML = self ? '<span class="muted">Đây là tài khoản của bạn.</span>' : `
    <button class="btn btn-light btn-sm" id="aReset">🔑 Đặt lại mật khẩu</button>
    <button class="btn btn-light btn-sm" id="aRole">${u.role === 'admin' ? '⬇ Chuyển thành Người dùng' : '⬆ Cấp quyền Quản trị'}</button>
    <button class="btn btn-light btn-sm" id="aToggle">${u.is_active ? '🔒 Khóa' : '🔓 Mở khóa'}</button>
    <button class="btn btn-sm" id="aDelete" style="background:#b91c1c">🗑 Xóa tài khoản</button>`;
  $('userModal').classList.remove('hidden');
  if (self) return;
  $('aReset').onclick = () => confirm(`Đặt mật khẩu tạm mới và gửi tới ${u.email}?`) && act(() => api(`/admin/users/${id}/reset-password`, { method: 'POST' }), 'Đã gửi mật khẩu tạm');
  $('aRole').onclick = () => {
    const role = u.role === 'admin' ? 'user' : 'admin';
    if (confirm(role === 'admin' ? `Cấp quyền quản trị cho ${u.full_name}?` : `Bỏ quyền quản trị của ${u.full_name}?`))
      act(() => api(`/admin/users/${id}/role`, { method: 'PUT', body: { role } }), 'Đã đổi vai trò', true);
  };
  $('aToggle').onclick = () => act(() => api(`/admin/users/${id}/toggle`, { method: 'PUT' }), 'Đã cập nhật', true);
  $('aDelete').onclick = () => {
    if (prompt(`Xóa vĩnh viễn tài khoản và toàn bộ dữ liệu của ${u.email}?\nGõ XOA để xác nhận:`) === 'XOA')
      act(() => api(`/admin/users/${id}`, { method: 'DELETE' }), 'Đã xóa', true);
  };
}

// ---------- Email ----------
async function loadMails() {
  const rows = await api('/admin/mails');
  $('mailRows').innerHTML = rows.map(m => `<tr><td style="white-space:nowrap">${fmtShort(m.created_at)}</td><td>${esc(m.to)}</td>
    <td>${esc(m.subject.replace('[Pomoruby] ', ''))}</td><td><span class="pill ${m.ok ? 'on' : 'off'}">${m.ok ? 'Đã gửi' : 'Lỗi'}</span></td></tr>`).join('')
    || '<tr><td colspan="4" class="muted">Chưa có email nào.</td></tr>';
}

// ---------- Khởi động ----------
(async () => {
  if (!requireLogin()) return;
  me = await api('/auth/me');
  if (!me) return;
  if (me.role !== 'admin') { location.href = 'app.html'; return; }
  Auth.setUser(me);
  $('userName').textContent = '🛡 ' + me.full_name;
  $('logout').onclick = () => Auth.logout();
  $('search').oninput = () => { clearTimeout(searchTimer); searchTimer = setTimeout(loadUsers, 300); };
  $('mdClose').onclick = () => $('userModal').classList.add('hidden');
  $('userModal').onclick = e => { if (e.target.id === 'userModal') $('userModal').classList.add('hidden'); };
  $('reloadMails').onclick = loadMails;
  $('runMail').onclick = async () => { const r = await api('/admin/run-reminders', { method: 'POST' }); snack(`Đã gửi ${r.sent} email nhắc`); setTimeout(loadMails, 800); };
  $('broadcastForm').onsubmit = async e => {
    e.preventDefault();
    const f = Object.fromEntries(new FormData(e.target));
    if (!f.subject.trim() || !f.message.trim()) return snack('Vui lòng nhập tiêu đề và nội dung', true);
    if (!confirm('Gửi thông báo này tới tất cả người dùng?')) return;
    try { const r = await api('/admin/broadcast', { method: 'POST', body: f }); snack(r.message); e.target.reset(); setTimeout(loadMails, 3000); }
    catch (err) { snack(err.message, true); }
  };

  const loaders = { overview: loadOverview, users: loadUsers, mails: loadMails };
  function route() {
    const name = loaders[(location.hash || '#overview').slice(1)] ? (location.hash || '#overview').slice(1) : 'overview';
    document.querySelectorAll('.page').forEach(p => p.classList.toggle('active', p.id === 'page-' + name));
    document.querySelectorAll('.tab[data-page]').forEach(t => t.classList.toggle('active', t.dataset.page === name));
    loaders[name]().catch(e => snack(e.message, true));
  }
  window.addEventListener('hashchange', route);
  route();
})();
