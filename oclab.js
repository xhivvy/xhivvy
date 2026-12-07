/* O−C explorer: synthetic WASP-12b-like mid-transit times, fitted with linear, decay and apsidal models.
   Everything here is simulated; only the reference ephemeris and the Q'* inputs come from the literature. */
(() => {
  const root = document.getElementById('oclab');
  if (!root || !window.TModels) return;
  const $ = id => document.getElementById(id), TM = window.TModels;
  // reference ephemeris (Nediyedath et al. 2023) used only to place epochs in time
  const T0 = 2454508.97923, P = 1.09141935, Pmin = P * 1440;
  const yearOf = E => 2008 + (T0 + E * P - 2454466.5) / 365.25;           // JD 2454466.5 = 2008 Jan 1.0
  const epochOfJD = jd => Math.round((jd - T0) / P);
  const E27 = epochOfJD(2461473.5 + 3 / 24);                               // 9 March 2027, 03:00 UT (assumed date)
  const MSYR = 1000 * 365.25 * 86400;                                       // dimensionless dP/dt -> ms per year
  const S = { dpdt: -29, noise: 1, end: 2026, per: 12, A: 2.5, prec: 14, s27: 1.0, seed: 3 };
  let truth = 'decay', show = { lin: true, dec: true, aps: true }, added = false, data, fits, pt27;

  const truthAt = E => {
    if (truth === 'decay') return 0.5 * (S.dpdt / MSYR) * Pmin * E * E;    // ½ (dP/dE) E², minutes
    if (truth === 'aps') { const wd = 2 * Math.PI * P / (S.prec * 365.25); return -S.A * Math.cos(wd * E + 1.0); }
    return 0;
  };

  function simulate() {
    const r = Lab.rng(S.seed * 9973 + 17), E = [], y = [], s = [];
    for (let yr = 2008; yr <= S.end; yr++) {
      // WASP-12 season: roughly November to March
      const a = yr === 2008 ? epochOfJD(2454508.9) : epochOfJD(2454466.5 + (yr - 2008) * 365.25 - 61);
      const b = epochOfJD(2454466.5 + (yr - 2008) * 365.25 + 90);
      for (let k = 0; k < S.per; k++) {
        const e = Math.round(a + (b - a) * r.u()), sig = S.noise * (0.5 + 1.5 * r.u());
        E.push(e); s.push(sig); y.push(truthAt(e) + sig * r.n());
      }
    }
    data = { E, y, s };
    const r2 = Lab.rng(S.seed * 31 + 5);
    pt27 = { E: E27, s: S.s27, y: truthAt(E27) + S.s27 * r2.n() };
  }
  function fitAll() {
    const { E, y, s } = data, n = E.length;
    const lin = TM.linear(E, y, s), dec = TM.quadratic(E, y, s), aps = TM.apsidal(E, y, s, P);
    const bics = { lin: TM.bic(lin.chi2, 2, n), dec: TM.bic(dec.chi2, 3, n), aps: TM.bic(aps.chi2, 5, n) };
    const bmin = Math.min(...Object.values(bics));
    // linear prediction uncertainty at an epoch
    lin.sigmaAt = e => { const r = [1, e / 1000]; let v = 0; for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) v += r[a] * lin.cov[a][b] * r[b]; return Math.sqrt(v); };
    fits = { lin, dec, aps, bics, bmin, n };
  }

  function draw() {
    const { lin, dec, aps } = fits;
    const [ctx, W, H] = Lab.fit($('oc-plot'), w => (w < 560 ? 0.9 : 0.5));
    ctx.clearRect(0, 0, W, H);
    const res = data.E.map((e, i) => data.y[i] - lin.at(e));
    const x1 = Math.max(2028, S.end + 1.5);
    const curveE = []; for (let e = 0; e <= epochOfJD(2454466.5 + (x1 - 2008) * 365.25); e += 20) curveE.push(e);
    const curves = [];
    if (show.dec) curves.push([curveE.map(e => dec.at(e) - lin.at(e)), '#ff9e5e', 'decay (k = 3)']);
    if (show.aps) curves.push([curveE.map(e => aps.at(e) - lin.at(e)), '#b18cff', 'apsidal (k = 5)']);
    const all = res.concat(...curves.map(c => c[0])); if (added) all.push(pt27.y - lin.at(E27));
    let lo = Math.min(...all, -2), hi = Math.max(...all, 2); const pad = (hi - lo) * 0.12; lo -= pad; hi += pad;
    lo = Math.max(lo, -40); hi = Math.min(hi, 40);
    const f = Lab.frame(ctx, { x: 0, y: 0, w: W, h: H }, { x0: 2007.5, x1, y0: lo, y1: hi, xlabel: 'year', ylabel: 'O − C (minutes, relative to the best linear fit)', xfmt: v => v.toFixed(0), yfmt: v => v.toFixed(0) });
    f.clip();
    // 2027 window
    ctx.fillStyle = 'rgba(255,211,110,0.06)'; ctx.fillRect(f.tx(2027), f.T, f.tx(2027.4) - f.tx(2027), f.B - f.T);
    if (show.lin) { ctx.strokeStyle = 'rgba(108,184,255,0.9)'; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(f.L, f.ty(0)); ctx.lineTo(f.R, f.ty(0)); ctx.stroke(); }
    else { ctx.strokeStyle = 'rgba(255,255,255,0.15)'; ctx.setLineDash([3, 4]); ctx.beginPath(); ctx.moveTo(f.L, f.ty(0)); ctx.lineTo(f.R, f.ty(0)); ctx.stroke(); ctx.setLineDash([]); }
    const yrs = curveE.map(yearOf);
    curves.forEach(([v, col]) => Lab.line(ctx, f, yrs, v, col, 2, null, true));
    // data with error bars
    data.E.forEach((e, i) => {
      const X = f.tx(yearOf(e)), Y = f.ty(res[i]);
      ctx.strokeStyle = 'rgba(200,210,240,0.25)'; ctx.beginPath(); ctx.moveTo(X, f.ty(res[i] + data.s[i])); ctx.lineTo(X, f.ty(res[i] - data.s[i])); ctx.stroke();
      ctx.fillStyle = 'rgba(220,228,250,0.75)'; ctx.fillRect(X - 1.6, Y - 1.6, 3.2, 3.2);
    });
    // predictions at the 2027 epoch
    const X27 = f.tx(yearOf(E27));
    const preds = [['lin', 0, lin.sigmaAt(E27), '#6cb8ff'], ['dec', dec.at(E27) - lin.at(E27), dec.sigmaAt(E27), '#ff9e5e']];
    preds.forEach(([k, v, s, col], j) => {
      if (!show[k]) return;
      const X = X27 + (j ? 7 : -7);
      ctx.strokeStyle = col; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(X, f.ty(v + s)); ctx.lineTo(X, f.ty(v - s)); ctx.stroke();
      ctx.fillStyle = col; ctx.beginPath(); ctx.arc(X, f.ty(v), 3.5, 0, 7); ctx.fill();
    });
    if (added) {
      const v = pt27.y - lin.at(E27), Y = f.ty(v);
      ctx.strokeStyle = '#5ee6a8'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(X27, f.ty(v + pt27.s)); ctx.lineTo(X27, f.ty(v - pt27.s)); ctx.stroke();
      star(ctx, X27, Y, 8, '#5ee6a8');
    }
    ctx.restore();
    let lx = f.L + 8; const leg = [['data', 'rgba(220,228,250,0.85)']];
    if (show.lin) leg.push(['linear (k = 2)', '#6cb8ff']); curves.forEach(c => leg.push([c[2], c[1]])); if (added) leg.push(['your 2027 point', '#5ee6a8']);
    leg.forEach(([t, c]) => { Lab.label(ctx, t, lx, f.T + 16, c); ctx.font = Lab.FONT; lx += ctx.measureText(t).width + 22; });
    Lab.label(ctx, 'Mar 2027', X27, f.B - 6, 'rgba(255,211,110,0.9)', 'center');
    readouts();
  }
  function star(ctx, x, y, r, col) {
    ctx.fillStyle = col; ctx.beginPath();
    for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * 0.45 : r; ctx[i ? 'lineTo' : 'moveTo'](x + rr * Math.cos(a), y + rr * Math.sin(a)); }
    ctx.closePath(); ctx.fill(); ctx.strokeStyle = '#05070f'; ctx.lineWidth = 1; ctx.stroke();
  }

  // Q'* from dP/dt (Patra et al. 2017, eq. 14) with Mp/M* = 9.9e-4 and a/R* = 3.097 as used there
  const Qstar = r => -(27 * Math.PI / 2) * 9.9e-4 * Math.pow(1 / 3.097, 5) / r;

  function readouts() {
    const { lin, dec, aps, bics, bmin, n } = fits;
    const rows = [['lin', 'Linear', lin.chi2, 2], ['dec', 'Orbital decay', dec.chi2, 3], ['aps', 'Apsidal precession', aps.chi2, 5]];
    $('oc-table').innerHTML = '<table><thead><tr><th>Model</th><th>k</th><th>χ²</th><th>BIC</th><th>ΔBIC</th></tr></thead><tbody>' +
      rows.map(([k, name, c2, kk]) => `<tr${bics[k] === bmin ? ' class="best"' : ''}><td>${name}${bics[k] === bmin ? ' ✓' : ''}</td><td class="num">${kk}</td><td class="num">${c2.toFixed(1)}</td><td class="num">${bics[k].toFixed(1)}</td><td class="num">${(bics[k] - bmin).toFixed(1)}</td></tr>`).join('') + '</tbody></table>';
    const r = dec.dPdE / Pmin, re = dec.dPdE_err / Pmin;
    const R = {
      'Mid-times (n)': n,
      'Fitted dP/dt': `${(r * MSYR).toFixed(1)} ± ${(re * MSYR).toFixed(1)} ms/yr`,
      "Q′★ if decay": r < 0 ? Qstar(r).toExponential(2) : 'n/a (period not shrinking)',
      'Decay − linear at Mar 2027': `${(dec.at(E27) - fits.lin.at(E27)).toFixed(1)} ± ${Math.hypot(dec.sigmaAt(E27), fits.lin.sigmaAt(E27)).toFixed(1)} min`,
    };
    if (added) {
      const v = pt27.y;
      const zl = (v - fits.lin.at(E27)) / Math.hypot(pt27.s, fits.lin.sigmaAt(E27));
      const zd = (v - dec.at(E27)) / Math.hypot(pt27.s, dec.sigmaAt(E27));
      R['2027 point vs linear'] = `${zl >= 0 ? '+' : ''}${zl.toFixed(1)}σ`;
      R['2027 point vs decay'] = `${zd >= 0 ? '+' : ''}${zd.toFixed(1)}σ`;
      $('oc-verdict').textContent = Math.abs(zd) < Math.abs(zl) && Math.abs(zl) > 2 ? 'The new point lands on the decay prediction and away from the linear one: it supports decay.'
        : Math.abs(zl) < Math.abs(zd) && Math.abs(zd) > 2 ? 'The new point lands on the linear prediction and away from the decay one: it argues against decay.'
        : 'The new point can\'t separate the two predictions at this precision. A longer baseline or a smaller error bar would.';
    } else $('oc-verdict').textContent = 'Press "Add my 2027 point" to test the predictions with one new mid-time.';
    Lab.readouts($('oc-read'), R);
  }

  function rebuild() { simulate(); fitAll(); draw(); }
  const ctl = Lab.sliders($('oc-truthctl'), [
    ['dpdt', 'True dP/dt (decay)', -60, 20, 1, v => v + ' ms/yr'],
    ['A', 'Precession amplitude', 0.5, 8, 0.1, v => v.toFixed(1) + ' min'],
    ['prec', 'Precession period', 6, 40, 1, v => v + ' yr'],
  ], S, rebuild);
  Lab.sliders($('oc-datactl'), [
    ['noise', 'Timing noise (scale)', 0.3, 3, 0.1, v => '×' + v.toFixed(1)],
    ['end', 'Baseline ends', 2012, 2026, 1, v => 'season ' + v],
    ['per', 'Mid-times per season', 2, 40, 1, v => v],
    ['s27', 'Error on the 2027 point', 0.3, 4, 0.1, v => v.toFixed(1) + ' min'],
  ], S, k => { if (k === 's27') { const r2 = Lab.rng(S.seed * 31 + 5); pt27 = { E: E27, s: S.s27, y: truthAt(E27) + S.s27 * r2.n() }; draw(); } else rebuild(); });
  Lab.buttons($('oc-truth'), [['decay', 'Orbital decay'], ['aps', 'Apsidal precession'], ['none', 'Constant period']], truth, k => { truth = k; added = false; rebuild(); });
  const tog = $('oc-show');
  [['lin', 'Linear'], ['dec', 'Decay'], ['aps', 'Apsidal']].forEach(([k, t]) => {
    const b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.classList.add('on');
    b.addEventListener('click', () => { show[k] = !show[k]; b.classList.toggle('on', show[k]); draw(); }); tog.appendChild(b);
  });
  $('oc-add').addEventListener('click', () => { added = !added; $('oc-add').textContent = added ? 'Remove the 2027 point' : 'Add my 2027 point'; draw(); });
  $('oc-new').addEventListener('click', () => { S.seed++; added = false; $('oc-add').textContent = 'Add my 2027 point'; rebuild(); });
  Lab.onResize(draw);
  rebuild();
})();
