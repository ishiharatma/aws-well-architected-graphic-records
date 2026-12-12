// トップページのベストプラクティス検索 (search-index.js の WA_INDEX を使用)
document.addEventListener('DOMContentLoaded', () => {
  const input = document.getElementById('bp-search');
  const list = document.getElementById('bp-search-results');
  if (!input || !list || typeof WA_INDEX === 'undefined') return;

  const norm = (s) => s.toLowerCase().normalize('NFKC');
  const render = (items) => {
    list.innerHTML = '';
    items.slice(0, 30).forEach((it) => {
      const li = document.createElement('li');
      const a = document.createElement('a');
      a.href = it.url;
      const id = document.createElement('span');
      id.className = 'sr-id';
      id.textContent = it.id;
      a.appendChild(id);
      a.appendChild(document.createTextNode(it.ja + ' / ' + it.en));
      li.appendChild(a);
      list.appendChild(li);
    });
  };
  input.addEventListener('input', () => {
    const terms = norm(input.value).split(/\s+/).filter(Boolean);
    if (!terms.length) { list.innerHTML = ''; return; }
    render(WA_INDEX.filter((it) => {
      const hay = norm(it.id + ' ' + it.ja + ' ' + it.en);
      return terms.every((t) => hay.includes(t));
    }));
  });
});
