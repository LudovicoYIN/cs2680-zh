// The two-slot example in §17.5. One tick emits one token per active request.
(() => {
  const heading = document.getElementById('section-5');
  if (!heading) return;
  const panel = document.createElement('section');
  panel.className = 'schedule-demo';
  panel.setAttribute('aria-label', '逐步调度实验');
  panel.innerHTML = `
    <strong>逐步调度实验</strong>
    <p>先走到时刻 2，再改变块数。每条请求入槽时一次预留全部所需块。</p>
    <label>物理块数 <select><option>4</option><option>5</option></select></label>
    <label><input type="checkbox" checked> 允许逐步补位</label>
    <table><thead><tr><th>时段</th><th>槽 0</th><th>槽 1</th><th>空块</th><th>排队</th></tr></thead><tbody></tbody></table>
    <p role="status"></p>
    <button type="button">上一步</button>
    <button type="button">下一步</button>
    <button type="button">回到起点</button>`;
  const [prev, next, reset] = panel.querySelectorAll('button');
  const pool = panel.querySelector('select');
  const continuous = panel.querySelector('input');
  const body = panel.querySelector('tbody');
  const status = panel.querySelector('[role=status]');
  let step = 0;

  function plan() {
    const jobs = [
      {id:'A', at:0, left:2, blocks:1},
      {id:'B', at:0, left:5, blocks:3},
      {id:'C', at:1, left:2, blocks:2}
    ];
    const slots = [null, null];
    const rows = [];
    while (jobs.length || slots.some(Boolean)) {
      const t = rows.length;
      let free = Number(pool.value) - slots.reduce((total, r) => total + (r?.blocks || 0), 0);
      const admit = continuous.checked || !slots.some(Boolean);
      if (admit) {
        for (const i of [0, 1]) {
          const job = jobs[0];
          if (!slots[i] && job && job.at <= t && free >= job.blocks) {
            slots[i] = jobs.shift();
            free -= job.blocks;
          }
        }
      }
      const waiting = jobs.filter(j => j.at <= t).map(j => j.id).join('、');
      let note = '每个在槽请求各生成一个词元。';
      if (waiting) {
        if (slots.every(Boolean)) note = '两个槽都在使用，C 等待。';
        else if (!admit) note = '整批模式要等 B 结束，空槽暂时不能补位。';
        else note = '槽 0 已空，但 C 需要两块，目前只有一块。';
      } else if (slots.some(r => r?.id === 'C' && r.left === 2)) {
        note = 'C 现在入槽，连续执行两步后完成。';
      }
      rows.push({values:[t+' → '+(t+1), ...slots.map(r => r?.id || '空'), free, waiting || '—'], note});
      slots.forEach((job, i) => {
        if (job && --job.left === 0) slots[i] = null;
      });
    }
    return rows;
  }

  function render() {
    const rows = plan();
    step = Math.min(step, rows.length - 1);
    body.replaceChildren();
    for (const {values} of rows.slice(0, step + 1)) {
      const row = body.insertRow();
      for (const v of values) row.insertCell().textContent = v;
    }
    prev.disabled = step === 0;
    next.disabled = step === rows.length - 1;
    status.textContent = '时刻 ' + step + '。' + rows[step].note +
      (next.disabled ? ' 全部请求于时刻 ' + rows.length + ' 完成。' : '');
  }
  prev.onclick = () => { step--; render(); };
  next.onclick = () => { step++; render(); };
  reset.onclick = () => { step = 0; render(); };
  pool.onchange = continuous.onchange = render;
  heading.parentElement.querySelector('#practice').before(panel);
  render();
})();
