/* CT reconstruction lab: parallel-beam projections of the Shepp-Logan phantom (computed exactly from its
   ellipses), then plain or filtered back-projection from as many angles as you choose. */
(() => {
  const root = document.getElementById('ct');
  if (!root || !window.Phantom) return;
  const $ = id => document.getElementById(id), N = 128, NB = 185, SMAX = 1.45, DS = 2 * SMAX / (NB - 1);
  const S = { angles: 12, noise: 0 };
  let filter = 'ramp', anim = null;
  const img0 = Phantom.image(N);

  // full sinogram at 1° steps over 180°
  const SINO = []; for (let a = 0; a < 180; a++) { const th = a * Math.PI / 180, row = new Float64Array(NB); for (let b = 0; b < NB; b++) row[b] = Phantom.projection(th, -SMAX + b * DS); SINO.push(row); }
  let pmax = 0; SINO.forEach(r => r.forEach(v => { if (v > pmax) pmax = v; }));

  // convolution kernels (in units of the detector spacing): Ram-Lak and Shepp-Logan
  function kernel(kind) {
    const h = new Float64Array(2 * NB - 1);
    for (let n = -(NB - 1); n <= NB - 1; n++) {
      let v;
      if (kind === 'shepp') v = -2 / (Math.PI ** 2 * DS * DS * (4 * n * n - 1));
      else v = n === 0 ? 1 / (4 * DS * DS) : n % 2 ? -1 / (Math.PI ** 2 * n * n * DS * DS) : 0;
      h[n + NB - 1] = v;
    }
    return h;
  }
  const KER = { ramp: kernel('ramp'), shepp: kernel('shepp') };

  function reconstruct() {
    const K = Math.max(1, Math.round(S.angles)), used = [], out = new Float64Array(N * N), r = Lab.rng(9);
    for (let k = 0; k < K; k++) used.push(Math.round(k * 180 / K) % 180);
    used.forEach(a => {
      const th = a * Math.PI / 180, c = Math.cos(th), s = Math.sin(th);
      let p = SINO[a];
      if (S.noise > 0) p = p.map(v => v + S.noise * 0.01 * pmax * r.n());
      let q = p;
      if (filter !== 'none') {
        const h = KER[filter]; q = new Float64Array(NB);
        for (let i = 0; i < NB; i++) { let acc = 0; for (let j = 0; j < NB; j++) acc += p[j] * h[i - j + NB - 1]; q[i] = acc * DS; }
      }
      for (let jy = 0; jy < N; jy++) {
        const y = 1 - (2 * jy + 1) / N;
        for (let ix = 0; ix < N; ix++) {
          const x = -1 + (2 * ix + 1) / N, t = (x * c + y * s + SMAX) / DS, b = Math.floor(t), f = t - b;
          if (b >= 0 && b < NB - 1) out[jy * N + ix] += q[b] * (1 - f) + q[b + 1] * f;
        }
      }
    });
    const scale = Math.PI / K; let err = 0, ref = 0, mx = 0;
    for (let i = 0; i < N * N; i++) { out[i] *= scale; if (out[i] > mx) mx = out[i]; }
    if (filter !== 'none') for (let i = 0; i < N * N; i++) { err += (out[i] - img0[i]) ** 2; ref += img0[i] ** 2; }
    return { out, used, err: filter !== 'none' ? Math.sqrt(err / ref) : NaN, mx };
  }

  function draw() {
    const rc = reconstruct();
    const [ctx, W, H] = Lab.fit($('ct-plot'), w => (w < 600 ? 3.3 : 0.38));
    ctx.clearRect(0, 0, W, H);
    const stack = W < 600, gap = 14, side = stack ? Math.min(W, H / 3 - 40) : Math.min((W - 2 * gap) / 3, H - 44);
    const at = n => stack ? [(W - side) / 2, n * (side + 34) + 20] : [n * (side + gap), 20];
    const title = (t, x, y) => { ctx.font = Lab.FONT; ctx.fillStyle = 'rgba(230,236,255,0.9)'; ctx.textAlign = 'left'; ctx.fillText(t, x, y - 7); };

    // phantom with the ray directions used
    let [x, y] = at(0); title('Object (Shepp–Logan phantom)', x, y);
    Lab.image(ctx, img0, N, N, { x, y, w: side, h: side }, 0, 1, 'gray');
    ctx.save(); ctx.beginPath(); ctx.rect(x, y, side, side); ctx.clip();
    const cx = x + side / 2, cy = y + side / 2;
    rc.used.filter((_, i) => i % Math.ceil(rc.used.length / 24) === 0).forEach(a => { const th = a * Math.PI / 180; ctx.strokeStyle = 'rgba(255,211,110,0.35)'; ctx.beginPath(); ctx.moveTo(cx - side * Math.sin(th), cy - side * Math.cos(th)); ctx.lineTo(cx + side * Math.sin(th), cy + side * Math.cos(th)); ctx.stroke(); });
    ctx.restore();

    // sinogram: rows = angle, used rows bright
    [x, y] = at(1); title('Sinogram (projections vs angle)', x, y);
    const sino = new Float64Array(180 * NB), on = new Set(rc.used);
    for (let a = 0; a < 180; a++) for (let b = 0; b < NB; b++) sino[a * NB + b] = SINO[a][b] / pmax * (on.has(a) ? 1 : 0.18);
    Lab.image(ctx, sino, NB, 180, { x, y, w: side, h: side }, 0, 1, 'inferno');
    ctx.fillStyle = 'rgba(200,210,240,0.6)'; ctx.textAlign = 'right'; ctx.fillText('detector →', x + side, y + side + 14); ctx.textAlign = 'left'; ctx.fillText('angle 0→180° ↓', x, y + side + 14);

    // reconstruction
    [x, y] = at(2); title(filter === 'none' ? 'Back-projection (no filter)' : 'Filtered back-projection', x, y);
    Lab.image(ctx, rc.out, N, N, { x, y, w: side, h: side }, 0, filter === 'none' ? rc.mx : 1, 'gray');
    [0, 1, 2].forEach(n => { const [px, py] = at(n); ctx.strokeStyle = 'rgba(160,180,255,0.25)'; ctx.strokeRect(px + 0.5, py + 0.5, side - 1, side - 1); });

    Lab.readouts($('ct-read'), {
      'Projections used': `${rc.used.length} (every ${(180 / rc.used.length).toFixed(1)}°)`,
      'Detector bins': NB,
      'Image error (rms, relative)': isNaN(rc.err) ? 'n/a without a filter' : (100 * rc.err).toFixed(1) + ' %',
      'Where the error is': 'mostly at sharp edges',
      'Rule of thumb for N × N': `≈ ${Math.round(Math.PI / 2 * N)} angles`,
    });
    $('ct-note').textContent = filter === 'none'
      ? 'Plain back-projection smears every projection back across the image, so the result is the true object blurred by a 1/r point-spread function. The ramp filter undoes that blur.'
      : rc.used.length < 20 ? 'With few angles the back-projected lines are visible as streaks. Add angles to fill them in.'
      : S.noise > 0 && filter === 'ramp' ? 'The ramp filter amplifies high frequencies, including noise. The Shepp–Logan filter rolls off at high frequency and gives a smoother image.'
      : 'Close to the original. About π/2 × N angles are needed for an N × N image before streaks disappear.';
  }

  Lab.buttons($('ct-filter'), [['none', 'No filter'], ['ramp', 'Ramp (Ram-Lak)'], ['shepp', 'Shepp–Logan filter']], filter, k => { filter = k; draw(); });
  const ctl = Lab.sliders($('ct-ctrls'), [
    ['angles', 'Number of projection angles', 1, 180, 1, v => v.toFixed(0)],
    ['noise', 'Detector noise', 0, 5, 0.1, v => v.toFixed(1) + ' %'],
  ], S, () => { stop(); draw(); });
  const btn = $('ct-play');
  function stop() { if (anim) { clearInterval(anim); anim = null; btn.textContent = 'Animate: add angles one by one'; } }
  btn.addEventListener('click', () => {
    if (anim) return stop();
    ctl.angles(1); draw(); btn.textContent = 'Stop';
    anim = setInterval(() => { if (S.angles >= 180) return stop(); ctl.angles(Math.min(180, S.angles < 20 ? S.angles + 1 : S.angles + 4)); draw(); }, Lab.reduced() ? 600 : 160);
  });
  Lab.onResize(draw);
  draw();
})();
