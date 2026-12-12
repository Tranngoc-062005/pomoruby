// Đồng hồ Pomodoro.
// Tính thời gian theo mốc Date.now() (không đếm số lần tick) để không bị lệch khi tab chạy nền.
// Hết giờ tập trung: âm báo + hộp thông báo góc phải dưới + thông báo hệ điều hành.
//   - Người dùng bấm thông báo → lưu phiên, chuyển sang giờ nghỉ.
//   - Chưa bấm → đồng hồ đếm "học thêm" (+mm:ss); phần này được cộng vào thống kê khi lưu.
const Timer = (() => {
  const MODES = {
    focus: { label: 'Tập trung', color: '#BA4949', key: 'focus_min', msg: 'Đến giờ tập trung rồi!' },
    short: { label: 'Nghỉ ngắn', color: '#38858A', key: 'short_break_min', msg: 'Nghỉ ngơi một chút nhé!' },
    long: { label: 'Nghỉ dài', color: '#397097', key: 'long_break_min', msg: 'Nghỉ dài – thư giãn thật thoải mái!' },
  };
  const STORE = 'pomoruby_timer';
  const $ = id => document.getElementById(id);

  let s = {
    mode: 'focus', status: 'idle', // idle | running | paused | overtime | break_done
    endAt: 0, remaining: 0, plannedMin: 0, overStart: 0, count: 1,
    durations: { focus: 25, short: 5, long: 15 },
  };
  let volume = 0.7, audioCtx = null, saveTimer = null, onModeChange = () => {};

  // ---------- Âm thanh (tạo bằng Web Audio, không cần tệp) ----------
  function beep(times = 3) {
    try {
      audioCtx = audioCtx || new (window.AudioContext || window.webkitAudioContext)();
      if (audioCtx.state === 'suspended') audioCtx.resume();
      for (let i = 0; i < times; i++) {
        const t = audioCtx.currentTime + i * 0.45;
        const osc = audioCtx.createOscillator(), gain = audioCtx.createGain();
        osc.type = 'sine'; osc.frequency.value = i % 2 ? 660 : 880;
        gain.gain.setValueAtTime(0.0001, t);
        gain.gain.exponentialRampToValueAtTime(Math.max(volume, 0.0002), t + 0.02);
        gain.gain.exponentialRampToValueAtTime(0.0001, t + 0.35);
        osc.connect(gain).connect(audioCtx.destination);
        osc.start(t); osc.stop(t + 0.4);
      }
    } catch (e) { /* trình duyệt không hỗ trợ âm thanh */ }
  }

  // ---------- Thông báo ----------
  function askNotifyPermission() {
    if ('Notification' in window && Notification.permission === 'default') Notification.requestPermission();
  }
  function osNotify(title, body) {
    if (!('Notification' in window) || Notification.permission !== 'granted') return;
    const n = new Notification(title, { body, icon: 'assets/logo.png', requireInteraction: true, tag: 'pomoruby' });
    n.onclick = () => { window.focus(); n.close(); onNoticeClick(); };
  }
  function showNotice(title, body) {
    $('noticeTitle').textContent = title;
    $('noticeBody').textContent = body;
    $('noticeExtra').textContent = '';
    $('notice').style.borderLeftColor = MODES[s.mode].color;
    $('notice').classList.remove('hidden');
  }
  function hideNotice() { $('notice').classList.add('hidden'); }

  // ---------- Trạng thái ----------
  const now = () => Date.now();
  const durSec = () => s.durations[s.mode] * 60;
  const fmt = sec => { sec = Math.max(0, Math.round(sec)); return `${pad(Math.floor(sec / 60))}:${pad(sec % 60)}`; };
  function persist() { localStorage.setItem(STORE, JSON.stringify(s)); }

  function start() {
    askNotifyPermission();
    beep(0); // "mở khóa" âm thanh nhờ thao tác của người dùng
    if (s.status === 'idle' || s.status === 'break_done') {
      s.remaining = durSec();
      s.plannedMin = s.durations[s.mode];
    }
    s.endAt = now() + s.remaining * 1000;
    s.status = 'running';
    hideNotice();
    persist(); render();
  }
  function pause() {
    s.remaining = (s.endAt - now()) / 1000;
    s.status = 'paused';
    persist(); render();
  }
  function elapsedFocusSec() {
    if (s.status === 'running') return s.plannedMin * 60 - (s.endAt - now()) / 1000;
    if (s.status === 'paused') return s.plannedMin * 60 - s.remaining;
    return 0;
  }
  async function reset() {
    // Đặt lại giữa chừng: phiên tập trung đã học ≥ 1 phút vẫn được lưu
    const el = s.mode === 'focus' ? elapsedFocusSec() : 0;
    if (el >= 60) await saveSession(Math.round(el), 0);
    s.status = 'idle'; hideNotice();
    persist(); render();
  }
  function switchMode(mode, auto = false) {
    if (!auto && s.mode === 'focus' && (s.status === 'running' || s.status === 'paused')) {
      if (!confirm('Đồng hồ đang chạy. Chuyển chế độ sẽ dừng phiên hiện tại (phần đã học ≥ 1 phút vẫn được lưu). Tiếp tục?')) return;
      reset();
    }
    s.mode = mode; s.status = 'idle';
    persist(); render(); onModeChange(mode);
  }

  async function saveSession(actualSec, extraSec) {
    try {
      await api('/sessions', { method: 'POST', body: { mode: 'focus', planned_min: s.plannedMin || s.durations.focus, actual_sec: actualSec, extra_sec: extraSec } });
      loadToday();
    } catch (e) { snack('Không lưu được phiên: ' + e.message, true); }
  }

  // Hết giờ
  function finish() {
    beep(4);
    if (s.mode === 'focus') {
      s.status = 'overtime';
      s.overStart = s.endAt;
      showNotice('⏰ Hết giờ tập trung!', 'Bấm vào đây để bắt đầu giờ nghỉ. Nếu chưa bấm, thời gian vẫn được tính là học thêm.');
      osNotify('⏰ Hết giờ tập trung!', 'Bấm để bắt đầu giờ nghỉ – Pomoruby');
    } else {
      s.status = 'break_done';
      showNotice('☕ Hết giờ nghỉ!', 'Bấm vào đây để bắt đầu phiên tập trung tiếp theo.');
      osNotify('☕ Hết giờ nghỉ!', 'Bấm để bắt đầu phiên tập trung – Pomoruby');
    }
    persist(); render();
  }

  // Người dùng bấm thông báo / nút "Kết thúc & nghỉ"
  async function onNoticeClick() {
    hideNotice();
    if (s.status === 'overtime') {
      const extra = Math.round((now() - s.overStart) / 1000);
      const planned = s.plannedMin * 60;
      s.status = 'idle';
      await saveSession(planned + extra, extra);
      s.count += 1;
      const next = (s.count - 1) % 4 === 0 ? 'long' : 'short'; // nghỉ dài sau mỗi 4 phiên
      switchMode(next, true);
      start();
    } else if (s.status === 'break_done') {
      switchMode('focus', true);
      start();
    }
  }

  function skip() {
    if (s.status === 'overtime') return onNoticeClick();
    if (s.mode === 'focus') {
      if (s.status !== 'idle' && !confirm('Bỏ qua phiên này? Phần đã học ≥ 1 phút vẫn được lưu.')) return;
      reset().then(() => { s.count += 1; switchMode((s.count - 1) % 4 === 0 ? 'long' : 'short', true); });
    } else {
      hideNotice();
      switchMode('focus', true);
    }
  }

  function setDuration(min) {
    min = Math.min(120, Math.max(1, Math.round(+min || 1)));
    s.durations[s.mode] = min;
    persist(); render();
    clearTimeout(saveTimer);
    saveTimer = setTimeout(async () => {
      try { Auth.setUser(await api('/settings', { method: 'PUT', body: { [MODES[s.mode].key]: min } })); } catch (e) {}
    }, 600);
  }

  // ---------- Vẽ giao diện ----------
  function render() {
    const m = MODES[s.mode];
    let text;
    if (s.status === 'running') text = fmt((s.endAt - now()) / 1000);
    else if (s.status === 'paused') text = fmt(s.remaining);
    else if (s.status === 'overtime') text = '+' + fmt((now() - s.overStart) / 1000);
    else if (s.status === 'break_done') text = '00:00';
    else text = fmt(durSec());

    $('time').textContent = text;
    $('time').classList.toggle('over', s.status === 'overtime');
    $('overLabel').textContent = s.status === 'overtime' ? '🔥 Đang học thêm – bấm “Kết thúc & nghỉ” khi bạn muốn nghỉ' : '';
    document.title = `${text} – ${s.status === 'overtime' ? 'Học thêm' : m.label} | Pomoruby`;

    document.querySelectorAll('.mode-tab').forEach(b => b.classList.toggle('active', b.dataset.mode === s.mode));
    const editable = s.status === 'idle' || s.status === 'break_done';
    $('adjustBox').style.visibility = editable ? 'visible' : 'hidden';
    if (document.activeElement !== $('minInput')) $('minInput').value = s.durations[s.mode];

    const btn = $('startBtn');
    btn.style.color = m.color;
    btn.classList.toggle('pressed', s.status === 'running');
    btn.classList.toggle('hidden', s.status === 'overtime');
    btn.textContent = s.status === 'running' ? 'TẠM DỪNG' : s.status === 'paused' ? 'TIẾP TỤC' : 'BẮT ĐẦU';
    $('finishBtn').classList.toggle('hidden', s.status !== 'overtime');
    $('sessionNo').textContent = '#' + s.count;
    $('sessionMsg').textContent = m.msg;

    if (s.status === 'overtime' && !$('notice').classList.contains('hidden')) {
      $('noticeExtra').textContent = 'Học thêm: +' + fmt((now() - s.overStart) / 1000);
    }
  }

  function tick() {
    if (s.status === 'running' && now() >= s.endAt) finish();
    render();
  }

  async function loadToday() {
    try {
      const st = await api('/stats?range=day');
      $('todayTotal').textContent = `${fmtMinutes(st.total_minutes)} · ${st.sessions} phiên`;
      const list = await api('/sessions/recent');
      const today = new Date().toDateString();
      const items = list.filter(x => new Date(x.ended_at).toDateString() === today && x.mode === 'focus');
      $('recentList').innerHTML = items.length
        ? items.map(x => `<li><span>🍅 ${new Date(x.ended_at).toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' })}${x.source === 'extension' ? ' · tiện ích' : ''}</span>
            <span>${Math.round(x.actual_sec / 60)} phút${x.extra_sec >= 60 ? ` (+${Math.round(x.extra_sec / 60)} học thêm)` : ''}</span></li>`).join('')
        : '<li class="muted">Chưa có phiên nào hôm nay – bắt đầu thôi!</li>';
    } catch (e) {}
  }

  function init(user, modeChangeCb) {
    onModeChange = modeChangeCb || onModeChange;
    const saved = JSON.parse(localStorage.getItem(STORE) || 'null');
    if (saved) s = { ...s, ...saved };
    s.durations = { focus: user.focus_min, short: user.short_break_min, long: user.long_break_min };
    volume = user.volume / 100;
    // Tải lại trang khi đang chạy mà đã quá giờ → coi như đã hết giờ (tính học thêm từ lúc hết giờ)
    if (s.status === 'running' && now() >= s.endAt) {
      if (s.mode === 'focus') { s.status = 'overtime'; s.overStart = s.endAt; showNotice('⏰ Hết giờ tập trung!', 'Bấm vào đây để bắt đầu giờ nghỉ.'); }
      else s.status = 'break_done';
    }

    document.querySelectorAll('.mode-tab').forEach(b => (b.onclick = () => switchMode(b.dataset.mode)));
    $('startBtn').onclick = () => (s.status === 'running' ? pause() : start());
    $('resetBtn').onclick = reset;
    $('skipBtn').onclick = skip;
    $('finishBtn').onclick = onNoticeClick;
    $('minus').onclick = () => setDuration(s.durations[s.mode] - 1);
    $('plus').onclick = () => setDuration(s.durations[s.mode] + 1);
    $('minInput').onchange = e => setDuration(e.target.value);
    $('notice').onclick = e => { if (e.target.id !== 'noticeClose') onNoticeClick(); };
    $('noticeClose').onclick = e => { e.stopPropagation(); hideNotice(); };

    // Đóng tab khi đang học thêm → vẫn lưu phiên
    window.addEventListener('pagehide', () => {
      if (s.status !== 'overtime') return;
      const extra = Math.round((now() - s.overStart) / 1000);
      const body = { token: Auth.token(), mode: 'focus', planned_min: s.plannedMin, actual_sec: s.plannedMin * 60 + extra, extra_sec: extra };
      navigator.sendBeacon(API + '/sessions/beacon', new Blob([JSON.stringify(body)], { type: 'application/json' }));
      s.status = 'idle'; persist();
    });

    setInterval(tick, 250);
    render(); loadToday(); onModeChange(s.mode);
  }

  return {
    init,
    get mode() { return s.mode; },
    color: m => MODES[m || s.mode].color,
    setVolume: v => (volume = v / 100),
    setDurations(d) { s.durations = { ...s.durations, ...d }; persist(); render(); },
    testSound: () => beep(2),
  };
})();
