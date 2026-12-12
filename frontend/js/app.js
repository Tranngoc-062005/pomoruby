// Khởi động trang chính: kiểm tra đăng nhập, chuyển tab theo #hash
(async () => {
  if (!requireLogin()) return;
  let user;
  try { user = await api('/auth/me'); } catch (e) { return Auth.logout(); }
  if (!user) return;
  Auth.setUser(user);
  if (user.role === 'admin') { location.href = 'admin.html'; return; } // admin không dùng chức năng người dùng
  if (!user.focus_level) { location.href = 'quiz.html'; return; } // chưa làm trắc nghiệm

  document.getElementById('userName').textContent = '👋 ' + user.full_name;
  document.getElementById('logout').onclick = () => {
    localStorage.removeItem('pomoruby_timer');
    Auth.logout();
  };

  Settings.init();
  Stats.init();
  Schedule.init();
  Timer.init(user, () => Settings.applyBackground());

  const loaders = { stats: Stats.load, schedule: Schedule.load, settings: Settings.fill, timer: () => {} };

  function route() {
    const page = (location.hash || '#timer').slice(1);
    const name = loaders[page] ? page : 'timer';
    document.querySelectorAll('.page').forEach(p => p.classList.toggle('active', p.id === 'page-' + name));
    document.querySelectorAll('.tab[data-page]').forEach(t => t.classList.toggle('active', t.dataset.page === name));
    loaders[name]();
  }
  window.addEventListener('hashchange', route);
  route();
  Settings.applyBackground();
})();
