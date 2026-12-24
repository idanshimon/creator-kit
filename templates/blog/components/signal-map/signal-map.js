(() => {
  const map = document.querySelector('.signal-map');
  const buttons = new Map([...map.querySelectorAll('[data-hub]')].map(b => [b.dataset.hub, b]));
  const chart = map.querySelector('.signal-hubs');
  const edges = [...chart.querySelectorAll('path')].map(path => ({path, pair:path.dataset.pair.split(' ')}));
  const label = slug => buttons.get(slug).firstChild.textContent.trim();
  const preview = map.querySelector('.signal-preview');
  let selected = '', hovered = null, focused = null;

  function draw() {
    const box = chart.getBoundingClientRect();
    const points = new Map();
    for (const [slug, button] of buttons) {
      if (!slug) continue;
      const r = button.getBoundingClientRect();
      points.set(slug, {x:r.right-box.left, y:r.top+r.height/2-box.top});
    }
    for (const {path, pair:[a,b]} of edges) {
      const start = points.get(a), end = points.get(b);
      const reach = Math.min((box.width-start.x)*1.25, 16+Math.abs(end.y-start.y)*0.7);
      path.setAttribute('d', `M${start.x} ${start.y} C${start.x+reach} ${start.y},${end.x+reach} ${end.y},${end.x} ${end.y}`);
    }
  }
  function paint() {
    const slug = hovered ?? focused ?? selected;
    const neighbors = [];
    for (const {path,pair} of edges) {
      const active = pair.includes(slug);
      path.classList.toggle('traced', active);
      if (active) neighbors.push(`${label(pair.find(s => s !== slug))} (${path.dataset.shared})`);
    }
    const text = slug ? `${label(slug)} · ${neighbors.length ? 'Shared with '+neighbors.join(', ') : 'No shared articles'}`
                      : 'Hover or focus a desk to trace its shared articles.';
    if (preview.textContent !== text) preview.textContent = text;
  }
  for (const [slug, button] of buttons) {
    button.addEventListener('pointerenter', e => { if (e.pointerType !== 'touch') { hovered = slug; paint(); } });
    button.addEventListener('pointerleave', () => { hovered = null; paint(); });
    button.addEventListener('focus', () => { focused = slug; hovered = null; paint(); });
    button.addEventListener('blur', () => { focused = null; paint(); });
    button.addEventListener('click', () => selectBlogDesk(slug || null));
  }
  document.addEventListener('blog:desk', ({detail}) => {
    selected = detail.slug ?? '';
    for (const [slug, button] of buttons) button.setAttribute('aria-pressed', String(slug === selected));
    paint();
  });
  map.hidden = false;
  draw(); paint();
  new ResizeObserver(draw).observe(chart);
})();
