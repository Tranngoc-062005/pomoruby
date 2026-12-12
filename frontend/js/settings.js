// Cài đặt: thời lượng, âm lượng, hình nền, đổi mật khẩu
const Settings = (() => {
  const $ = id => document.getElementById(id);
  const IMG_KEY = 'pomoruby_bg_img';

  // Áp dụng hình nền cho cả trang
  function applyBackground(key) {
    key = key || (Auth.user() || {}).background || 'mac-dinh';
    const b = document.body;
    b.style.backgroundImage = '';
    if (key === 'anh-rieng' && localStorage.getItem(IMG_KEY)) {
      b.style.backgroundImage = `url(${localStorage.getItem(IMG_KEY)})`;
    } else if (key.startsWith('#')) {
      b.style.backgroundColor = key;
    } else if (BACKGROUNDS[key] && BACKGROUNDS[key].css) {
      b.style.backgroundImage = BACKGROUNDS[key].css;
    } else {
      b.style.backgroundColor = Timer.color(); // mặc định: màu theo chế độ đồng hồ
    }
  }

  async function saveBg(key) {
    const u = await api('/settings', { method: 'PUT', body: { background: key } });
    Auth.setUser(u); applyBackground(key); drawSwatches();
  }

  function drawSwatches() {
    const cur = (Auth.user() || {}).background;
    const items = Object.entries(BACKGROUNDS).map(([k, v]) =>
      `<div><div class="swatch ${cur === k ? 'active' : ''}" data-bg="${k}" style="background:${v.css || 'linear-gradient(90deg,#BA4949 33%,#38858A 33% 66%,#397097 66%)'}"></div><div class="swatch-label">${v.name}</div></div>`);
    const img = localStorage.getItem(IMG_KEY);
    if (img) items.push(`<div><div class="swatch ${cur === 'anh-rieng' ? 'active' : ''}" data-bg="anh-rieng" style="background-image:url(${img})"></div><div class="swatch-label">Ảnh của bạn</div></div>`);
    $('swatches').innerHTML = items.join('');
    document.querySelectorAll('[data-bg]').forEach(el => (el.onclick = () => saveBg(el.dataset.bg)));
  }

  function fill() {
    const u = Auth.user();
    $('setFocus').value = u.focus_min;
    $('setShort').value = u.short_break_min;
    $('setLong').value = u.long_break_min;
    $('setVol').value = u.volume;
    $('volVal').textContent = u.volume;
    drawSwatches();
  }

  function init() {
    $('saveDur').onclick = async () => {
      try {
        const body = { focus_min: +$('setFocus').value, short_break_min: +$('setShort').value, long_break_min: +$('setLong').value };
        const u = await api('/settings', { method: 'PUT', body });
        Auth.setUser(u);
        Timer.setDurations({ focus: u.focus_min, short: u.short_break_min, long: u.long_break_min });
        snack('Đã lưu thời lượng');
      } catch (e) { snack(e.message, true); }
    };
    let volTimer;
    $('setVol').oninput = e => {
      $('volVal').textContent = e.target.value;
      Timer.setVolume(+e.target.value);
      clearTimeout(volTimer);
      volTimer = setTimeout(async () => Auth.setUser(await api('/settings', { method: 'PUT', body: { volume: +e.target.value } })), 400);
    };
    $('testSound').onclick = () => Timer.testSound();
    $('bgColor').onchange = e => saveBg(e.target.value);
    $('bgFile').onchange = e => {
      const file = e.target.files[0];
      if (!file) return;
      if (file.size > 3 * 1024 * 1024) return snack('Ảnh quá lớn (tối đa 3 MB)', true);
      const reader = new FileReader();
      reader.onload = () => {
        try { localStorage.setItem(IMG_KEY, reader.result); saveBg('anh-rieng'); }
        catch (err) { snack('Ảnh quá lớn để lưu trên trình duyệt', true); }
      };
      reader.readAsDataURL(file);
    };
    $('pwOtp').onclick = async () => {
      const b = $('pwOtp');
      b.disabled = true;
      try {
        const r = await api('/settings/password/otp', { method: 'POST' });
        snack(r.message);
        let left = 60;
        const t = setInterval(() => { b.textContent = left > 0 ? `Gửi lại (${left}s)` : '📧 Gửi mã OTP'; if (left-- <= 0) { clearInterval(t); b.disabled = false; } }, 1000);
      } catch (err) { snack(err.message, true); b.disabled = false; }
    };
    $('pwForm').onsubmit = async e => {
      e.preventDefault();
      const f = Object.fromEntries(new FormData(e.target));
      if (f.new_password.length < 6) return snack('Mật khẩu mới cần ít nhất 6 ký tự', true);
      if (f.new_password !== f.confirm) return snack('Nhập lại mật khẩu mới không khớp', true);
      if (!/^\d{6}$/.test(f.code)) return snack('Bấm “Gửi mã OTP” rồi nhập mã 6 số nhận được qua email', true);
      try {
        await api('/settings/password', { method: 'PUT', body: { old_password: f.old_password, new_password: f.new_password, code: f.code } });
        e.target.reset(); snack('Đổi mật khẩu thành công');
      } catch (err) { snack(err.message, true); }
    };
  }

  return { init, fill, applyBackground };
})();
