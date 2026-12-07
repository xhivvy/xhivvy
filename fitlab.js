/* Fit-it-yourself: a noisy phase curve with hidden true parameters. Move the sliders to fit it by eye,
   watch chi-squared, then compare with the exact least-squares answer. */
(() => {
  const root = document.getElementById('fitlab');
  if (!root) return;
  const $ = id => document.getElementById(id);
  const G = { fp: 150, A: 100, dlt: 0 };               // your guess
  const D = { noise: 120, n: 300, seed: 7 };            // data settings
  const W_ECL = 0.08, W_IN = 0.012;                     // eclipse width and ingress, in phase
  let data = null, truth = null, best = null, showTruth = false, showBest = false;

  const vis = ph => {                                    // fraction of the planet visible (eclipse at phase 0.5)
    const d = Math.abs(((ph % 1) + 1) % 1 - 0.5), a = W_ECL / 2;
    return d >= a ? 1 : d <= a - W_IN ? 0 : (d - (a - W_IN)) / W_IN;
  };
  const model = (ph, p) => vis(ph) * (p.fp - p.A * Math.cos(2 * Math.PI * ph + p.dlt * Math.PI / 180));

  function newData() {
    const r = Lab.rng(D.seed * 7919 + 13);
    truth = { fp: Math.round(80 + 220 * r.u()), dlt: Math.round(-10 + 40 * r.u()) };
    truth.A = Math.round(truth.fp * (0.35 + 0.6 * r.u()));
    const ph = [], y = [];
    for (let i = 0; i < D.n; i++) { const x = (i + r.u()) / D.n; ph.push(x); y.push(model(x, truth) + D.noise * r.n()); }
    data = { ph, y };
    best = lsq(); showTruth = false; showBest = false; $('ft-truth').textContent = 'Reveal the true values'; $('ft-best').textContent = 'Show the best fit';
  }

  // exact least squares: y = V(φ) [c0 + c1 cos 2πφ + c2 sin 2πφ] is linear in c0, c1, c2
  function lsq() {
    const M = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], b = [0, 0, 0];
    data.ph.forEach((x, i) => {
      const v = vis(x), row = [v, v * Math.cos(2 * Math.PI * x), v * Math.sin(2 * Math.PI * x)];
      for (let j = 0; j < 3; j++) { b[j] += row[j] * data.y[i]; for (let k = 0; k < 3; k++) M[j][k] += row[j] * row[k]; }
    });
    const inv = inv3(M), c = [0, 1, 2].map(j => inv[j][0] * b[0] + inv[j][1] * b[1] + inv[j][2] * b[2]);
    const cov = inv.map(r => r.map(v => v * D.noise ** 2));
    const A = Math.hypot(c[1], c[2]), dlt = Math.atan2(c[2], -c[1]) * 180 / Math.PI;
    // propagate errors with the Jacobian of (fp, A, δ) with respect to (c0, c1, c2)
    const J = [[1, 0, 0], [0, c[1] / A, c[2] / A], [0, c[2] / (A * A) * 180 / Math.PI, -c[1] / (A * A) * 180 / Math.PI]];
    const err = J.map(row => Math.sqrt(row.reduce((s, ji, j) => s + row.reduce((t, jk, k) => t + ji * cov[j][k] * jk, 0), 0)));
    return { fp: c[0], A, dlt, err };
  }
  function inv3(m) {
    const [a, b, c] = m[0], [d, e, f] = m[1], [g, h, i] = m[2];
    const A = e * i - f * h, B = -(d * i - f * g), C = d * h - e * g, det = a * A + b * B + c * C;
    return [[A, -(b * i - c * h), b * f - c * e], [B, a * i - c * g, -(a * f - c * d)], [C, -(a * h - b * g), a * e - b * d]].map(r => r.map(v => v / det));
  }
  const chi2 = p => data.ph.reduce((s, x, i) => s + ((data.y[i] - model(x, p)) / D.noise) ** 2, 0);

  Lab.sliders($('ft-guess'), [
    ['fp', 'Mean planet flux f_p', 0, 400, 1, v => v.toFixed(0) + ' ppm'],
    ['A', 'Semi-amplitude A', 0, 300, 1, v => v.toFixed(0) + ' ppm'],
    ['dlt', 'Hotspot offset δ', -60, 60, 1, v => (v > 0 ? '+' : '') + v.toFixed(0) + '°'],
  ], G, draw);
  Lab.sliders($('ft-data'), [
    ['noise', 'Noise per point', 20, 300, 5, v => v.toFixed(0) + ' ppm'],
    ['n', 'Number of points', 50, 1000, 10, v => v.toFixed(0)],
  ], D, () => { newData(); draw(); });
  $('ft-new').addEventListener('click', () => { D.seed++; newData(); draw(); });
  $('ft-best').addEventListener('click', () => { showBest = !showBest; $('ft-best').textContent = showBest ? 'Hide the best fit' : 'Show the best fit'; draw(); });
  $('ft-truth').addEventListener('click', () => { showTruth = !showTruth; $('ft-truth').textContent = showTruth ? 'Hide the true values' : 'Reveal the true values'; draw(); });

  function draw() {
    const nu = data.ph.length - 3, c2 = chi2(G), cb = chi2(best);
    const xs = []; for (let i = 0; i <= 400; i++) xs.push(i / 400);
    const [ctx, W, H] = Lab.fit($('ft-plot'), w => (w < 560 ? 1.15 : 0.62));
    ctx.clearRect(0, 0, W, H);
    const wide = W >= 720, mw = wide ? W * 0.64 : W;
    const hTop = wide ? H * 0.66 : H * 0.42, hRes = wide ? H - hTop : H * 0.22;
    const ys = data.y, lo = Math.min(...ys), hi = Math.max(...ys), pad = (hi - lo) * 0.08;
    const f = Lab.frame(ctx, { x: 0, y: 0, w: mw, h: hTop }, { x0: 0, x1: 1, y0: lo - pad, y1: hi + pad, ylabel: 'planet flux (ppm)', xlabel: '', padB: 22, title: 'Data and models', yfmt: v => v.toFixed(0) });
    f.clip();
    Lab.dots(ctx, f, data.ph, data.y, 'rgba(200,210,240,0.45)', 1.6);
    if (showTruth) Lab.line(ctx, f, xs, xs.map(x => model(x, truth)), '#5ee6a8', 1.6, [5, 4]);
    if (showBest) Lab.line(ctx, f, xs, xs.map(x => model(x, best)), '#6cb8ff', 1.8);
    Lab.line(ctx, f, xs, xs.map(x => model(x, G)), '#ffd36e', 2.2, null, true);
    ctx.restore();
    let lx = f.L + 8; Lab.label(ctx, 'your model', lx, f.T + 16, '#ffd36e');
    if (showBest) Lab.label(ctx, 'best fit', lx + 92, f.T + 16, '#6cb8ff');
    if (showTruth) Lab.label(ctx, 'truth', lx + (showBest ? 164 : 92), f.T + 16, '#5ee6a8');

    // residuals
    const res = data.ph.map((x, i) => data.y[i] - model(x, G)), rm = Math.max(3 * D.noise, ...res.map(Math.abs));
    const g = Lab.frame(ctx, { x: 0, y: hTop, w: mw, h: hRes }, { x0: 0, x1: 1, y0: -rm, y1: rm, xlabel: 'orbital phase (eclipse at 0.5)', ylabel: 'residual', padT: 6, yfmt: v => v.toFixed(0), yticks: [-Math.round(rm / 2), 0, Math.round(rm / 2)] });
    g.clip(); Lab.dots(ctx, g, data.ph, res, 'rgba(255,211,110,0.55)', 1.4);
    ctx.strokeStyle = 'rgba(255,255,255,0.3)'; ctx.beginPath(); ctx.moveTo(g.L, g.ty(0)); ctx.lineTo(g.R, g.ty(0)); ctx.stroke(); ctx.restore();

    // chi-squared landscape over (A, δ), with f_p held at your value
    const box = wide ? { x: mw + 12, y: 0, w: W - mw - 12, h: H } : { x: 0, y: hTop + hRes + 8, w: W, h: H - hTop - hRes - 8 };
    const nA = 46, nD = 46, Amax = 300, grid = new Float64Array(nA * nD);
    let gmin = Infinity;
    for (let j = 0; j < nD; j++) for (let i = 0; i < nA; i++) {
      const p = { fp: G.fp, A: Amax * i / (nA - 1), dlt: 60 - 120 * j / (nD - 1) };
      const v = chi2(p); grid[j * nA + i] = v; if (v < gmin) gmin = v;
    }
    const map = grid.map(v => Math.log10(1 + (v - gmin)));
    const h = Lab.frame(ctx, box, { x0: 0, x1: Amax, y0: -60, y1: 60, xlabel: 'A (ppm)', ylabel: 'δ (°)', title: 'χ² landscape (f_p fixed)', padL: 44, yfmt: v => v.toFixed(0), xfmt: v => v.toFixed(0) });
    const mx = Math.max(...map);
    Lab.image(ctx, map, nA, nD, { x: h.L, y: h.T, w: h.R - h.L, h: h.B - h.T }, 0, mx, 'ice');
    const mark = (A, dl, col, r) => { ctx.fillStyle = col; ctx.strokeStyle = '#05070f'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.arc(h.tx(A), h.ty(dl), r, 0, 7); ctx.fill(); ctx.stroke(); };
    if (showBest) mark(best.A, best.dlt, '#6cb8ff', 5);
    if (showTruth) mark(truth.A, truth.dlt, '#5ee6a8', 4);
    mark(G.A, G.dlt, '#ffd36e', 5);

    const R = {
      'Your χ²': c2.toFixed(1), 'Reduced χ²ᵥ': (c2 / nu).toFixed(2), 'Best possible χ²': cb.toFixed(1), 'Δχ² from best': (c2 - cb).toFixed(1),
    };
    if (showBest) Object.assign(R, { 'Best f_p': `${best.fp.toFixed(0)} ± ${best.err[0].toFixed(0)}`, 'Best A': `${best.A.toFixed(0)} ± ${best.err[1].toFixed(0)}`, 'Best δ': `${best.dlt.toFixed(1)} ± ${best.err[2].toFixed(1)}°`, 'Eclipse depth f_p + A cos δ': (best.fp + best.A * Math.cos(best.dlt * Math.PI / 180)).toFixed(0) + ' ppm' });
    if (showTruth) Object.assign(R, { 'True f_p, A, δ': `${truth.fp}, ${truth.A}, ${truth.dlt}°` });
    Lab.readouts($('ft-read'), R);
    const dc = c2 - cb;
    $('ft-verdict').textContent = dc < 3.53 ? 'Inside the 1σ region of the best fit (Δχ² < 3.53 for three parameters): as good as the data allow.' : dc < 14.16 ? 'Close: inside the 3σ region (Δχ² < 14.2). Nudge the sliders to lower χ².' : 'Still far from the best fit. Watch the residuals: any pattern left in them is signal you have not modelled.';
  }

  Lab.onResize(draw);
  newData(); draw();
})();
