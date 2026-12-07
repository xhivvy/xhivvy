/* MCMC in action: a Metropolis sampler or an emcee-style ensemble exploring a 2D posterior. */
(() => {
  const root = document.getElementById('mcmc');
  if (!root) return;
  const $ = id => document.getElementById(id);
  const S = { step: 0.6, speed: 20, rho: 0.85, burn: 200 };
  let target = 'gauss', sampler = 'mh', running = !Lab.reduced(), rnd = Lab.rng(11);

  const X0 = -4, X1 = 4, Y0 = -4, Y1 = 6;
  const TARGETS = {
    gauss: { name: 'Correlated Gaussian', logp: (x, y) => { const r = S.rho; return -(x * x - 2 * r * x * y + y * y) / (2 * (1 - r * r)); }, mean: [0, 0] },
    banana: { name: 'Banana (curved)', logp: (x, y) => -(x * x) / 2 - ((y - x * x + 1) ** 2) / (2 * 0.35 ** 2), mean: [0, 0] },
    bimodal: { name: 'Two peaks', logp: (x, y) => { const a = Math.exp(-((x + 1.8) ** 2 + (y - 1) ** 2) / (2 * 0.45 ** 2)), b = Math.exp(-((x - 1.8) ** 2 + (y - 1) ** 2) / (2 * 0.45 ** 2)); return Math.log(a + b + 1e-300); }, mean: [0, 1] },
  };
  const lp = (x, y) => TARGETS[target].logp(x, y);

  // chain state
  let chain, walkers, tried, accepted, tauCache = NaN, tauAt = 0;
  const MAXS = 150000;   // stop after this many samples to keep things quick
  function reset() {
    rnd = Lab.rng(Math.floor(Math.random() * 1e9));
    chain = { x: [], y: [] }; tried = 0; accepted = 0; tauCache = NaN; tauAt = 0;
    const start = [-3.2, 4.8];
    walkers = sampler === 'mh' ? [{ x: start[0], y: start[1], l: lp(start[0], start[1]) }]
      : Array.from({ length: 16 }, () => { const x = start[0] + 0.3 * rnd.n(), y = start[1] + 0.3 * rnd.n(); return { x, y, l: lp(x, y) }; });
    density = null;
  }
  function stepOnce() {
    if (sampler === 'mh') {
      const w = walkers[0], xn = w.x + S.step * rnd.n(), yn = w.y + S.step * rnd.n(), ln = lp(xn, yn);
      tried++; if (Math.log(rnd.u()) < ln - w.l) { w.x = xn; w.y = yn; w.l = ln; accepted++; }
      chain.x.push(w.x); chain.y.push(w.y);
    } else {      // Goodman & Weare stretch move, a = 2 (the default in emcee)
      const a = 2;
      walkers.forEach((w, i) => {
        let j = Math.floor(rnd.u() * (walkers.length - 1)); if (j >= i) j++;
        const o = walkers[j], z = ((a - 1) * rnd.u() + 1) ** 2 / a;
        const xn = o.x + z * (w.x - o.x), yn = o.y + z * (w.y - o.y), ln = lp(xn, yn);
        tried++; if (Math.log(rnd.u()) < Math.log(z) + ln - w.l) { w.x = xn; w.y = yn; w.l = ln; accepted++; }
        chain.x.push(w.x); chain.y.push(w.y);
      });
    }
  }

  // target density image, computed once per target
  let density = null; const NG = 90;
  function densityImg() {
    const g = new Float64Array(NG * NG); let mx = -Infinity;
    for (let j = 0; j < NG; j++) for (let i = 0; i < NG; i++) {
      const x = X0 + (X1 - X0) * (i + 0.5) / NG, y = Y1 - (Y1 - Y0) * (j + 0.5) / NG, v = lp(x, y);
      g[j * NG + i] = v; if (v > mx) mx = v;
    }
    for (let k = 0; k < g.length; k++) g[k] = Math.exp(g[k] - mx);
    return g;
  }

  const stat = a => { const n = a.length; if (!n) return [NaN, NaN]; let m = 0; for (const v of a) m += v; m /= n; let s = 0; for (const v of a) s += (v - m) ** 2; return [m, Math.sqrt(s / Math.max(1, n - 1))]; };
  function tauInt(a) {    // integrated autocorrelation time, with a simple self-consistent window
    const n = a.length; if (n < 50) return NaN;
    const [m] = stat(a); let c0 = 0; for (const v of a) c0 += (v - m) ** 2; c0 /= n;
    let tau = 1;
    for (let k = 1; k < Math.min(n / 2, 400); k++) {
      let c = 0; for (let i = 0; i < n - k; i++) c += (a[i] - m) * (a[i + k] - m); c /= n * c0;
      tau += 2 * c; if (k >= 5 * tau) break;
    }
    return tau;
  }

  function hist(ctx, f, vals, lo, hi, nb, col, vertical) {
    const h = new Float64Array(nb); vals.forEach(v => { const b = Math.floor((v - lo) / (hi - lo) * nb); if (b >= 0 && b < nb) h[b]++; });
    const mx = Math.max(1, ...h); ctx.fillStyle = col;
    for (let b = 0; b < nb; b++) {
      const v = h[b] / mx;
      if (!vertical) { const x = f.L + (f.R - f.L) * b / nb, w = (f.R - f.L) / nb; ctx.fillRect(x, f.B - v * (f.B - f.T), w - 1, v * (f.B - f.T)); }
      else { const y = f.T + (f.B - f.T) * (nb - 1 - b) / nb, hh = (f.B - f.T) / nb; ctx.fillRect(f.L, y, v * (f.R - f.L), hh - 1); }
    }
  }

  function draw() {
    const [ctx, W, H] = Lab.fit($('mc-plot'), w => (w < 560 ? 1.35 : 0.68));
    ctx.clearRect(0, 0, W, H);
    const wide = W >= 720, cw = wide ? W * 0.58 : W, chH = wide ? H : H * 0.62;
    const n = chain.x.length, nb = sampler === 'mh' ? S.burn : S.burn * walkers.length;
    const kx = chain.x.slice(Math.min(nb, n)), ky = chain.y.slice(Math.min(nb, n));
    const top = chH * 0.2, side = cw * 0.2;

    // marginals
    const fx = Lab.frame(ctx, { x: 0, y: 0, w: cw - side, h: top }, { x0: X0, x1: X1, y0: 0, y1: 1, padB: 2, padT: 18, title: 'Corner plot (after burn-in)', xticks: [], yticks: [] });
    hist(ctx, fx, kx, X0, X1, 40, 'rgba(255,211,110,0.75)', false);
    const fy = Lab.frame(ctx, { x: cw - side, y: top, w: side, h: chH - top }, { x0: 0, x1: 1, y0: Y0, y1: Y1, padL: 4, xticks: [], yticks: [] });
    hist(ctx, fy, ky, Y0, Y1, 40, 'rgba(255,211,110,0.75)', true);

    // joint panel
    const f = Lab.frame(ctx, { x: 0, y: top, w: cw - side, h: chH - top }, { x0: X0, x1: X1, y0: Y0, y1: Y1, xlabel: 'parameter θ₁', ylabel: 'parameter θ₂', padT: 4 });
    density = density || densityImg();
    ctx.globalAlpha = 0.85; Lab.image(ctx, density, NG, NG, { x: f.L, y: f.T, w: f.R - f.L, h: f.B - f.T }, 0, 1, 'ice'); ctx.globalAlpha = 1;
    f.clip();
    const show = Math.min(n, 4000), s0 = n - show;
    ctx.fillStyle = 'rgba(255,211,110,0.35)';
    for (let i = s0; i < n; i++) { if (i < nb) continue; ctx.fillRect(f.tx(chain.x[i]) - 1, f.ty(chain.y[i]) - 1, 2, 2); }
    if (sampler === 'mh') {
      const tail = Math.min(n, 60); const xs = chain.x.slice(n - tail), ys = chain.y.slice(n - tail);
      Lab.line(ctx, f, xs, ys, 'rgba(255,255,255,0.7)', 1.2);
    }
    walkers.forEach(w => { ctx.fillStyle = '#ff6b81'; ctx.beginPath(); ctx.arc(f.tx(w.x), f.ty(w.y), sampler === 'mh' ? 5 : 3.5, 0, 7); ctx.fill(); });
    ctx.restore();

    // trace plots
    const tb = wide ? { x: cw + 12, w: W - cw - 12 } : { x: 0, w: W };
    const ty0 = wide ? 0 : chH + 6, th = wide ? H / 2 : (H - chH - 6) / 2;
    const steps = sampler === 'mh' ? n : Math.floor(n / walkers.length);
    const trace = (arr, lo, hi, y, lab) => {
      const g = Lab.frame(ctx, { x: tb.x, y, w: tb.w, h: th }, { x0: 0, x1: Math.max(10, steps), y0: lo, y1: hi, ylabel: lab, xlabel: y > ty0 ? 'step' : '', title: y === ty0 ? 'Trace plots' : '', padL: 40, padB: y > ty0 ? 34 : 18, xfmt: v => v >= 1000 ? (v / 1000) + 'k' : v.toFixed(0), yfmt: v => v.toFixed(0) });
      g.clip();
      if (S.burn) { ctx.fillStyle = 'rgba(255,107,129,0.08)'; ctx.fillRect(g.L, g.T, g.tx(Math.min(S.burn, Math.max(10, steps))) - g.L, g.B - g.T); }
      const stride = sampler === 'mh' ? 1 : walkers.length, cap = 3000, every = Math.max(1, Math.floor(steps / cap));
      for (let w = 0; w < (sampler === 'mh' ? 1 : Math.min(6, walkers.length)); w++) {
        const xs = [], ys = [];
        for (let s = 0; s < steps; s += every) { xs.push(s); ys.push(arr[s * stride + w]); }
        Lab.line(ctx, g, xs, ys, sampler === 'mh' ? 'rgba(108,184,255,0.9)' : `hsla(${200 + w * 25},80%,70%,0.6)`, 1);
      }
      ctx.restore();
    };
    trace(chain.x, X0, X1, ty0, 'θ₁'); trace(chain.y, Y0, Y1, ty0 + th, 'θ₂');

    const [mx, sx] = stat(kx), [my, sy] = stat(ky);
    const now = performance.now();
    if (sampler === 'mh' && (now - tauAt > 600 || !running)) { tauCache = tauInt(kx.slice(-5000)); tauAt = now; }
    const tau = sampler === 'mh' ? tauCache : NaN;
    Lab.readouts($('mc-read'), {
      'Steps': steps.toLocaleString(),
      'Acceptance rate': tried ? (100 * accepted / tried).toFixed(0) + ' %' : '–',
      'θ₁ (mean ± sd)': isNaN(mx) ? '–' : `${mx.toFixed(2)} ± ${sx.toFixed(2)}`,
      'θ₂ (mean ± sd)': isNaN(my) ? '–' : `${my.toFixed(2)} ± ${sy.toFixed(2)}`,
      'Autocorrelation time': sampler === 'mh' ? (isNaN(tau) ? '–' : tau.toFixed(0) + ' steps') : 'per walker; see emcee page',
      'Effective samples': sampler === 'mh' && !isNaN(tau) ? Math.round(kx.length / tau).toLocaleString() : '–',
    });
    const acc = tried ? accepted / tried : 0;
    $('mc-note').textContent = sampler !== 'mh' ? 'The ensemble proposes moves along lines between walkers, so it adapts to the shape of the posterior without a step size to tune.'
      : acc > 0.6 ? 'Acceptance is high because the steps are tiny: the chain crawls and successive samples are strongly correlated. Increase the step size.'
      : acc < 0.12 && n > 50 ? 'Most proposals are rejected: the steps are too big and the chain sits still. Decrease the step size.'
      : 'A healthy acceptance rate (roughly 20 to 50 %). Watch how long the trace plots take to forget the starting point: that is the burn-in.';
  }

  let raf = 0;
  function loop() {
    if (running && document.visibilityState !== 'hidden') {
      for (let i = 0; i < S.speed && chain.x.length < MAXS; i++) stepOnce();
      if (chain.x.length >= MAXS) { setRun(false); draw(); $('mc-note').textContent = 'Reached 150,000 samples. Press Reset to start a new chain.'; return; }
      draw();
    }
    raf = running ? requestAnimationFrame(loop) : 0;
  }
  const play = $('mc-play');
  const setRun = r => { running = r; play.textContent = r ? 'Pause' : 'Run'; if (r && !raf) raf = requestAnimationFrame(loop); };
  play.addEventListener('click', () => setRun(!running));
  $('mc-reset').addEventListener('click', () => { reset(); draw(); });
  $('mc-burst').addEventListener('click', () => { for (let i = 0; i < 2000 && chain.x.length < MAXS; i++) stepOnce(); draw(); });

  Lab.sliders($('mc-ctrls'), [
    ['step', 'Proposal step size (Metropolis)', 0.02, 4, 0.02, v => v.toFixed(2)],
    ['speed', 'Steps per frame', 1, 200, 1, v => v.toFixed(0)],
    ['burn', 'Burn-in to discard', 0, 2000, 50, v => v.toFixed(0) + ' steps'],
    ['rho', 'Correlation ρ (Gaussian)', -0.95, 0.95, 0.05, v => v.toFixed(2)],
  ], S, k => { if (k === 'rho' && target === 'gauss') { reset(); } draw(); });
  Lab.buttons($('mc-target'), Object.entries(TARGETS).map(([k, v]) => [k, v.name]), target, k => { target = k; reset(); draw(); });
  Lab.buttons($('mc-sampler'), [['mh', 'Metropolis–Hastings'], ['ens', 'Ensemble (emcee-style)']], sampler, k => { sampler = k; reset(); draw(); });

  if ('IntersectionObserver' in window) new IntersectionObserver(es => { if (!es[0].isIntersecting && running) { setRun(false); root.dataset.autopaused = '1'; } else if (es[0].isIntersecting && root.dataset.autopaused) { delete root.dataset.autopaused; setRun(true); } }).observe(root);
  Lab.onResize(draw);
  reset(); draw(); setRun(running);
})();
