// Trang quản trị
const $ = id => document.getElementById(id);

async function loadOverview() {
  const o = await api('/admin/overview');
  const cards = [
    [o.users, 'Người dùng'], [o.active_users, 'Đang hoạt động'], [o.sessions, 'Phiên tập trung'],
    [o.total_hours + ' giờ', 'Tổng thời gian học'], [o.assignments, 'Bài tập được nhắc'],
  ];
  $('overview').innerHTML = cards.map(([v, l]) => `<div class="kpi" style="background:#fff"><div class="v">${v}</div><div class="l">${l}</div></div>`).join('');
}

async function loadUsers() {
  const me = Auth.user();
  const list = await api('/admin/users');
  $('users').innerHTML = list.map(u => `
    <tr>
      <td>${u.id}</td><td>${esc(u.full_name)}</td><td>${esc(u.email)}</td>
      <td>${u.role === 'admin' ? 'Quản trị viên' : 'Người dùng'}</td>
      <td>${u.focus_level ? u.focus_level + '/5' : '—'}</td>
      <td>${u.total_hours}</td>
      <td>${new Date(u.created_at).toLocaleDateString('vi-VN')}</td>
      <td><span class="pill ${u.is_active ? 'on' : 'off'}">${u.is_active ? 'Hoạt động' : 'Đã khóa'}</span></td>
      <td>${u.id === me.id ? '' : `<button class="btn btn-sm ${u.is_active ? 'btn-light' : ''}" data-toggle="${u.id}">${u.is_active ? 'Khóa' : 'Mở khóa'}</button>`}</td>
    </tr>`).join('');
  document.querySelectorAll('[data-toggle]').forEach(b => (b.onclick = async () => {
    try { await api(`/admin/users/${b.dataset.toggle}/toggle`, { method: 'PUT' }); snack('Đã cập nhật'); loadUsers(); loadOverview(); }
    catch (e) { snack(e.message, true); }
  }));
}

(async () => {
  if (!requireLogin()) return;
  const me = await api('/auth/me');
  if (!me) return;
  if (me.role !== 'admin') { location.href = 'app.html'; return; }
  Auth.setUser(me);
  $('userName').textContent = '🛡 ' + me.full_name;
  $('logout').onclick = () => Auth.logout();
  $('runMail').onclick = async () => {
    const r = await api('/admin/run-reminders', { method: 'POST' });
    snack(`Đã gửi ${r.sent} email nhắc`);
  };
  loadOverview(); loadUsers();
})();
