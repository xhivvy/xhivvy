/* Two animations for the transit-timing project:
   (a) a transit light curve building up point by point, then a χ² scan for the mid-time T_c;
   (b) orbital decay vs an apsidal-precession model fitted to the same early data, extrapolated until they diverge.
   All data are simulated. Shape parameters are WASP-12b-like and illustrative. */
(() => {
  const reduced = Lab.reduced ? Lab.reduced() : window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- (a) transit forming ---------- */
  (() => {
    const cv = document.getElementById('an-transit');
    if (!cv) return;
    const P = 1.0914 * 24 * 60;                    // minutes
    const k = 0.118, b = 0.2, aR = 3.097;          // k from depth 1.4 %; b illustrative; a/R* from Patra et al. (2017)
    const u1 = 0.3, u2 = 0.2;                      // quadratic limb darkening, illustrative
    const sig = 0.0018, cad = 1;                   // ≈ 2 mmag per 60 s point (assumed)
    const t0true = 0.6;                            // true mid-time offset (minutes) hidden from the fit
    const tA = -130, tB = 130;
    const I = mu => 1 - u1 * (1 - mu) - u2 * (1 - mu) ** 2, Inorm = 1 - u1 / 3 - u2 / 6;
    const zOf = t => { const ph = 2 * Math.PI * t / P; return Math.hypot(aR * Math.sin(ph), b * Math.cos(ph)); };
    const xOf = t => aR * Math.sin(2 * Math.PI * t / P);
    function overlap(z, p) {                       // area of overlap of unit circle and circle radius p at separation z
      if (z >= 1 + p) return 0;
      if (z <= 1 - p) return Math.PI * p * p;
      const k0 = Math.acos((p * p + z * z - 1) / (2 * p * z)), k1 = Math.acos((1 - p * p + z * z) / (2 * z));
      return p * p * k0 + k1 - 0.5 * Math.sqrt(Math.max(0, 4 * z * z - (1 + z * z - p * p) ** 2));
    }
    const flux = t => { const z = zOf(t), A = overlap(z, k); if (!A) return 1; const mu = Math.sqrt(Math.max(0, 1 - Math.min(1, z) ** 2)); return 1 - A / Math.PI * I(mu) / Inorm; };

    let pts = [], seed = 7, tc = null, phase = 'build', tNow = tA, last = 0, raf = 0;
    function newData() {
      const r = Lab.rng(seed); pts = [];
      for (let t = tA; t <= tB; t += cad) pts.push([t, flux(t - t0true) + sig * r.n()]);
    }
    function scan() {                               // χ² as a function of trial mid-time, shape held fixed
      const grid = [], chi = [];
      for (let s = -6; s <= 6; s += 0.05) { let c = 0; for (const [t, f] of pts) c += ((f - flux(t - s)) / sig) ** 2; grid.push(s); chi.push(c); }
      let i0 = 0; chi.forEach((c, i) => { if (c < chi[i0]) i0 = i; });
      const cmin = chi[i0]; let lo = grid[i0], hi = grid[i0];
      for (let i = i0; i >= 0 && chi[i] - cmin <= 1; i--) lo = grid[i];
      for (let i = i0; i < chi.length && chi[i] - cmin <= 1; i++) hi = grid[i];
      return { best: grid[i0], err: (hi - lo) / 2, grid, chi, cmin };
    }
    function draw() {
      const [ctx, W, H] = Lab.fit(cv, w => (w < 560 ? 1.15 : 0.62));
      ctx.clearRect(0, 0, W, H);
      const top = Math.round(H * 0.36);
      // star and planet
      const cx = W / 2, cy = top / 2 + 4, R = top * 0.4;
      const g = ctx.createRadialGradient(cx, cy, 0, cx, cy, R);
      for (let i = 0; i <= 10; i++) { const r = i / 10, mu = Math.sqrt(1 - r * r), v = I(mu); g.addColorStop(r, `rgba(${Math.round(255 * v)},${Math.round(226 * v)},${Math.round(170 * v)},1)`); }
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, R, 0, 7); ctx.fill();
      const tp = (phase === 'build' ? tNow : tB) - t0true, px = cx + xOf(tp) * R, py = cy - b * R;
      if (Math.abs(xOf(tp)) < aR) { ctx.fillStyle = '#05070f'; ctx.strokeStyle = 'rgba(180,200,255,0.35)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(px, py, k * R, 0, 7); ctx.fill(); ctx.stroke(); }
      Lab.label(ctx, W < 560 ? 'k = Rp/R★ ≈ 0.118' : 'limb-darkened star, planet radius k = Rp/R★ ≈ 0.118', 10, 18, 'rgba(230,236,255,0.85)');
      // light curve
      const f = Lab.frame(ctx, { x: 0, y: top, w: W, h: H - top }, { x0: tA / 60, x1: tB / 60, y0: 0.977, y1: 1.007, xlabel: 'time from predicted mid-transit (hours)', ylabel: 'relative flux', yfmt: v => v.toFixed(3), xfmt: v => v.toFixed(1) });
      f.clip();
      const shown = phase === 'build' ? pts.filter(p => p[0] <= tNow) : pts;
      ctx.fillStyle = 'rgba(200,214,250,0.6)';
      shown.forEach(([t, v]) => { ctx.fillRect(f.tx(t / 60) - 1.3, f.ty(v) - 1.3, 2.6, 2.6); });
      if (tc) {
        const xs = [], ys = []; for (let t = tA; t <= tB; t += 1) { xs.push(t / 60); ys.push(flux(t - tc.best)); }
        Lab.line(ctx, f, xs, ys, '#ff9e5e', 2, null, true);
        const X = f.tx(tc.best / 60), dx = Math.max(2, f.tx((tc.best + tc.err) / 60) - X);
        ctx.fillStyle = 'rgba(94,230,168,0.18)'; ctx.fillRect(X - dx, f.T, 2 * dx, f.B - f.T);
        ctx.strokeStyle = '#5ee6a8'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(X, f.T); ctx.lineTo(X, f.B); ctx.stroke();
      } else if (phase === 'build') {
        ctx.strokeStyle = 'rgba(255,211,110,0.6)'; ctx.setLineDash([3, 4]); ctx.beginPath(); ctx.moveTo(f.tx(tNow / 60), f.T); ctx.lineTo(f.tx(tNow / 60), f.B); ctx.stroke(); ctx.setLineDash([]);
      }
      ctx.restore();
      if (tc) Lab.label(ctx, `T_c = ${tc.best >= 0 ? '+' : ''}${tc.best.toFixed(2)} ± ${tc.err.toFixed(2)} min` + (W < 560 ? '' : `  (simulated truth +${t0true.toFixed(2)})`), f.L + 8, f.T + 16, '#5ee6a8');
      else Lab.label(ctx, `${shown.length} points (60 s cadence)`, f.L + 8, f.T + 16, 'rgba(230,236,255,0.85)');
      const ro = document.getElementById('an-transit-read');
      if (ro) Lab.readouts(ro, tc ? { 'Best T_c': `${tc.best.toFixed(2)} min`, 'σ(T_c) from Δχ² = 1': `${tc.err.toFixed(2)} min`, 'χ²_min / N': `${tc.cmin.toFixed(0)} / ${pts.length}` } : { 'Points so far': shown.length, 'Status': 'observing…' });
    }
    function step(ts) {
      if (!last) last = ts;
      const dt = Math.min(0.05, (ts - last) / 1000); last = ts;
      tNow += dt * 30;                                   // 30 minutes of transit per second of animation
      if (tNow >= tB) { phase = 'done'; tc = scan(); draw(); return; }
      draw(); raf = requestAnimationFrame(step);
    }
    function start() {
      cancelAnimationFrame(raf); newData(); tc = null; last = 0;
      if (reduced) { phase = 'done'; tNow = tB; tc = scan(); draw(); return; }
      phase = 'build'; tNow = tA; raf = requestAnimationFrame(step);
    }
    document.getElementById('an-transit-replay')?.addEventListener('click', () => { seed++; start(); });
    Lab.onResize(draw);
    // start when scrolled into view
    const io = new IntersectionObserver(es => { if (es[0].isIntersecting) { io.disconnect(); start(); } }, { threshold: 0.3 });
    newData(); phase = 'build'; tNow = tA; draw(); io.observe(cv);
  })();

  /* ---------- (b) decay vs precession ---------- */
  (() => {
    const cv = document.getElementById('an-diverge');
    if (!cv || !window.TModels) return;
    const TM = window.TModels, P = 1.09141935, Pmin = P * 1440, T0 = 2454508.97923, MSYR = 1000 * 365.25 * 86400;
    const yearOf = E => 2008 + (T0 + E * P - 2454466.5) / 365.25;
    const epochOf = yr => Math.round((2454466.5 + (yr - 2008) * 365.25 - T0) / P);
    const S = { dpdt: -29, cut: 2019, prec: 14 };
    let yNow = 2008, raf = 0, last = 0, model;

    function build() {
      const dPdE = (S.dpdt / MSYR) * Pmin, E = [], y = [], s = [];
      for (let e = 0; e <= epochOf(S.cut + 0.25); e += 25) { E.push(e); y.push(0.5 * dPdE * e * e); s.push(1); }
      const lin = TM.linear(E, y, s);
      // precession with the chosen period; amplitude, phase and the linear terms fitted to the early data
      const wdot = 2 * Math.PI * P / (S.prec * 365.25), fa = TM.wls(E.map(e => [1, e / 1000, -Math.cos(wdot * e), Math.sin(wdot * e)]), y, s);
      const [a0, a1, cc, ss] = fa.coef, A = Math.hypot(cc, ss), w0 = Math.atan2(ss, cc);
      const aps = { A, years: S.prec, at: e => a0 + a1 * e / 1000 - A * Math.cos(wdot * e + w0) };
      const dec = e => 0.5 * dPdE * e * e;
      const cE = []; for (let e = 0; e <= epochOf(2031); e += 10) cE.push(e);
      model = { lin, aps, dec, E, y, cE, yrs: cE.map(yearOf), E27: epochOf(2027.19) };
    }
    function sep(yr) { const e = epochOf(yr); return model.dec(e) - model.aps.at(e); }
    function draw() {
      const [ctx, W, H] = Lab.fit(cv, w => (w < 560 ? 0.95 : 0.5));
      ctx.clearRect(0, 0, W, H);
      const { lin, aps, dec, cE, yrs } = model;
      const dv = cE.map(e => dec(e) - lin.at(e)), av = cE.map(e => aps.at(e) - lin.at(e));
      const all = dv.concat(av); let lo = Math.min(...all), hi = Math.max(...all); const pad = (hi - lo) * 0.1; lo -= pad; hi += pad;
      const f = Lab.frame(ctx, { x: 0, y: 0, w: W, h: H }, { x0: 2007.5, x1: 2031, y0: lo, y1: hi, xlabel: 'year', ylabel: 'O − C (min, vs linear fit to early data)', xfmt: v => v.toFixed(0), yfmt: v => v.toFixed(0) });
      f.clip();
      ctx.fillStyle = 'rgba(108,184,255,0.06)'; ctx.fillRect(f.L, f.T, f.tx(S.cut + 0.25) - f.L, f.B - f.T);
      ctx.fillStyle = 'rgba(255,211,110,0.07)'; ctx.fillRect(f.tx(2027), f.T, f.tx(2027.4) - f.tx(2027), f.B - f.T);
      const n = yrs.findIndex(y => y > yNow), m = n < 0 ? yrs.length : n;
      Lab.line(ctx, f, yrs.slice(0, m), dv.slice(0, m), '#ff9e5e', 2.4, null, true);
      Lab.line(ctx, f, yrs.slice(0, m), av.slice(0, m), '#b18cff', 2.2, [6, 4], true);
      model.E.forEach((e, i) => { if (yearOf(e) <= yNow) { ctx.fillStyle = 'rgba(220,228,250,0.55)'; ctx.fillRect(f.tx(yearOf(e)) - 1.4, f.ty(model.y[i] - lin.at(e)) - 1.4, 2.8, 2.8); } });
      if (yNow > 2027.2) {
        const e = model.E27, X = f.tx(yearOf(e)), a = f.ty(dec(e) - lin.at(e)), b = f.ty(aps.at(e) - lin.at(e));
        ctx.strokeStyle = '#5ee6a8'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(X, a); ctx.lineTo(X, b); ctx.stroke();
        [a, b].forEach(Y => { ctx.beginPath(); ctx.moveTo(X - 5, Y); ctx.lineTo(X + 5, Y); ctx.stroke(); });
      }
      ctx.restore();
      Lab.label(ctx, 'orbital decay (truth)', f.L + 8, f.T + 16, '#ff9e5e');
      const nar = W < 560; Lab.label(ctx, nar ? `precession, ${S.prec} yr` : `precession, ${S.prec} yr period, fitted to ≤ ${S.cut}`, nar ? f.L + 8 : f.L + 160, nar ? f.T + 34 : f.T + 16, '#b18cff');
      Lab.label(ctx, `fit window 2008–${S.cut}`, f.L + 8, f.B - 8, 'rgba(108,184,255,0.9)');
      Lab.label(ctx, `${Math.min(yNow, 2031).toFixed(1)}`, f.R - 8, nar ? f.B - 8 : f.T + 16, 'rgba(230,236,255,0.85)', 'right');
      const ro = document.getElementById('an-diverge-read');
      const rms = Math.sqrt(model.E.reduce((s, e) => s + (dec(e) - aps.at(e)) ** 2, 0) / model.E.length);
      if (ro) Lab.readouts(ro, {
        'RMS gap in fit window': `${rms.toFixed(2)} min`,
        'Precession amplitude': `${aps.A.toFixed(1)} min`,
        'Gap at Mar 2027': yNow > 2027.2 ? `${sep(2027.19).toFixed(1)} min` : '…',
        'Gap at 2031': yNow >= 2031 ? `${sep(2031).toFixed(1)} min` : '…',
      });
    }
    function step(ts) {
      if (!last) last = ts; const dt = Math.min(0.05, (ts - last) / 1000); last = ts;
      yNow += dt * 2.2;
      if (yNow >= 2031) { yNow = 2031; draw(); return; }
      draw(); raf = requestAnimationFrame(step);
    }
    function play() { cancelAnimationFrame(raf); build(); last = 0; if (reduced) { yNow = 2031; draw(); return; } yNow = 2008; raf = requestAnimationFrame(step); }
    Lab.sliders(document.getElementById('an-diverge-ctl'), [
      ['dpdt', 'True dP/dt', -60, -5, 1, v => v + ' ms/yr'],
      ['cut', 'Precession fitted to data up to', 2012, 2024, 1, v => v],
      ['prec', 'Precession period', 6, 40, 1, v => v + ' yr'],
    ], S, () => { build(); if (!raf || yNow >= 2031) { yNow = 2031; } draw(); });
    document.getElementById('an-diverge-replay')?.addEventListener('click', play);
    Lab.onResize(draw);
    build(); yNow = 2008; draw();
    const io = new IntersectionObserver(es => { if (es[0].isIntersecting) { io.disconnect(); play(); } }, { threshold: 0.3 });
    io.observe(cv);
  })();
})();
