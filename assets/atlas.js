/* Planet atlas: published measurements against the irradiation temperature, with simple model lines.
   Data: planets.js. Hover a point for details; click it to open the planet in the phase-curve explorer. */
(() => {
  const root = document.getElementById('atlas');
  if (!root || !window.PLANETS) return;
  const { T0 } = PlanetPhys;
  const cv = document.getElementById('at-plot'), tip = document.getElementById('at-tip');
  let view = 'day', hits = [];

  const C2 = 0.014388;
  const band = (T, l1 = 0.6e-6, l2 = 1.0e-6) => { let s = 0; for (let i = 0; i < 48; i++) { const l = l1 + (l2 - l1) * (i + 0.5) / 48, x = C2 / (l * T); s += x > 700 ? 0 : 1 / (l ** 4 * Math.expm1(x)); } return s; };
  // predicted TESS eclipse depth with no albedo and no redistribution (the hottest possible dayside)
  const predicted = p => { const Td = T0(p) * (2 / 3) ** 0.25; return p.k ** 2 * band(Td) / band(p.Ts) * 1e6; };
  const isTESS = note => /TESS/.test(note || '');

  const VIEWS = {
    day: { title: 'Dayside temperature', ylabel: 'measured dayside temperature (K)', get: p => p.meas.Tday,
      models: t => [['no redistribution, A_B = 0', t.map(x => x * (2 / 3) ** 0.25), '#ffb070'], ['full redistribution, A_B = 0', t.map(x => x / Math.SQRT2), '#8fa8ff']],
      read: 'Points near the upper line keep their heat on the dayside; points lower down redistribute heat or reflect more light. Different bands give different brightness temperatures, so compare like with like.' },
    night: { title: 'Nightside temperature', ylabel: 'measured nightside temperature (K)', get: p => p.meas.Tnight,
      models: t => [['full redistribution, A_B = 0', t.map(x => x / Math.SQRT2), '#8fa8ff']],
      band: [1000, 1200, 'Keating et al. 2019: nightsides cluster near ~1100 K'],
      read: 'Nightsides of hot Jupiters are much cooler than full redistribution predicts and fairly similar from planet to planet, the trend reported by Keating et al. (2019). A bare rock such as LHS 3844b has essentially no nightside emission.' },
    offset: { title: 'Hotspot offset', ylabel: 'hotspot offset (°, east positive)', get: p => p.meas.offset,
      models: () => [], zero: true,
      read: 'Eastward offsets are expected from superrotating jets. The hottest planets tend to have small offsets, and Zhang et al. (2018) reported that the trend reverses around 3400 K. WASP-33b is a notable westward case.' },
    ecl: { title: 'TESS eclipse depth vs prediction', ylabel: 'measured TESS eclipse depth (ppm)', xlabel: 'predicted depth, A_B = 0 and no redistribution (ppm)', get: p => p.meas.eclTESS,
      x: predicted, models: null, oneToOne: true,
      read: 'Below the 1:1 line: less dayside emission than the hottest case, from redistribution or a non-zero Bond albedo. Above it: extra flux, usually reflected light, or a dayside hotter than this simple model.' },
  };

  function draw() {
    const v = VIEWS[view];
    const [ctx, W, H] = Lab.fit(cv, w => (w < 560 ? 0.95 : 0.56));
    ctx.clearRect(0, 0, W, H);
    const pts = PLANETS.filter(p => v.get(p)).map(p => ({ p, m: v.get(p), x: v.x ? v.x(p) : T0(p) }));
    const xs = pts.map(d => d.x), ys = pts.map(d => d.m[0]);
    let x0, x1, y0, y1;
    if (view === 'ecl') { const mx = Math.max(...xs, ...ys.map((y, i) => y + (pts[i].m[1] || 0))) * 1.12; x0 = 0; x1 = mx; y0 = 0; y1 = mx; }
    else {
      x0 = 1000; x1 = Math.max(...xs) * 1.06 + 100;
      if (view === 'offset') { y0 = -45; y1 = 60; }
      else { y0 = 0; y1 = Math.max(...ys.map((y, i) => y + (pts[i].m[1] || 0)), x1 * (2 / 3) ** 0.25) * 1.05; }
    }
    const f = Lab.frame(ctx, { x: 0, y: 0, w: W, h: H }, { x0, x1, y0, y1, xlabel: v.xlabel ? (W < 560 ? 'predicted depth (ppm)' : v.xlabel) : W < 560 ? 'irradiation temperature T₀ (K)' : 'irradiation temperature T₀ = T★ √(R★/a)  (K)', ylabel: v.ylabel, padL: 58, xfmt: x => x.toFixed(0), yfmt: y => y.toFixed(0) });
    f.clip();
    if (v.band) { ctx.fillStyle = 'rgba(143,168,255,0.10)'; ctx.fillRect(f.L, f.ty(v.band[1]), f.R - f.L, f.ty(v.band[0]) - f.ty(v.band[1])); }
    if (v.zero) { ctx.strokeStyle = 'rgba(255,255,255,0.25)'; ctx.setLineDash([4, 4]); ctx.beginPath(); ctx.moveTo(f.L, f.ty(0)); ctx.lineTo(f.R, f.ty(0)); ctx.stroke(); ctx.setLineDash([]); }
    if (v.oneToOne) Lab.line(ctx, f, [0, x1], [0, x1], 'rgba(255,255,255,0.35)', 1.2, [5, 5]);
    if (v.models) {
      const t = []; for (let x = x0; x <= x1; x += (x1 - x0) / 60) t.push(x);
      v.models(t).forEach(([, ys2, col]) => Lab.line(ctx, f, t, ys2, col, 1.4, [6, 4]));
    }
    // points with error bars
    hits = [];
    pts.forEach(d => {
      const X = f.tx(d.x), Y = f.ty(d.m[0]), col = isTESS(d.m[3]) || view === 'ecl' ? '#ff9e5e' : '#6cb8ff';
      ctx.strokeStyle = col; ctx.lineWidth = 1.3;
      if (d.m[1] != null) { ctx.beginPath(); ctx.moveTo(X, f.ty(d.m[0] + d.m[1])); ctx.lineTo(X, f.ty(d.m[0] - d.m[2])); ctx.stroke(); }
      ctx.shadowColor = col; ctx.shadowBlur = 10; ctx.fillStyle = col; ctx.beginPath(); ctx.arc(X, Y, 5, 0, 2 * Math.PI); ctx.fill(); ctx.shadowBlur = 0;
      ctx.strokeStyle = '#0a0f22'; ctx.lineWidth = 1.5; ctx.stroke();
      hits.push({ X, Y, d });
    });
    ctx.restore();
    // labels, nudged so they don't overlap
    const placed = [];
    hits.forEach(h => {
      ctx.font = Lab.FONT; const w = ctx.measureText(h.d.p.name).width;
      let lx = h.X + 8, ly = h.Y - 7;
      if (lx + w > f.R) lx = h.X - 8 - w;
      for (let k = 0; k < 6 && placed.some(r => Math.abs(r[1] - ly) < 13 && lx < r[0] + r[2] && lx + w > r[0]); k++) ly += 13;
      placed.push([lx, ly, w]);
      ctx.fillStyle = 'rgba(230,236,255,0.85)'; ctx.textAlign = 'left'; ctx.fillText(h.d.p.name, lx, ly);
    });
    // legend
    const leg = [];
    if (v.models) v.models([x0]).forEach(([name, , col]) => leg.push([name, col, 'dash']));
    if (v.band) leg.push([v.band[2], 'rgba(143,168,255,0.5)', 'box']);
    if (v.oneToOne) leg.push(['1:1 line', 'rgba(255,255,255,0.6)', 'dash']);
    if (view !== 'ecl') { leg.push(['TESS (optical)', '#ff9e5e', 'dot']); leg.push(['Spitzer (infrared)', '#6cb8ff', 'dot']); }
    let ly = f.T + 16;
    leg.forEach(([name, col, kind]) => {
      ctx.font = Lab.FONT; const w = ctx.measureText(name).width + 34;
      const lx = W < 560 ? f.L + 8 : f.L + 10;
      ctx.fillStyle = 'rgba(8,11,24,0.8)'; ctx.fillRect(lx - 4, ly - 11, w, 16);
      ctx.strokeStyle = col; ctx.fillStyle = col; ctx.lineWidth = 1.6;
      if (kind === 'dash') { ctx.setLineDash([5, 3]); ctx.beginPath(); ctx.moveTo(lx, ly - 4); ctx.lineTo(lx + 20, ly - 4); ctx.stroke(); ctx.setLineDash([]); }
      else if (kind === 'box') ctx.fillRect(lx, ly - 9, 20, 10);
      else { ctx.beginPath(); ctx.arc(lx + 10, ly - 4, 4, 0, 7); ctx.fill(); }
      ctx.fillStyle = 'rgba(225,232,252,0.9)'; ctx.fillText(name, lx + 26, ly); ly += 17;
    });
    document.getElementById('at-read').textContent = v.read;
  }

  const fmtM = (a, u) => a[1] == null ? `${a[0]}${u}` : a[1] === a[2] ? `${a[0]} ± ${a[1]}${u}` : `${a[0]} +${a[1]}/−${a[2]}${u}`;
  function hover(e) {
    const r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
    let best = null, bd = 18;
    hits.forEach(h => { const d = Math.hypot(h.X - x, h.Y - y); if (d < bd) { bd = d; best = h; } });
    cv.style.cursor = best ? 'pointer' : 'default';
    if (!best) { tip.hidden = true; return best; }
    const { p, m } = best.d, unit = view === 'offset' ? '°' : view === 'ecl' ? ' ppm' : ' K';
    tip.innerHTML = `<b>${p.name}</b><br>${VIEWS[view].title}: ${fmtM(m, unit)}<br><span>${m[3] || ''}</span><br>T₀ = ${T0(p).toFixed(0)} K` +
      (view === 'ecl' ? `<br>predicted (hottest case): ${predicted(p).toFixed(0)} ppm` : '') +
      `<br><span>${p.meas.src || ''}</span><br><i>Click to open in the explorer</i>`;
    tip.hidden = false;
    const tw = tip.offsetWidth, th = tip.offsetHeight;
    tip.style.left = Math.min(r.width - tw - 4, Math.max(4, best.X + 12)) + 'px';
    tip.style.top = Math.max(4, best.Y - th - 10) + 'px';
    return best;
  }
  cv.addEventListener('pointermove', hover);
  cv.addEventListener('pointerleave', () => { tip.hidden = true; });
  cv.addEventListener('click', e => { const h = hover(e); if (h) location.href = 'diss-explorer.html#' + h.d.p.id; });

  Lab.buttons(document.getElementById('at-views'), [['day', 'Dayside temperature'], ['night', 'Nightside temperature'], ['offset', 'Hotspot offset'], ['ecl', 'TESS eclipse depth']], view, k => { view = k; tip.hidden = true; draw(); });

  // table of every planet in the data file
  const P = PlanetPhys, rows = PLANETS.map(p => {
    const m = p.meas || {}, have = ['eclTESS', 'ampTESS', 'Tday', 'Tnight', 'offset'].filter(k => m[k]).length + (m.note ? 1 : 0);
    return `<tr><td><b>${p.name}</b></td><td class="num">${P.T0(p).toFixed(0)}</td><td class="num">${p.P.toFixed(3)}</td><td class="num">${(p.k ** 2 * 100).toFixed(2)}</td>` +
      `<td class="num">${P.T14(p).toFixed(2)}</td><td class="num">${p.Tmag.toFixed(1)}</td><td class="num">${have ? have + ' listed' : '—'}</td>` +
      `<td><a href="diss-explorer.html#${p.id}">Explore</a> · <a href="diss-detect.html#${p.id}">S/N</a></td></tr>`;
  }).join('');
  document.getElementById('at-table').innerHTML = `<table><thead><tr><th>Planet</th><th>T₀ (K)</th><th>P (d)</th><th>Transit depth (%)</th><th>T₁₄ (h)</th><th>TESS mag</th><th>Results</th><th>Open</th></tr></thead><tbody>${rows}</tbody></table>`;

  Lab.onResize(draw);
  draw();
})();
