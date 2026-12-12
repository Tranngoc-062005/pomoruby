// Thời gian biểu: thời khóa biểu tuần, ghi chú tuần, đếm ngược ngày thi, nhắc bài tập
const Schedule = (() => {
  const $ = id => document.getElementById(id);
  const DAYS = ['Thứ 2', 'Thứ 3', 'Thứ 4', 'Thứ 5', 'Thứ 6', 'Thứ 7', 'Chủ nhật'];
  const PERIODS = [['sang', 'Sáng'], ['chieu', 'Chiều'], ['toi', 'Tối']];
  let weekOffset = 0, entries = [], editingId = null;

  function monday(offset = weekOffset) {
    const d = new Date(); d.setHours(0, 0, 0, 0);
    d.setDate(d.getDate() - ((d.getDay() + 6) % 7) + offset * 7);
    return d;
  }

  // ----- Thời khóa biểu -----
  // Lịch cố định lặp lại hằng tuần; mỗi tuần có thể đánh dấu riêng nghỉ / online / ghi chú (tuần sau tự về bình thường)
  async function loadTimetable() {
    entries = await api(`/timetable?week=${isoDate(monday())}`);
    drawTable();
  }

  function weekLabel() {
    const mon = monday(), end = new Date(mon); end.setDate(end.getDate() + 6);
    return `tuần ${fmtDate(mon)} – ${fmtDate(end)}`;
  }

  function classCard(e) {
    const cls = e.week_status === 'nghi' ? 'off' : e.week_status === 'online' ? 'online' : '';
    const tag = e.week_status === 'nghi' ? '<span class="tag">🚫 Nghỉ tuần này</span>'
      : e.week_status === 'online' ? '<span class="tag">💻 Online tuần này</span>' : '';
    return `<div class="cls ${cls}" data-id="${e.id}">${tag}<b>${esc(e.subject)}</b>
      ${e.code ? esc(e.code) + '<br>' : ''}${esc(e.lesson_range)} · ${esc(e.time_range)}<br>
      Phòng: ${esc(e.room)}${e.teacher ? '<br>GV: ' + esc(e.teacher) : ''}
      ${e.week_note ? `<div class="wnote">📝 ${esc(e.week_note)}</div>` : ''}</div>`;
  }

  function drawTable() {
    const mon = monday();
    $('weekTitle').textContent = `📅 Tuần ${weekLabel().slice(5)}`;
    const todayStr = new Date().toDateString();
    const dates = DAYS.map((_, i) => { const d = new Date(mon); d.setDate(d.getDate() + i); return d; });

    let html = '<tr><th style="width:70px">Ca học</th>' + dates.map((d, i) =>
      `<th class="${d.toDateString() === todayStr ? 'today' : ''}">${DAYS[i]}<span class="d">${fmtDate(d)}</span></th>`).join('') + '</tr>';
    for (const [key, label] of PERIODS) {
      html += `<tr><td class="period">${label}</td>`;
      dates.forEach((d, i) => {
        const items = entries.filter(e => e.weekday === i && e.period === key);
        html += `<td class="${d.toDateString() === todayStr ? 'today' : ''}">` + items.map(classCard).join('') +
          `<button class="cell-add" data-day="${i}" data-period="${key}" title="Thêm buổi học">+</button></td>`;
      });
      html += '</tr>';
    }
    $('ttTable').innerHTML = html;
    document.querySelectorAll('.cls').forEach(el => (el.onclick = () => openModal(entries.find(e => e.id === +el.dataset.id))));
    document.querySelectorAll('.cell-add').forEach(b => (b.onclick = () => openModal(null, +b.dataset.day, b.dataset.period)));
  }

  // Tách "07:00–09:30" và "Tiết 1-3" để điền vào ô nhập
  function splitTime(t) { const m = /^(\d{2}:\d{2})[–-](\d{2}:\d{2})$/.exec(t || ''); return m ? [m[1], m[2]] : ['', '']; }
  function splitLesson(l) { const m = /^Tiết (\d+)-(\d+)$/.exec(l || ''); return m ? [m[1], m[2]] : ['', '']; }
  function periodOf(time) { const h = +time.split(':')[0]; return h < 12 ? 'sang' : h < 18 ? 'chieu' : 'toi'; }

  function openModal(entry, day = 0, period = 'sang') {
    const f = $('classForm');
    f.reset();
    $('classErr').textContent = '';
    editingId = entry ? entry.id : null;
    $('classModalTitle').textContent = entry ? entry.subject : 'Thêm buổi học';
    $('classDelete').classList.toggle('hidden', !entry);
    $('weekBox').classList.toggle('hidden', !entry);
    $('weekBoxLabel').textContent = weekLabel();
    const e = entry || { weekday: day, period };
    f.subject.value = e.subject || '';
    f.weekday.value = e.weekday;
    f.period.value = e.period;
    [f.time_start.value, f.time_end.value] = splitTime(e.time_range);
    [f.lesson_from.value, f.lesson_to.value] = splitLesson(e.lesson_range);
    f.room.value = e.room || '';
    f.code.value = e.code || '';
    f.teacher.value = e.teacher || '';
    if (entry) {
      f.querySelector(`[name=week_status][value=${entry.week_status || 'normal'}]`).checked = true;
      f.week_note.value = entry.week_note || '';
    }
    $('classModal').classList.remove('hidden');
    (entry ? f.week_note : f.subject).focus();
  }
  const closeModal = () => $('classModal').classList.add('hidden');

  // Kiểm tra dữ liệu phía trình duyệt – trả về thông báo lỗi tiếng Việt hoặc null
  function validateClass(f) {
    if (!f.subject.value.trim()) return 'Vui lòng nhập tên môn';
    if (!f.time_start.value || !f.time_end.value) return 'Vui lòng chọn đủ giờ bắt đầu và giờ kết thúc';
    if (f.time_end.value <= f.time_start.value) return 'Giờ kết thúc phải sau giờ bắt đầu';
    const a = +f.lesson_from.value, b = +f.lesson_to.value;
    if (!a || !b) return 'Vui lòng nhập đủ tiết bắt đầu và tiết kết thúc';
    if (a < 1 || b > 15 || a > b) return 'Tiết học không hợp lệ (1–15, tiết bắt đầu ≤ tiết kết thúc)';
    if (!f.room.value.trim()) return 'Vui lòng nhập phòng học';
    return null;
  }

  async function saveClass(ev) {
    ev.preventDefault();
    const f = $('classForm');
    const err = validateClass(f);
    if (err) return ($('classErr').textContent = err);
    const body = {
      subject: f.subject.value.trim(), weekday: +f.weekday.value, period: f.period.value,
      time_range: `${f.time_start.value}–${f.time_end.value}`, lesson_range: `Tiết ${+f.lesson_from.value}-${+f.lesson_to.value}`,
      room: f.room.value.trim(), code: f.code.value.trim(), teacher: f.teacher.value.trim(),
    };
    try {
      const saved = editingId
        ? await api(`/timetable/${editingId}`, { method: 'PUT', body })
        : await api('/timetable', { method: 'POST', body });
      if (editingId) {
        const status = f.querySelector('[name=week_status]:checked').value;
        await api(`/timetable/${saved.id}/week/${isoDate(monday())}`, { method: 'PUT', body: { status, note: f.week_note.value } });
      }
      closeModal(); snack('Đã lưu buổi học'); loadTimetable();
    } catch (e) { $('classErr').textContent = e.message; }
  }

  async function deleteClass() {
    if (!confirm('Xóa buổi học này khỏi lịch cố định (mọi tuần)?\nNếu chỉ nghỉ tuần này, hãy chọn “🚫 Nghỉ” thay vì xóa.')) return;
    await api(`/timetable/${editingId}`, { method: 'DELETE' });
    closeModal(); snack('Đã xóa khỏi lịch'); loadTimetable();
  }

  // ----- Ghi chú tuần -----
  async function loadNote() {
    const n = await api(`/notes/${isoDate(monday())}`);
    $('weekNote').value = n.content;
    $('noteStatus').textContent = '';
  }
  async function saveNote() {
    await api(`/notes/${isoDate(monday())}`, { method: 'PUT', body: { content: $('weekNote').value } });
    $('noteStatus').textContent = '✓ Đã lưu ' + new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' });
  }

  // ----- Kỳ thi -----
  async function loadExams() {
    const list = await api('/exams');
    $('examList').innerHTML = list.length ? list.map(x => `
      <div class="item">
        <div class="row-between"><span class="t">${esc(x.subject)}</span>
          <button class="btn btn-ghost btn-sm" data-del-exam="${x.id}">Xóa</button></div>
        <div class="meta">🕘 ${fmtDateTime(x.exam_at)}${x.room ? ' · Phòng ' + esc(x.room) : ''}</div>
        <div class="countdown" data-due="${x.exam_at}"></div>
      </div>`).join('') : '<p class="muted">Chưa có kỳ thi nào.</p>';
    document.querySelectorAll('[data-del-exam]').forEach(b => (b.onclick = async () => {
      if (!confirm('Xóa kỳ thi này?')) return;
      await api(`/exams/${b.dataset.delExam}`, { method: 'DELETE' }); loadExams();
    }));
    updateCountdowns();
  }
  async function addExam(e) {
    e.preventDefault();
    const body = Object.fromEntries(new FormData(e.target));
    try { await api('/exams', { method: 'POST', body }); e.target.reset(); snack('Đã thêm kỳ thi'); loadExams(); }
    catch (err) { snack(err.message, true); }
  }

  // ----- Bài tập -----
  async function loadAssignments() {
    const list = await api('/assignments');
    $('asgList').innerHTML = list.length ? list.map(a => `
      <div class="item ${a.done ? 'done' : ''}">
        <div class="t">${esc(a.title)}</div>
        <div class="meta">⏳ Hạn: ${fmtDateTime(a.due_at)}</div>
        ${a.content ? `<div class="meta">${esc(a.content)}</div>` : ''}
        ${a.done ? '<div class="meta">✅ Đã hoàn thành</div>' : `<div class="countdown" data-due="${a.due_at}"></div>`}
        <div class="acts">
          <label class="muted"><input type="checkbox" data-done="${a.id}" ${a.done ? 'checked' : ''}> Đã xong</label>
          ${new Date(a.due_at) - new Date(a.created_at) <= 86400000
            ? '<span class="badge" title="Bài tạo khi còn dưới 24 giờ nên chỉ nhắc 1 lần">📧 3 ngày: không cần</span>'
            : `<span class="badge ${a.reminded_3d ? 'ok' : ''}">📧 3 ngày ${a.reminded_3d ? '✓ đã gửi' : ''}</span>`}
          <span class="badge ${a.reminded_1d ? 'ok' : ''}">📧 24 giờ ${a.reminded_1d ? '✓ đã gửi' : ''}</span>
          <span class="badge ${a.reminded_due ? 'ok' : ''}">📧 Đến hạn ${a.reminded_due ? '✓ đã gửi' : ''}</span>
          <button class="btn btn-ghost btn-sm" data-del-asg="${a.id}" style="margin-left:auto">Xóa</button>
        </div>
      </div>`).join('') : '<p class="muted">Chưa có bài tập nào.</p>';
    document.querySelectorAll('[data-done]').forEach(c => (c.onchange = async () => {
      await api(`/assignments/${c.dataset.done}`, { method: 'PUT', body: { done: c.checked } }); loadAssignments();
    }));
    document.querySelectorAll('[data-del-asg]').forEach(b => (b.onclick = async () => {
      if (!confirm('Xóa bài tập này?')) return;
      await api(`/assignments/${b.dataset.delAsg}`, { method: 'DELETE' }); loadAssignments();
    }));
    updateCountdowns();
  }
  async function addAssignment(e) {
    e.preventDefault();
    const body = Object.fromEntries(new FormData(e.target));
    if (new Date(body.due_at) <= new Date()) return snack('Hạn nộp phải ở tương lai', true);
    try {
      await api('/assignments', { method: 'POST', body }); e.target.reset(); snack('Đã thêm bài tập – mail xác nhận đã được gửi tới email của bạn'); loadAssignments();
      setTimeout(loadAssignments, 4000); // cập nhật dấu ✓ khi mail gửi xong
    }
    catch (err) { snack(err.message, true); }
  }

  function updateCountdowns() {
    document.querySelectorAll('.countdown[data-due]').forEach(el => {
      const c = countdownText(el.dataset.due);
      el.textContent = c.text;
      el.classList.toggle('past', c.past);
    });
  }

  function load() {
    Promise.all([loadTimetable(), loadNote(), loadExams(), loadAssignments()]).catch(e => snack(e.message, true));
  }

  function init() {
    $('weekPrev').onclick = () => { weekOffset--; loadTimetable(); loadNote(); };
    $('weekNext').onclick = () => { weekOffset++; loadTimetable(); loadNote(); };
    $('weekNow').onclick = () => { weekOffset = 0; loadTimetable(); loadNote(); };
    $('addClass').onclick = () => openModal(null, (new Date().getDay() + 6) % 7);
    $('classForm').onsubmit = saveClass;
    // Chọn giờ bắt đầu → tự gợi ý ca học
    $('classForm').time_start.onchange = e => { if (e.target.value) $('classForm').period.value = periodOf(e.target.value); };
    $('classCancel').onclick = closeModal;
    $('classDelete').onclick = deleteClass;
    $('classModal').onclick = e => { if (e.target.id === 'classModal') closeModal(); };
    $('saveNote').onclick = () => saveNote().catch(e => snack(e.message, true));
    $('weekNote').onblur = () => saveNote().catch(() => {});
    $('examForm').onsubmit = addExam;
    $('asgForm').onsubmit = addAssignment;
    setInterval(updateCountdowns, 1000);
  }

  return { init, load };
})();
