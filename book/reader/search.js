(() => {
  const area = document.querySelector('.find');
  const input = area.querySelector('input');
  const results = area.querySelector('ol');
  const records = JSON.parse(document.getElementById('catalog').textContent);
  function search() {
    results.replaceChildren();
    const words = input.value.trim().toLowerCase().split(/\s+/);
    if (!words[0]) return;
    const hits = records.filter(([label, body]) =>
      words.every(w => (label + ' ' + body).toLowerCase().includes(w)));
    hits.sort((a, b) => Number(b[0].toLowerCase().includes(words[0])) -
                        Number(a[0].toLowerCase().includes(words[0])));
    for (const [label, body, href] of hits.slice(0,12)) {
      const li = document.createElement('li');
      const a = document.createElement('a');
      a.href = area.dataset.prefix + href;
      a.textContent = label;
      li.append(a);
      const i = body.toLowerCase().indexOf(words[0]);
      if (i >= 0) {
        const summary = document.createElement('small');
        summary.textContent = body.slice(Math.max(0,i-14),i+32);
        li.append(summary);
      }
      results.append(li);
    }
    if (!hits.length) results.textContent = '没有匹配的小节，试试更短的关键词。';
  }
  function clear() { input.value=''; search(); }
  input.oninput = search;
  input.onkeydown = e => { if (e.key === 'Escape') clear(); };
  results.onclick = clear;
  document.addEventListener('click', e => { if (!area.contains(e.target)) clear(); });
})();
