(() => {
  const D = JSON.parse(document.getElementById('lens-data').textContent);
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
  const root = document.documentElement, last = D.periods.length - 1, back = D.compare.periods;
  const rec = new URLSearchParams(location.search).get('render') === '1';
  const M = Object.fromEntries(D.metrics.map(m => [m.id, m])), item = id => D.items.find(i => i.id === id);
  const S = {id: D.focus, at: last, y: D.map.y[0], show: D.map.size, fit: 'all', vs: [], sort: D.score.metric, dir: -1};
  const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
  const minus = (v, d) => (v < 0 && +v.toFixed(d) !== 0 ? '−' : '') + Math.abs(v).toFixed(d);
  const fmt = (id, v, d = M[id].decimals) => v == null ? '—' : minus(v, d).replace(/^(−?)/, '$1' + M[id].prefix) + M[id].suffix;
  const val = (i, id, at = S.at) => i.values[id][at];
  const band = v => v == null ? {label: 'Not scored', tone: 'none'} : D.score.bands.find(b => b.min == null || v >= b.min);
  const fits = (id, at = S.at) => S.fit === 'all' || D.fits[S.fit][at].includes(id);
  const rivals = () => S.vs.map(item);
  let timer = null, spots = new Map();

  // The address holds the exact view, so a copied link reopens it.
  function save() {
    if (rec) return;
    const q = new URLSearchParams({item: S.id});
    if (S.at !== last) q.set('at', D.periods[S.at]);
    if (S.y !== D.map.y[0]) q.set('y', S.y);
    if (S.show !== D.map.size) q.set('show', S.show);
    if (S.fit !== 'all') q.set('fit', S.fit);
    if (S.vs.length) q.set('vs', S.vs.join(','));
    history.replaceState(null, '', location.pathname + location.search + '#' + q);
  }
  function load() {
    const q = new URLSearchParams(location.hash.slice(1)), at = D.periods.indexOf(q.get('at'));
    S.id = item(q.get('item')) ? q.get('item') : D.focus;
    S.at = at < 0 ? last : at;
    S.y = D.map.y.includes(q.get('y')) ? q.get('y') : D.map.y[0];
    S.show = M[q.get('show')] ? q.get('show') : D.map.size;
    S.fit = Object.hasOwn(D.fits, q.get('fit') || '') ? q.get('fit') : 'all';
    S.vs = [...new Set((q.get('vs') || '').split(','))].filter(v => item(v) && v !== S.id).slice(0, 2);
  }

  // Map
  const curve = m => m.scale === 'asinh' ? v => Math.asinh(v / m.knee) : v => v;
  const clamp = (m, v) => m.clip ? Math.max(m.clip[0], Math.min(m.clip[1], v)) : v;
  const every = id => D.items.flatMap(i => i.values[id]).filter(v => v != null).map(v => clamp(M[id], v));
  function axis(id, from, to) {
    const m = M[id], f = curve(m), all = every(id).map(f), lo = Math.min(...all), hi = Math.max(...all), room = (hi - lo || 1) * .09;
    const place = v => from + (f(clamp(m, v)) - lo + room) / (hi - lo + 2 * room) * (to - from);
    const top = Math.max(1e-9, ...every(id).map(Math.abs)), marks = [0];
    for (let e = Math.floor(Math.log10(top)) - 2; e <= Math.log10(top) + 1; e++) for (const n of [1, 2, 2.5, 5]) marks.push(n * 10 ** e, -n * 10 ** e);
    if (m.scale === 'linear') {
      const raw = (hi - lo || 1) / 5, e = 10 ** Math.floor(Math.log10(raw)), step = [1, 2, 2.5, 5, 10].map(n => n * e).find(n => n >= raw);
      marks.length = 0;
      for (let n = Math.ceil((lo - room) / step); n * step <= hi + room; n++) marks.push(n * step);
    }
    const gap = Math.abs(to - from) < 420 ? 38 : 52, kept = [];
    for (const v of marks) {
      const p = place(v), c = f(v);
      if (c >= lo - room && c <= hi + room && !kept.some(k => Math.abs(place(k) - p) < (m.scale === 'linear' ? 24 : gap))) kept.push(v);
    }
    const digits = kept.every(v => Number.isInteger(+v.toFixed(6))) ? 0 : 1;
    return {place, ticks: kept.map(v => [place(v), fmt(id, v, digits), v === 0])};
  }
  const median = a => { const s = [...a].sort((x, y) => x - y), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
  function shell() {
    const order = [...D.items].sort((a, b) => Math.max(...b.values[D.map.size]) - Math.max(...a.values[D.map.size]));
    $('#map').innerHTML = `<svg role="group" aria-label="Map of ${esc(D.noun)}. Use the arrow keys to move between them."><g class="grid"></g><g class="trails"></g>
      <g>${order.map(i => `<g class="node" role="button" tabindex="-1" data-node="${i.id}"><circle class="hit"/><circle class="dot"/></g>`).join('')}</g><g class="leads"></g>
      <g class="names" aria-hidden="true">${order.map(i => `<text data-name="${i.id}"></text>`).join('')}</g></svg><div class="tip" aria-hidden="true" hidden></div>`;
    $('#time').innerHTML = `<button id="play" type="button" class="ux"></button><input id="when" type="range" min="0" max="${last}" step="1" aria-label="Period shown"><output id="now"></output>`;
  }
  // flow is the exact position in time. Only a recording uses fractions; readings always use a real period.
  function paintMap(flow = S.at) {
    const host = $('#map'), W = Math.max(280, host.clientWidth), H = W < 520 ? Math.round(W * 1.04) : Math.round(Math.min(rec ? 372 : 500, Math.max(380, W * .6)));
    const pad = {l: 50, r: 16, t: 32, b: 44}, {x: xid, size} = D.map, yid = S.y;
    const X = axis(xid, pad.l, W - pad.r), Y = axis(yid, H - pad.b, pad.t), big = Math.max(14, Math.min(30, W * .038)), most = Math.max(...every(size), 1e-9);
    const from = Math.floor(flow), mix = flow - from, main = item(S.id), chosen = [main, ...rivals()], live = [], missing = [];
    const seen = (i, at) => at <= last && [xid, yid, size].every(k => val(i, k, at) != null) ? [X.place(val(i, xid, at)), Y.place(val(i, yid, at)), 5 + Math.sqrt(val(i, size, at) / most) * (big - 5)] : null;
    for (const i of D.items) {
      const a = seen(i, from), b = mix ? seen(i, from + 1) : a;
      if (!a && !b) { missing.push(i.label); continue; }
      const p = a && b ? a.map((v, n) => v + (b[n] - v) * mix) : a || b, v = val(i, yid), clip = M[yid].clip;
      live.push({i, x: p[0], y: p[1], r: p[2], fade: a && b ? 1 : a ? 1 - mix : mix, on: fits(i.id), off: v == null || !clip ? '' : v < clip[0] ? '▾' : v > clip[1] ? '▴' : ''});
    }
    spots = new Map(live.map(p => [p.i.id, p]));
    const real = live.filter(p => val(p.i, xid) != null && val(p.i, yid) != null);
    const mid = real.length > 2 ? [X.place(median(real.map(p => val(p.i, xid)))), Y.place(median(real.map(p => val(p.i, yid))))] : null, n = v => v.toFixed(1);
    const svg = host.querySelector('svg'); svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.style.height = H + 'px';
    svg.querySelector('.grid').innerHTML = `<text class="when" x="${W - pad.r - 8}" y="${H - pad.b - 14}" text-anchor="end">${esc(D.periods[S.at])}</text>
      ${Y.ticks.map(([p, t, z]) => `<path class="${z ? 'zero' : ''}" d="M${pad.l},${n(p)}H${W - pad.r}"/><text x="${pad.l - 7}" y="${n(p + 4)}" text-anchor="end">${t}</text>`).join('')}
      ${X.ticks.map(([p, t, z]) => `<path class="${z ? 'zero' : ''}" d="M${n(p)},${pad.t}V${H - pad.b}"/><text x="${n(p)}" y="${H - pad.b + 17}" text-anchor="middle">${t}</text>`).join('')}
      ${mid ? `<path class="mid" d="M${n(mid[0])},${pad.t}V${H - pad.b}M${pad.l},${n(mid[1])}H${W - pad.r}"/>` : ''}
      ${D.map.corners.length ? `${W < 520 ? '' : `<text x="${pad.l}" y="${pad.t - 12}">${esc(D.map.corners[0])}</text>`}<text x="${W - pad.r}" y="${pad.t - 12}" text-anchor="end">${esc(D.map.corners[1])}</text>` : ''}
      <text x="${(pad.l + W - pad.r) / 2}" y="${H - 6}" text-anchor="middle">${esc(M[xid].label)}${M[xid].scale === 'asinh' ? ' (scale tightens outward)' : ''}</text>`;
    svg.querySelector('.trails').innerHTML = chosen.map((i, k) => {
      const p = spots.get(i.id); if (!p) return '';
      const path = []; for (let at = Math.max(0, S.at - back); at <= from; at++) path.push(seen(i, at));
      if (mix) path.push([p.x, p.y]);
      return `<g class="c${k}">` + path.map((q, s) => !q ? '' : (s && path[s - 1] ? `<path style="opacity:${(.3 + .7 * s / path.length).toFixed(2)}" d="M${n(path[s - 1][0])},${n(path[s - 1][1])}L${n(q[0])},${n(q[1])}"/>` : '')
        + (s < path.length - 1 ? `<circle cx="${n(q[0])}" cy="${n(q[1])}" r="2.6"/>` : '')).join('') + '</g>';
    }).join('');

    // Names: chosen first, then the largest. A name with no clean place waits for hover or the table.
    const boxes = [], picked = p => chosen.includes(p.i);
    for (const p of [...live].sort((a, b) => picked(b) - picked(a) || b.r - a.r)) {
      p.text = p.i.label + (p.off ? ` ${p.off} ${fmt(yid, val(p.i, yid), 0)}` : '');
      const w = p.text.length * (picked(p) ? 9 : 7.8) + 4, h = picked(p) ? 19 : 16, g = p.r + 4;
      const tries = [...(p.r > w / 2 + 1 && !p.off ? [[0, 4, 'middle']] : []), [g, 4, 'start'], [-g, 4, 'end'], [0, -g, 'middle'], [0, g + 10, 'middle'], [g * .75, -g * .7, 'start'], [-g * .75, -g * .7, 'end'], [g * .75, g * .7 + 9, 'start'], [-g * .75, g * .7 + 9, 'end']];
      if (picked(p)) for (const d of [30, 48, 66]) for (let a = 0; a < 12; a++) {
        const c = Math.cos(a * Math.PI / 6), s = Math.sin(a * Math.PI / 6);
        tries.push([c * (p.r + d), s * (p.r + d) + 5, c > .3 ? 'start' : c < -.3 ? 'end' : 'middle', d]);
      }
      const box = s => { const l = p.x + s[0] - (s[2] === 'middle' ? w / 2 : s[2] === 'end' ? w : 0), t = p.y + s[1] - h + 4; return [l, t, l + w, t + h]; };
      const hit = (a, b) => a[0] < b[2] + 3 && b[0] < a[2] + 3 && a[1] < b[3] && b[1] < a[3];
      const cost = s => { const b = box(s); return b[0] < pad.l || b[2] > W - 2 || b[1] < 2 || b[3] > H - pad.b + 2 ? 99
        : boxes.filter(q => hit(b, q)).length * 20 + live.filter(q => q !== p && q.on && hit(b, [q.x - q.r * .7, q.y - q.r * .7, q.x + q.r * .7, q.y + q.r * .7])).length + (s[3] || 0) / 100; };
      const best = p.on || picked(p) ? tries.map(s => [cost(s), s]).sort((a, b) => a[0] - b[0])[0] : [99];
      p.spot = best[0] < 20 || (picked(p) && best[1]) ? best[1] : null;
      if (p.spot) boxes.push(box(p.spot));
    }
    svg.querySelector('.leads').innerHTML = live.filter(p => p.spot?.[3]).map(p => {
      const x = p.spot[0], y = p.spot[1] - 5, d = Math.hypot(x, y), a = p.r / d, b = 1 - 3 / d;
      return `<path d="M${n(p.x + x * a)},${n(p.y + y * a)}L${n(p.x + x * b)},${n(p.y + y * b)}"/>`;
    }).join('');
    const door = spots.has(S.id) ? S.id : live[0]?.i.id;
    for (const node of $$('.node')) {
      const p = spots.get(node.dataset.node), text = $(`[data-name="${node.dataset.node}"]`), set = (k, v) => { node.classList.toggle(k, v); text.classList.toggle(k, v); };
      set('gone', !p); node.setAttribute('aria-hidden', String(!p)); node.setAttribute('tabindex', p && p.i.id === door ? '0' : '-1');
      if (!p) continue;
      set('dim', !p.on); set('main', p.i.id === S.id); set('picked', picked(p));
      node.style.opacity = text.style.opacity = p.fade < 1 ? p.fade * (p.on ? 1 : .2) : '';
      for (const b of [...D.score.bands, {tone: 'none'}]) node.classList.toggle('tone-' + b.tone, b.tone === band(val(p.i, D.score.metric)).tone);
      node.style.transform = text.style.transform = `translate(${n(p.x)}px,${n(p.y)}px)`;
      node.setAttribute('aria-pressed', String(p.i.id === S.id));
      node.setAttribute('aria-label', `${p.i.name}, ${D.periods[S.at]}: ${[xid, yid, D.score.metric].map(k => `${M[k].label} ${fmt(k, val(p.i, k))}`).join(', ')}`);
      node.querySelector('.dot').setAttribute('r', n(p.r)); node.querySelector('.hit').setAttribute('r', n(Math.max(p.r, 16)));
      text.textContent = p.text; text.toggleAttribute('hidden', !p.spot);
      if (p.spot) { text.setAttribute('x', n(p.spot[0])); text.setAttribute('y', n(p.spot[1])); text.setAttribute('text-anchor', p.spot[2]); }
    }
    $('#missing').textContent = missing.length ? `Not on the map in ${D.periods[S.at]}, because a figure is missing: ${missing.join(', ')}.` : '';
    $('#when').value = S.at; $('#when').setAttribute('aria-valuetext', D.periods[S.at]); $('#when').style.setProperty('--done', flow / last * 100 + '%');
    $('#now').textContent = S.at === last ? `${D.periods[last]} · latest` : D.periods[S.at];
    const label = timer ? 'Pause' : 'Play the timeline';
    $('#play').title = label; $('#play').setAttribute('aria-label', label);
    $('#play').innerHTML = `<svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor" aria-hidden="true"><path d="${timer ? 'M7 5h3.6v14H7zM13.4 5H17v14h-3.6z' : 'M8 5.2v13.6L19 12z'}"/></svg>`;
  }

  // Lens
  function shape(list) {
    const P = D.parts, C = 100, R = 60, N = P.length, at = (k, v) => { const a = k * 2 * Math.PI / N, d = v / 100 * R; return [C + Math.sin(a) * d, C - Math.cos(a) * d]; };
    const xy = p => p.map(v => v.toFixed(1)).join(','), ring = v => `<path class="ring" d="M${P.map((_, k) => xy(at(k, v))).join('L')}Z"/>`;
    const draw = (i, c) => { const v = P.map(k => val(i, k)); return `<g class="c${c}">${v.every(q => q != null) ? `<path class="${c ? '' : 'fill'}" d="M${v.map((q, k) => xy(at(k, q))).join('L')}Z"/>` : v.map((q, k) => { const m = v[(k + 1) % N]; return q == null || m == null ? '' : `<path d="M${xy(at(k, q))}L${xy(at((k + 1) % N, m))}"/>`; }).join('')}</g>`; };
    const tips = P.map((k, j) => { const [x, y] = at(j, 122), side = Math.abs(x - C) < 8 ? 'middle' : x > C ? 'start' : 'end', v = val(list[0], k), up = y < C - 8 ? -12 : 0; return `<text x="${x.toFixed(1)}" y="${(y + up + 4).toFixed(1)}" text-anchor="${side}"><tspan class="big">${v == null ? 'n/a' : v.toFixed(0)}</tspan><tspan x="${x.toFixed(1)}" dy="14">${esc(M[k].label)}</tspan></text>`; }).join('');
    return `<svg class="shape" viewBox="-60 0 320 212" role="img" aria-label="Parts out of 100: ${esc(P.map(k => `${M[k].label} ${val(list[0], k) == null ? 'missing' : val(list[0], k).toFixed(0)}`).join(', '))}">${ring(50)}${ring(100)}${list.map(draw).reverse().join('')}${tips}</svg>`;
  }
  function reading(i) {
    const out = [], x = D.map.x, now = val(i, x), was = S.at >= back ? val(i, x, S.at - back) : null, ahead = S.at === last && i.next[x];
    if (now != null) out.push(`${M[x].label} is ${fmt(x, now)}${was == null ? '' : +now.toFixed(1) === +was.toFixed(1) ? `, the same as ${D.periods[S.at - back]}` : `, ${now > was ? 'up' : 'down'} from ${fmt(x, was)} in ${D.periods[S.at - back]}`}.`);
    if (ahead) out.push(`${D.next_label} is expected at ${fmt(x, ahead[0], 0)} to ${fmt(x, ahead[1], 0)}.`);
    const parts = D.parts.map(k => [M[k].label, val(i, k)]).filter(p => p[1] != null).sort((a, b) => a[1] - b[1]);
    if (parts.length > 1) out.push(`${parts[0][0]} is its weakest part, at ${parts[0][1].toFixed(0)} out of 100.`);
    const also = D.questions.filter(q => D.fits[q.id][S.at].includes(i.id)).map(q => q.label.toLowerCase());
    if (also.length) out.push(`Fits: ${also.join(', ')}.`);
    return out.join(' ') || `No figures for ${D.periods[S.at]}.`;
  }
  function paintLens() {
    const i = item(S.id), score = val(i, D.score.metric), b = band(score), c = i.change[S.at], d = M[D.score.metric].decimals;
    $('#lens').className = 'card tone-' + b.tone;
    $('#lens').innerHTML = `<div class="id"><select id="pick" aria-label="Choose one of the ${esc(D.noun)}">${[...D.items].sort((p, q) => p.label.localeCompare(q.label)).map(p => `<option value="${p.id}"${p === i ? ' selected' : ''}>${esc(p.label)}</option>`).join('')}</select><span>${esc(i.name)}</span></div>
      <div class="score"><strong>${fmt(D.score.metric, score)}</strong><div><h2>${esc(b.label)}</h2><span>${c == null ? '' : +c.toFixed(d) === 0 ? `No change ${esc(D.compare.label)}` : `${c > 0 ? 'Up' : 'Down'} ${Math.abs(c).toFixed(d)} ${esc(D.compare.label)}`}</span><span>${esc(D.periods[S.at])}</span></div></div>
      <p class="read">${esc(reading(i))}</p>
      <dl>${D.facts.map(k => `<div><dt>${esc(M[k].label)}</dt><dd>${fmt(k, val(i, k))}</dd></div>`).join('')}</dl>
      ${D.parts.length ? shape([i, ...rivals()]) : ''}
      ${i.notes.length ? `<details><summary>Notes</summary><ul>${i.notes.map(t => `<li>${esc(t)}</li>`).join('')}</ul></details>` : ''}`;
  }

  // History
  function paintHistory() {
    const i = item(S.id), k = S.show, vs = rivals(), all = [i, ...vs], ahead = vs.length ? null : i.next[k], cols = last + 1 + (ahead ? 1 : 0);
    // Different sizes hide the shape of the change, so a size comparison starts everyone at 100.
    const base = vs.length && k === D.map.size ? D.periods.findIndex((_, at) => all.every(p => val(p, k, at) > 0)) : null, indexed = base != null && base >= 0;
    const read = (p, at) => { const v = val(p, k, at); return !indexed ? v : v == null || at < base ? null : v / val(p, k, base) * 100; };
    const show = v => v == null ? '—' : indexed ? v.toFixed(0) : fmt(k, v, Math.abs(v) >= 100 ? 0 : M[k].decimals);
    const series = all.map(p => D.periods.map((_, at) => read(p, at))), nums = series.flat().concat(ahead || []).filter(v => v != null);
    const outer = Math.max(250, $('#history').clientWidth - 36), W = Math.max(outer, cols * Math.max(50, 14 + 7.2 * Math.max(...D.periods.map(p => p.length), ahead ? D.next_label.length : 0))), H = 210, cw = W / cols, hi = Math.max(0, ...nums) || 1, lo = Math.min(0, ...nums);
    const Y = v => 26 + (hi - v) / (hi - lo || 1) * (H - 60 - (lo < 0 ? 16 : 0)), cx = n => (n + .5) * cw, f = v => v.toFixed(1), w = Math.min(48, cw * .62);
    let art = `<path class="floor" d="M0,${f(Y(0))}H${W}"/>`;
    if (vs.length) art += series.map((s, c) => { let d = ''; s.forEach((v, n) => { if (v != null) d += `${n && s[n - 1] != null ? 'L' : 'M'}${f(cx(n))},${f(Y(v))}`; }); return `<g class="c${c}"><path d="${d}"/>${s.map((v, n) => v == null ? '' : `<circle cx="${f(cx(n))}" cy="${f(Y(v))}" r="${n === S.at ? 5 : 3}"/>`).join('')}</g>`; }).reverse().join('');
    else art += series[0].map((v, n) => {
      if (v == null) return `<text x="${f(cx(n))}" y="${f(Y(0) - 8)}" text-anchor="middle">—</text>`;
      const y = Math.min(Y(v), Y(0)), h = Math.max(2, Math.abs(Y(v) - Y(0))), on = n === S.at;
      return `<rect class="bar${on ? ' on' : ''}${v < 0 ? ' neg' : ''}" x="${f(cx(n) - w / 2)}" y="${f(y)}" width="${f(w)}" height="${f(h)}" rx="5"/><text class="${on ? 'on' : ''}" x="${f(cx(n))}" y="${f(v < 0 ? y + h + 14 : y - 8)}" text-anchor="middle">${show(v)}</text>`;
    }).join('') + (ahead ? `<rect class="stem" x="${f(cx(last + 1) - w / 2)}" y="${f(Y(ahead[1]))}" width="${f(w)}" height="${f(Math.max(0, Y(0) - Y(ahead[1])))}" rx="5"/><rect class="range" x="${f(cx(last + 1) - w / 2)}" y="${f(Y(ahead[1]))}" width="${f(w)}" height="${f(Math.max(3, Y(ahead[0]) - Y(ahead[1])))}" rx="3"/>` : '');
    const free = D.items.filter(p => !all.includes(p));
    $('#history').innerHTML = `<div class="line"><h2>${esc(i.label)} over time</h2><div class="switch" role="group" aria-label="Figure shown">${[...new Set([D.map.size, D.map.x, ...D.map.y, D.score.metric])].map(m => `<button type="button" data-show="${m}" aria-pressed="${m === k}">${esc(M[m].label)}</button>`).join('')}</div></div>
      <div class="scroll"><div class="plot" style="width:${W}px;height:${H}px"><svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" aria-hidden="true">${art}</svg>
      <div class="hits" role="group" aria-label="Choose a period" style="grid-template-columns:repeat(${cols},1fr)">${D.periods.map((p, n) => { const t = `${p}: ${all.map((q, c) => `${vs.length ? q.label + ' ' : ''}${show(series[c][n])}`).join(', ')}`; return `<button type="button" data-at="${n}" title="${esc(t)}" aria-label="${esc(t)}" aria-pressed="${n === S.at}">${esc(p)}</button>`; }).join('')}${ahead ? `<span class="soon">${esc(D.next_label)}</span>` : ''}</div></div></div>
      <div class="line under"><p>${vs.length ? `${indexed ? `${esc(M[k].label)} set to 100 in ${esc(D.periods[base])}. ` : ''}${all.map((p, c) => `<b class="key c${c}">${esc(p.label)} ${show(series[c][S.at])}</b>`).join('')}` : ahead ? `${esc(D.next_label)} expected at ${fmt(k, ahead[0])} to ${fmt(k, ahead[1])}. This is an expectation, not a result.` : series[0].includes(null) ? 'A dash marks a period with no figure.' : ''}</p>
      <div class="versus ux">${vs.map(p => `<button type="button" data-drop="${p.id}" aria-label="Remove ${esc(p.label)} from the comparison">${esc(p.label)} ×</button>`).join('')}${vs.length < 2 && free.length ? `<select id="versus" aria-label="Compare with"><option value="">Compare with…</option>${free.map(p => `<option value="${p.id}">${esc(p.label)}</option>`).join('')}</select>` : ''}</div></div>`;
    const on = $(`[data-at="${S.at}"]`), box = $('.scroll'); box.scrollLeft = on.offsetLeft - (box.clientWidth - on.clientWidth) / 2;
  }

  function paintAsks() {
    const all = [{id: 'all', label: `All ${D.noun}`, note: 'Pick a question to light up the ones that fit.'}, ...D.questions];
    $('#asks').innerHTML = all.map(q => `<button type="button" data-fit="${q.id}" aria-pressed="${S.fit === q.id}" title="${esc(q.note)}">${esc(q.label)} <b>${q.id === 'all' ? D.items.length : D.fits[q.id][S.at].length}</b></button>`).join('');
    $('#asknote').textContent = all.find(q => q.id === S.fit).note;
  }
  function paintTable() {
    const rows = D.items.filter(i => fits(i.id)).sort((a, b) => S.sort === 'name' ? S.dir * -a.name.localeCompare(b.name) : (val(a, S.sort) == null) - (val(b, S.sort) == null) || S.dir * (val(a, S.sort) - val(b, S.sort)));
    const head = (id, label) => `<th scope="col" aria-sort="${S.sort !== id ? 'none' : S.dir < 0 ? 'descending' : 'ascending'}"><button type="button" data-sort="${id}">${esc(label)}${S.sort === id ? (S.dir < 0 ? ' ↓' : ' ↑') : ''}</button></th>`;
    $('#table').innerHTML = `<table><thead><tr>${head('name', 'Name')}${D.metrics.map(m => head(m.id, m.label)).join('')}</tr></thead><tbody>${rows.map(i => `<tr class="${i.id === S.id ? 'on' : ''}"><th scope="row"><button type="button" data-row="${i.id}">${esc(i.name)}</button></th>${D.metrics.map(m => `<td>${fmt(m.id, val(i, m.id))}</td>`).join('')}</tr>`).join('') || `<tr><td colspan="${D.metrics.length + 1}">Nothing fits this question in ${esc(D.periods[S.at])}.</td></tr>`}</tbody></table>`;
  }
  function draw(focus) {
    save(); paintAsks(); paintMap(); paintLens(); paintHistory(); paintTable();
    $$('[data-y]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.y === S.y)));
    if (focus) $(focus)?.focus({preventScroll: true});
  }
  const pick = id => { S.id = id; S.vs = S.vs.filter(v => v !== id); };
  const halt = () => { clearInterval(timer); timer = null; };
  function tip(node) {
    const box = $('.tip'), p = node && spots.get(node.dataset.node); box.hidden = !p; if (!p) return;
    box.innerHTML = `<b>${esc(p.i.name)}</b><br>${[D.map.size, D.map.x, S.y, D.score.metric].map(k => `${esc(M[k].label)} ${fmt(k, val(p.i, k))}`).join('<br>')}`;
    const wide = $('#map').clientWidth, left = p.x + p.r + 10 + box.offsetWidth > wide ? p.x - p.r - 10 - box.offsetWidth : p.x + p.r + 10;
    box.style.left = Math.max(4, Math.min(wide - box.offsetWidth - 4, left)) + 'px'; box.style.top = Math.max(4, p.y - box.offsetHeight / 2) + 'px';
  }
  function play() {
    if (timer) { halt(); paintMap(); return; }
    let next = S.at === last ? 0 : S.at + 1;
    const step = () => { S.at = next++; if (S.at >= last) halt(); draw('#play'); };
    timer = setInterval(step, 1100); $('#lens').setAttribute('aria-live', 'off'); step();
  }
  document.addEventListener('click', e => {
    const b = e.target.closest('button,[data-node]'); if (!b) return;
    const d = b.dataset;
    if (b.id === 'theme') { root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark'; return; }
    if (b.id === 'play') { play(); return; }
    $('#lens').setAttribute('aria-live', 'polite');
    if (d.node) { pick(d.node); draw(); tip(b); }
    if (d.row) { pick(d.row); draw(`[data-row="${d.row}"]`); }
    if (d.at) { halt(); S.at = +d.at; draw(`[data-at="${d.at}"]`); }
    if (d.y) { S.y = d.y; draw(); }
    if (d.show) { S.show = d.show; draw(`[data-show="${d.show}"]`); }
    if (d.drop) { S.vs = S.vs.filter(v => v !== d.drop); draw('#versus'); }
    if (d.sort) { S.dir = S.sort === d.sort ? -S.dir : -1; S.sort = d.sort; draw(`[data-sort="${d.sort}"]`); }
    if (d.fit) { S.fit = d.fit; if (S.fit !== 'all' && !fits(S.id) && D.fits[S.fit][S.at].length) pick(D.fits[S.fit][S.at][0]); draw(`[data-fit="${d.fit}"]`); }
  });
  document.addEventListener('change', e => {
    if (e.target.id === 'pick') { pick(e.target.value); draw('#pick'); }
    if (e.target.id === 'versus' && e.target.value) { S.vs = [...S.vs, e.target.value].slice(0, 2); draw('#versus'); }
  });
  document.addEventListener('input', e => { if (e.target.id === 'when') { halt(); S.at = +e.target.value; draw(); } });
  document.addEventListener('keydown', e => {
    const node = e.target.closest?.('[data-node]'); if (!node) return;
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); node.dispatchEvent(new MouseEvent('click', {bubbles: true})); return; }
    if (e.key === 'Escape') { tip(null); return; }
    const dir = {ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1}[e.key]; if (!dir) return;
    e.preventDefault();
    const order = [...spots.values()].sort((a, b) => a.x - b.x).map(p => p.i.id), to = $(`[data-node="${order[(order.indexOf(node.dataset.node) + dir + order.length) % order.length]}"]`);
    node.setAttribute('tabindex', '-1'); to.setAttribute('tabindex', '0'); to.focus();
  });
  document.addEventListener('pointerover', e => { if (e.pointerType !== 'touch') tip(e.target.closest?.('[data-node]')); });
  document.addEventListener('focusin', e => tip(e.target.closest?.('[data-node]')));
  addEventListener('hashchange', () => { halt(); load(); draw(); });
  let wide = innerWidth; addEventListener('resize', () => { if (innerWidth !== wide) { wide = innerWidth; draw(); } });

  root.classList.toggle('rec', rec); shell(); load(); if (rec) S.at = 0; draw();

  // Recording: the timeline plays, then each question, then a comparison. Driven only by __advance.
  const PER = 750, turns = D.questions.filter(q => D.fits[q.id][last].length).slice(0, 2), others = D.items.filter(i => i.id !== D.focus && val(i, D.map.size, last) != null).sort((a, b) => (val(b, D.score.metric, last) ?? -1e9) - (val(a, D.score.metric, last) ?? -1e9)).slice(0, 2).map(i => i.id);
  const run = 900 + last * PER, ask = run + 1300, duel = ask + turns.length * 2000, end = duel + 3000;
  let clock = 0, scene = '';
  const enter = (name, set) => { if (scene !== name) { scene = name; set(); draw(); } };
  window.__ready = true;
  window.__advance = ms => {
    clock += ms;
    if (clock < run) {
      const t = Math.max(0, clock - 900) / PER, n = Math.floor(t), q = t - n, flow = Math.min(last, n + q * q * (3 - 2 * q));
      if (S.at !== Math.min(last, n)) { S.at = Math.min(last, n); draw(); }
      paintMap(flow);
    } else if (clock < ask) enter('latest', () => { S.at = last; });
    else if (clock < duel) { const q = turns[Math.floor((clock - ask) / 2000)]; enter(q.id, () => { S.fit = q.id; pick(D.fits[q.id][last][0]); }); }
    else enter('duel', () => { S.fit = 'all'; pick(D.focus); S.vs = others; });
  };
  window.__done = () => clock >= end;
})();
