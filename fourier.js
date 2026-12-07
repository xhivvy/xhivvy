/* Fourier & aliasing lab: sample a signal, add noise and gaps, and look at its amplitude spectrum.
   The spectrum is a direct DFT over a frequency grid, so it works with gaps (like a Lomb-Scargle periodogram). */
(() => {
  const root = document.getElementById('fourier');
  if (!root) return;
  const $ = id => document.getElementById(id);
  const S = { f1: 2.0, a1: 1.0, f2: 7.3, a2: 0.0, noise: 0.5, cad: 30, T: 10, fmax: 30, seed: 3 };
  let gaps = 'none', tick = 0;

  // cadence slider is in log steps so it covers 2 minutes to 1 day
  const cadMin = v => Math.round(2 * 10 ** (v * Math.log10(720) / 100));
  const fmtCad = m => m < 60 ? m + ' min' : m < 1440 ? (m / 60).toFixed(m % 60 ? 1 : 0) + ' h' : (m / 1440).toFixed(1) + ' d';
  S.cadS = Math.round(100 * Math.log10(S.cad / 2) / Math.log10(720));

  Lab.sliders($('fr-sig'), [
    ['f1', 'Frequency f₁', 0.1, 40, 0.1, v => v.toFixed(1) + ' / day'],
    ['a1', 'Amplitude A₁', 0, 2, 0.05, v => v.toFixed(2)],
    ['f2', 'Frequency f₂', 0.1, 40, 0.1, v => v.toFixed(1) + ' / day'],
    ['a2', 'Amplitude A₂', 0, 2, 0.05, v => v.toFixed(2)],
    ['noise', 'Noise (rms)', 0, 2, 0.05, v => v.toFixed(2)],
  ], S, schedule);
  Lab.sliders($('fr-samp'), [
    ['cadS', 'Cadence Δt', 0, 100, 1, v => fmtCad(cadMin(v))],
    ['T', 'Duration T', 0.5, 60, 0.5, v => v.toFixed(1) + ' days'],
    ['fmax', 'Plot spectrum up to', 2, 120, 1, v => v + ' / day'],
  ], S, schedule);
  Lab.buttons($('fr-gaps'), [['none', 'No gaps'], ['tess', 'TESS sectors (orbit gap)'], ['night', 'Ground-based (nights only)'], ['random', 'Random 30% missing']], gaps, k => { gaps = k; schedule(); });
  $('fr-new').addEventListener('click', () => { S.seed++; schedule(); });

  function schedule() { if (!tick) tick = requestAnimationFrame(() => { tick = 0; draw(); }); }

  function sample() {
    const dt = cadMin(S.cadS) / 1440, n = Math.min(60000, Math.floor(S.T / dt) + 1), r = Lab.rng(S.seed);
    const keep = new Uint8Array(n), y = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      const t = i * dt; let ok = true;
      if (gaps === 'tess') { const s = t % 27.4; ok = !(s > 12.7 && s < 13.7) && s < 26.4; }
      if (gaps === 'night') ok = (t % 1) < 0.33;            // eight hours a night
      if (gaps === 'random') ok = r.u() > 0.3;
      keep[i] = ok ? 1 : 0;
      y[i] = S.a1 * Math.sin(2 * Math.PI * S.f1 * t) + S.a2 * Math.sin(2 * Math.PI * S.f2 * t + 1) + S.noise * r.n();
    }
    return { dt, n, keep, y };
  }

  // amplitude spectrum by direct DFT; the phasor is advanced by recurrence, so each frequency costs N multiplications
  function spectrum(d, fmax, nf, window = false) {
    const f = new Float64Array(nf), A = new Float64Array(nf);
    let m = 0, mean = 0; for (let i = 0; i < d.n; i++) if (d.keep[i]) { m++; mean += d.y[i]; } mean /= m || 1;
    for (let k = 0; k < nf; k++) {
      const fr = fmax * k / (nf - 1), w = 2 * Math.PI * fr * d.dt, cw = Math.cos(w), sw = Math.sin(w);
      let c = 1, s = 0, re = 0, im = 0;
      for (let i = 0; i < d.n; i++) {
        if (d.keep[i]) { const v = window ? 1 : d.y[i] - mean; re += v * c; im -= v * s; }
        const c2 = c * cw - s * sw; s = s * cw + c * sw; c = c2;
      }
      f[k] = fr; A[k] = (window ? 1 : 2) * Math.hypot(re, im) / (m || 1);
    }
    return { f, A, m };
  }

  function draw() {
    const d = sample(), fs = 1 / d.dt, fN = fs / 2, nf = 900;
    const sp = spectrum(d, S.fmax, nf), win = spectrum(d, Math.min(S.fmax, 6), 400, true);
    const [ctx, W, H] = Lab.fit($('fr-plot'), w => (w < 560 ? 1.3 : 0.72));
    ctx.clearRect(0, 0, W, H);
    const h1 = H * 0.36, h2 = H * 0.42, h3 = H - h1 - h2;

    // time series: show at most the first 3 days so the samples stay visible
    const tShow = Math.min(S.T, 3), tt = [], yy = [];
    for (let i = 0; i < d.n && i * d.dt <= tShow; i++) if (d.keep[i]) { tt.push(i * d.dt); yy.push(d.y[i]); }
    const amp = S.a1 + S.a2 + 3 * S.noise + 0.2;
    const f = Lab.frame(ctx, { x: 0, y: 0, w: W, h: h1 }, { x0: 0, x1: tShow, y0: -amp, y1: amp, xlabel: 'time (days)' + (S.T > 3 ? ', first 3 days shown' : ''), ylabel: 'signal', title: 'Samples', yfmt: v => v.toFixed(1) });
    f.clip();
    const fine = [], fy = []; for (let i = 0; i <= 800; i++) { const t = tShow * i / 800; fine.push(t); fy.push(S.a1 * Math.sin(2 * Math.PI * S.f1 * t) + S.a2 * Math.sin(2 * Math.PI * S.f2 * t + 1)); }
    Lab.line(ctx, f, fine, fy, 'rgba(108,184,255,0.45)', 1.2);
    if (tt.length < 400) Lab.line(ctx, f, tt, yy, 'rgba(255,211,110,0.5)', 1);
    Lab.dots(ctx, f, tt, yy, '#ffd36e', tt.length < 200 ? 2.4 : 1.4);
    ctx.restore();
    Lab.label(ctx, 'true signal', f.L + 8, f.T + 16, 'rgba(108,184,255,0.95)'); Lab.label(ctx, 'samples', f.L + 100, f.T + 16, '#ffd36e');

    // amplitude spectrum
    const amax = Math.max(0.3, ...sp.A) * 1.15;
    const g = Lab.frame(ctx, { x: 0, y: h1, w: W, h: h2 }, { x0: 0, x1: S.fmax, y0: 0, y1: amax, xlabel: 'frequency (cycles / day)', ylabel: 'amplitude', title: 'Amplitude spectrum', yfmt: v => v.toFixed(1) });
    g.clip();
    if (fN < S.fmax) { ctx.fillStyle = 'rgba(255,107,129,0.07)'; ctx.fillRect(g.tx(fN), g.T, g.R - g.tx(fN), g.B - g.T); }
    const vline = (x, col, dash) => { if (x < 0 || x > S.fmax) return; ctx.strokeStyle = col; ctx.setLineDash(dash || []); ctx.beginPath(); ctx.moveTo(g.tx(x), g.T); ctx.lineTo(g.tx(x), g.B); ctx.stroke(); ctx.setLineDash([]); };
    vline(fN, 'rgba(255,107,129,0.8)', [5, 4]);
    [[S.f1, S.a1], [S.f2, S.a2]].forEach(([fr, a]) => { if (a > 0) vline(fr, 'rgba(94,230,168,0.55)', [2, 4]); });
    Lab.line(ctx, g, sp.f, sp.A, '#6cb8ff', 1.5, null, true);
    ctx.restore();
    Lab.label(ctx, 'Nyquist ' + fN.toFixed(1), Math.min(g.tx(Math.min(fN, S.fmax)) + 6, g.R - 90), g.T + 16, 'rgba(255,140,160,0.95)');
    Lab.label(ctx, 'true frequencies', g.L + 8, g.T + 16, 'rgba(94,230,168,0.95)');

    // spectral window: the spectrum of the sampling pattern alone
    const wmax = Math.min(S.fmax, 6);
    const h = Lab.frame(ctx, { x: 0, y: h1 + h2, w: W, h: h3 }, { x0: 0, x1: wmax, y0: 0, y1: 1.05, xlabel: 'frequency (cycles / day)', ylabel: 'window', title: 'Spectral window (sampling pattern only)', yfmt: v => v.toFixed(1), yticks: [0, 0.5, 1] });
    h.clip(); Lab.line(ctx, h, win.f, win.A, '#c792ea', 1.4); ctx.restore();

    // where should the peaks be?
    const alias = fr => { const k = Math.round(fr / fs); return Math.abs(fr - k * fs); };
    let pk = 0; for (let i = 1; i < nf; i++) if (sp.A[i] > sp.A[pk]) pk = i;
    Lab.readouts($('fr-read'), {
      'Samples kept': sp.m.toLocaleString(),
      'Sampling rate f_s': fs.toFixed(1) + ' / day',
      'Nyquist f_s / 2': fN.toFixed(1) + ' / day',
      'Resolution 1 / T': (1 / S.T).toFixed(3) + ' / day',
      'f₁ appears at': (S.f1 > fN ? alias(S.f1).toFixed(2) + ' (alias)' : S.f1.toFixed(2)) + ' / day',
      'Highest peak': sp.f[pk].toFixed(2) + ' / day',
    });
    $('fr-note').textContent = S.f1 > fN
      ? `f₁ is above the Nyquist frequency, so it folds back to |f₁ − k f_s| = ${alias(S.f1).toFixed(2)} per day. Nothing in the data alone tells you which one is real.`
      : gaps === 'night' ? 'Gaps once per day put strong side-peaks at ±1, ±2… per day around every real peak (the 1-day aliases of ground-based data). The spectral window shows them directly.'
      : gaps === 'tess' ? 'The orbit gap in each 27-day sector adds weak side-lobes near ±0.07 per day around each peak; with a short duration you will barely see them.'
      : 'Shorten the duration to see peaks broaden (resolution 1/T); lengthen the cadence until f₁ passes the Nyquist frequency to see aliasing.';
  }

  Lab.onResize(draw);
  draw();
})();
