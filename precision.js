/* Timing-precision calculator: Carter et al. (2008) mid-transit uncertainty for a trapezoidal transit,
   inflated by a red-noise factor and combined over several transits. */
(() => {
  const root = document.getElementById('precision');
  if (!root) return;
  const $ = id => document.getElementById(id);
  const S = { mmag: 2, cad: 60, depth: 1.4, tau: 22, T14: 180, beta: 2.5, N: 1 };
  const PRE = {
    'WASP-12b example': { mmag: 2, cad: 60, depth: 1.4, tau: 22, T14: 180, beta: 2.5, N: 1 },
    'Same, white noise only': { beta: 1 },
    'Small telescope, 2 min cadence': { mmag: 4, cad: 120, beta: 3 },
  };
  const mmag2flux = m => m * Math.log(10) / 2.5 / 1000;
  const sigTc = (o, cadSec) => {                       // minutes
    const s = mmag2flux(o.mmag), d = o.depth / 100, dt = (cadSec ?? o.cad) / 60;
    return s / d * Math.sqrt(o.tau * dt / 2);
  };

  const ctl = Lab.sliders($('pr-ctrls'), [
    ['mmag', 'Scatter per point σ', 0.5, 10, 0.1, v => v.toFixed(1) + ' mmag'],
    ['cad', 'Cadence Δt', 5, 300, 5, v => v + ' s'],
    ['depth', 'Transit depth δ', 0.2, 3, 0.05, v => v.toFixed(2) + ' %'],
    ['tau', 'Ingress duration τ', 5, 45, 1, v => v + ' min'],
    ['T14', 'Total duration T₁₄', 40, 300, 5, v => v + ' min'],
    ['beta', 'Red-noise factor β', 1, 4, 0.1, v => '×' + v.toFixed(1)],
    ['N', 'Transits combined', 1, 10, 1, v => v],
  ], S, draw);
  const pres = $('pr-presets');
  Object.entries(PRE).forEach(([name, p]) => {
    const b = document.createElement('button'); b.type = 'button'; b.textContent = name;
    b.addEventListener('click', () => { ctl.setAll(Object.assign({}, PRE['WASP-12b example'], p)); draw(); }); pres.appendChild(b);
  });

  function draw() {
    const w = sigTc(S), red = w * S.beta, comb = red / Math.sqrt(S.N);
    const s = mmag2flux(S.mmag), d = S.depth / 100, T = S.T14 - S.tau, Gam = 60 / S.cad, Q = Math.sqrt(Gam * T) * d / s;
    Lab.readouts($('pr-read'), {
      'σ(T_c), white noise': `${w.toFixed(2)} min = ${(w * 60).toFixed(0)} s`,
      'With red noise (× β)': `${red.toFixed(2)} min`,
      [`Combined over ${S.N} transit${S.N > 1 ? 's' : ''}`]: `${comb.toFixed(2)} min`,
      'Signal-to-noise Q': Q.toFixed(0),
      'Points in each ingress': Math.round(S.tau * Gam),
    });
    $('pr-verdict').textContent = comb <= 1 ? 'At or better than the draft\'s target of σ(T_c) ≈ 1 min.'
      : comb < 2 ? 'Between 1 and 2 minutes: above the draft\'s 1-minute target.' : 'Worse than 2 minutes: well above the 1-minute target, so the point carries little weight in the fit.';

    const [ctx, W, H] = Lab.fit($('pr-plot'), w => (w < 560 ? 0.8 : 0.45));
    ctx.clearRect(0, 0, W, H);
    const cads = []; for (let c = 5; c <= 300; c += 5) cads.push(c);
    const white = cads.map(c => sigTc(S, c)), rn = white.map(v => v * S.beta / Math.sqrt(S.N));
    const ymax = Math.max(...rn, 2.2) * 1.1;
    const f = Lab.frame(ctx, { x: 0, y: 0, w: W, h: H }, { x0: 0, x1: 300, y0: 0, y1: ymax, xlabel: 'cadence Δt (s)', ylabel: 'σ(T_c)  (minutes)', yfmt: v => v.toFixed(1), xfmt: v => v.toFixed(0) });
    f.clip();
    ctx.strokeStyle = 'rgba(255,211,110,0.7)'; ctx.setLineDash([3, 4]); ctx.beginPath(); ctx.moveTo(f.L, f.ty(1)); ctx.lineTo(f.R, f.ty(1)); ctx.stroke(); ctx.setLineDash([]);
    Lab.line(ctx, f, cads, white, 'rgba(108,184,255,0.9)', 1.6, [5, 4]);
    Lab.line(ctx, f, cads, rn, '#ff9e5e', 2.2, null, true);
    ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(f.tx(S.cad), f.ty(comb), 5, 0, 7); ctx.fill();
    ctx.restore();
    Lab.label(ctx, 'white noise, one transit', f.L + 8, f.T + 16, '#6cb8ff');
    Lab.label(ctx, `× β${S.N > 1 ? ' ÷ √N' : ''}`, f.L + 210, f.T + 16, '#ff9e5e');
    Lab.label(ctx, 'draft target ≈ 1 min', f.R - 6, f.ty(1) - 6, 'rgba(255,211,110,0.9)', 'right');
  }
  Lab.onResize(draw);
  draw();
})();
