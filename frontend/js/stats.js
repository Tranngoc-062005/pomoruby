// Thống kê thời gian học: biểu đồ theo ngày/tuần/tháng/năm + chuỗi ngày và danh hiệu
const Stats = (() => {
  const $ = id => document.getElementById(id);
  let range = 'week', offset = 0, chart = null;

  async function loadChart() {
    const d = await api(`/stats?range=${range}&offset=${offset}`);
    $('rangeTitle').textContent = d.title;
    $('kTotal').textContent = fmtMinutes(d.total_minutes);
    $('kSessions').textContent = d.sessions;
    $('kExtra').textContent = fmtMinutes(d.extra_minutes);
    $('nextRange').disabled = offset >= 0;

    const useHours = range === 'year';
    const values = d.minutes.map(v => (useHours ? +(v / 60).toFixed(1) : v));
    const cfg = {
      type: 'bar',
      data: { labels: d.labels, datasets: [{ label: useHours ? 'Giờ' : 'Phút', data: values, backgroundColor: '#BA4949', borderRadius: 4 }] },
      options: {
        maintainAspectRatio: false,
        plugins: { legend: { display: false }, tooltip: { callbacks: { label: c => ` ${c.raw} ${useHours ? 'giờ' : 'phút'}` } } },
        scales: { y: { beginAtZero: true, title: { display: true, text: useHours ? 'Giờ' : 'Phút' } }, x: { grid: { display: false } } },
      },
    };
    if (typeof Chart === 'undefined') return; // không tải được thư viện biểu đồ (mất mạng)
    if (chart) chart.destroy();
    chart = new Chart($('chart'), cfg);
  }

  async function loadStreak() {
    const s = await api('/stats/streak');
    $('streakNum').textContent = s.streak;
    $('rankNow').textContent = s.rank ? `${s.rank.icon} ${s.rank.name}` : 'Chưa có danh hiệu';
    let note = `Hôm nay: ${fmtMinutes(s.today_minutes)}${s.today_counted ? ' ✅ đã tính vào chuỗi' : ` (cần ${s.min_day_minutes} phút)`}`;
    if (s.next_rank) note += ` · Mục tiêu tiếp: ${s.next_rank.icon} ${s.next_rank.name} (${s.next_rank.days} ngày, mỗi ngày ≥ ${s.next_rank.hours} giờ)`;
    note += ` · Tổng: ${s.total_hours} giờ`;
    $('streakNote').textContent = note;
    const warn = s.streak > 0 && s.hours_before_lose !== null && s.hours_before_lose < 8;
    $('streakWarn').classList.toggle('hidden', !warn);
    if (warn) $('streakWarn').textContent = `⚠️ Còn ${s.hours_before_lose} giờ nữa sẽ mất chuỗi nếu bạn không học!`;
    const order = s.ranks.map(r => r.name);
    const gotIdx = s.rank ? order.indexOf(s.rank.name) : -1;
    $('rankList').innerHTML = s.ranks.map((r, i) => `
      <li class="${i <= gotIdx ? 'got' : ''}"><span class="ic">${r.icon}</span>
      <div><b>${r.name}</b><div class="muted">${r.days} ngày liên tiếp${r.hours ? `, mỗi ngày ≥ ${r.hours} giờ` : ''}</div></div></li>`).join('');
  }

  function load() {
    loadChart().catch(e => snack(e.message, true));
    loadStreak().catch(e => snack(e.message, true));
  }

  function init() {
    document.querySelectorAll('#rangeSeg button').forEach(b => (b.onclick = () => {
      range = b.dataset.range; offset = 0;
      document.querySelectorAll('#rangeSeg button').forEach(x => x.classList.toggle('active', x === b));
      loadChart();
    }));
    $('prevRange').onclick = () => { offset--; loadChart(); };
    $('nextRange').onclick = () => { if (offset < 0) { offset++; loadChart(); } };
  }

  return { init, load };
})();
