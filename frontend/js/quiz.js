// Trang trắc nghiệm 10 câu → gợi ý thời lượng
const $ = id => document.getElementById(id);
let answers = [];
let result = null;

async function loadQuiz() {
  if (!requireLogin()) return;
  if ((Auth.user() || {}).role === 'admin') { location.href = 'admin.html'; return; }
  const data = await api('/quiz/questions');
  answers = new Array(data.questions.length).fill(0);
  $('questions').innerHTML = data.questions.map((q, i) => `
    <div class="q">
      <div class="qt">${i + 1}. ${esc(q)}</div>
      <div class="opts">
        ${data.options.map((o, j) => `<div class="opt" data-q="${i}" data-v="${j + 1}">${esc(o)}</div>`).join('')}
      </div>
    </div>`).join('');

  document.querySelectorAll('.opt').forEach(el => el.onclick = () => {
    const q = +el.dataset.q;
    answers[q] = +el.dataset.v;
    document.querySelectorAll(`.opt[data-q="${q}"]`).forEach(o => o.classList.toggle('sel', o === el));
    const done = answers.filter(Boolean).length;
    $('count').textContent = `${done}/${answers.length}`;
    $('bar').style.width = (done / answers.length * 100) + '%';
    $('submit').disabled = done < answers.length;
  });
}

$('submit').onclick = async () => {
  if (answers.some(a => !a)) return ($('err').textContent = 'Vui lòng trả lời đủ 10 câu');
  try {
    result = await api('/quiz/submit', { method: 'POST', body: { answers } });
    $('quizCard').classList.add('hidden');
    $('resultCard').classList.remove('hidden');
    $('lvl').textContent = result.level;
    $('lvlName').textContent = result.level_name;
    $('advice').textContent = result.advice;
    $('sFocus').textContent = result.focus_min;
    $('sShort').textContent = result.short_break_min;
    $('sLong').textContent = result.long_break_min;
    $('dots').innerHTML = [1, 2, 3, 4, 5].map(i => `<span class="${i <= result.level ? 'on' : ''}"></span>`).join('');
    window.scrollTo(0, 0);
  } catch (e) { $('err').textContent = e.message; }
};

$('apply').onclick = async () => {
  const user = await api('/quiz/apply', {
    method: 'POST',
    body: { focus_min: result.focus_min, short_break_min: result.short_break_min, long_break_min: result.long_break_min },
  });
  Auth.setUser(user);
  location.href = 'app.html';
};
$('keep').onclick = () => (location.href = 'app.html');
$('skip').onclick = e => {
  // Người dùng mới bắt buộc làm trắc nghiệm; người làm lại thì được bỏ qua
  const u = Auth.user();
  if (!u || !u.focus_level) { e.preventDefault(); snack('Bạn cần hoàn thành trắc nghiệm lần đầu'); }
};

loadQuiz().catch(e => ($('err').textContent = e.message));
