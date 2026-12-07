/* MRI k-space explorer: the image is the inverse Fourier transform of k-space. Remove or corrupt parts of
   k-space and see what happens to the image. Uses a 128 x 128 Shepp-Logan phantom and a radix-2 FFT. */
(() => {
  const root = document.getElementById('mri');
  if (!root || !window.Phantom) return;
  const $ = id => document.getElementById(id), N = 128;
  const S = { r: 20, R: 2, frac: 0.6, noise: 0, spike: 0 };
  let mode = 'full', brush = null;

  // ---------- FFT
  function fft1(re, im, inv) {
    const n = re.length;
    for (let i = 1, j = 0; i < n; i++) { let bit = n >> 1; for (; j & bit; bit >>= 1) j ^= bit; j ^= bit; if (i < j) { [re[i], re[j]] = [re[j], re[i]]; [im[i], im[j]] = [im[j], im[i]]; } }
    for (let len = 2; len <= n; len <<= 1) {
      const ang = 2 * Math.PI / len * (inv ? 1 : -1), wr = Math.cos(ang), wi = Math.sin(ang);
      for (let i = 0; i < n; i += len) {
        let cr = 1, ci = 0;
        for (let k = 0; k < len / 2; k++) {
          const ar = re[i + k], ai = im[i + k], br = re[i + k + len / 2] * cr - im[i + k + len / 2] * ci, bi = re[i + k + len / 2] * ci + im[i + k + len / 2] * cr;
          re[i + k] = ar + br; im[i + k] = ai + bi; re[i + k + len / 2] = ar - br; im[i + k + len / 2] = ai - bi;
          const t = cr * wr - ci * wi; ci = cr * wi + ci * wr; cr = t;
        }
      }
    }
    if (inv) for (let i = 0; i < n; i++) { re[i] /= n; im[i] /= n; }
  }
  function fft2(re, im, inv) {
    const r = new Float64Array(N), c = new Float64Array(N);
    for (let j = 0; j < N; j++) { for (let i = 0; i < N; i++) { r[i] = re[j * N + i]; c[i] = im[j * N + i]; } fft1(r, c, inv); for (let i = 0; i < N; i++) { re[j * N + i] = r[i]; im[j * N + i] = c[i]; } }
    for (let i = 0; i < N; i++) { for (let j = 0; j < N; j++) { r[j] = re[j * N + i]; c[j] = im[j * N + i]; } fft1(r, c, inv); for (let j = 0; j < N; j++) { re[j * N + i] = r[j]; im[j * N + i] = c[j]; } }
  }
  const shift = a => { const o = new Float64Array(N * N), h = N / 2; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) o[((j + h) % N) * N + (i + h) % N] = a[j * N + i]; return o; };

  // k-space of the phantom, centred (k = 0 in the middle)
  const img0 = Phantom.image(N);
  const kre0 = img0.slice(), kim0 = new Float64Array(N * N); fft2(kre0, kim0, false);
  const KR = shift(kre0), KI = shift(kim0);
  let kmax = 0; for (let i = 0; i < N * N; i++) kmax = Math.max(kmax, Math.hypot(KR[i], KI[i]));

  function maskAt(i, j) {   // i = column (frequency encode, kx), j = row (phase encode, ky), both centred
    const kx = i - N / 2, ky = j - N / 2, r = Math.hypot(kx, ky);
    let m = 1;
    if (mode === 'low') m = r <= S.r ? 1 : 0;
    if (mode === 'high') m = r >= S.r ? 1 : 0;
    if (mode === 'under') m = (ky % S.R === 0) || Math.abs(ky) < 4 ? 1 : 0;
    if (mode === 'under-pure') m = (ky % S.R === 0) ? 1 : 0;
    if (mode === 'partial') m = j < N * S.frac ? 1 : 0;
    if (brush && brush[j * N + i]) m = 0;
    return m;
  }

  function compute() {
    const re = new Float64Array(N * N), im = new Float64Array(N * N), mask = new Float64Array(N * N), r = Lab.rng(5);
    let kept = 0, lines = new Set();
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
      const k = j * N + i, m = maskAt(i, j); mask[k] = m; if (m) { kept++; lines.add(j); }
      re[k] = m * (KR[k] + S.noise * kmax * 0.002 * r.n()); im[k] = m * (KI[k] + S.noise * kmax * 0.002 * r.n());
    }
    if (S.spike > 0) { const k = (N / 2 + 23) * N + N / 2 + 31; re[k] += S.spike * kmax * 0.02; }
    const vis = new Float64Array(N * N); for (let k = 0; k < N * N; k++) vis[k] = Math.log10(1e-3 + Math.hypot(re[k], im[k]) / kmax);
    // back to image space
    const ure = shift(re), uim = shift(im); fft2(ure, uim, true);
    const out = new Float64Array(N * N); let err = 0, ref = 0;
    for (let k = 0; k < N * N; k++) { out[k] = Math.hypot(ure[k], uim[k]); err += (out[k] - img0[k]) ** 2; ref += img0[k] ** 2; }
    return { vis, out, mask, kept, lines: lines.size, err: Math.sqrt(err / ref) };
  }

  function draw() {
    const c = compute();
    const [ctx, W, H] = Lab.fit($('mr-plot'), w => (w < 600 ? 3.3 : 0.38));
    ctx.clearRect(0, 0, W, H);
    const stack = W < 600, gap = 14, side = stack ? Math.min(W, H / 3 - 40) : Math.min((W - 2 * gap) / 3, H - 44);
    const panels = [['Original image', img0, 0, 1, 'gray'], ['k-space (log |S(k)|)', c.vis, -3, 0, 'inferno'], ['Reconstructed image', c.out, 0, 1, 'gray']];
    panels.forEach(([t, d, lo, hi, map], n) => {
      const x = stack ? (W - side) / 2 : n * (side + gap), y = stack ? n * (side + 34) + 20 : 20;
      ctx.font = Lab.FONT; ctx.fillStyle = 'rgba(230,236,255,0.9)'; ctx.textAlign = 'left'; ctx.fillText(t, x, y - 7);
      Lab.image(ctx, d, N, N, { x, y, w: side, h: side }, lo, hi, map);
      ctx.strokeStyle = 'rgba(160,180,255,0.25)'; ctx.strokeRect(x + 0.5, y + 0.5, side - 1, side - 1);
      if (n === 1) { kbox = { x, y, s: side }; ctx.fillStyle = 'rgba(200,210,240,0.6)'; ctx.textAlign = 'right'; ctx.fillText('kₓ →', x + side, y + side + 14); ctx.textAlign = 'left'; ctx.fillText('k_y ↑ phase encode', x, y + side + 14); }
    });
    const pct = 100 * c.kept / (N * N);
    Lab.readouts($('mr-read'), {
      'k-space kept': pct.toFixed(0) + ' %',
      'Phase-encode lines acquired': `${c.lines} / ${N}`,
      'Scan time vs full': (100 * c.lines / N).toFixed(0) + ' %',
      'Image error (rms, relative)': (100 * c.err).toFixed(1) + ' %',
    });
    $('mr-note').textContent = NOTES[mode] + (brush && brush.some(v => v) ? ' You have also erased parts of k-space by hand.' : '');
  }
  const NOTES = {
    full: 'All of k-space: the reconstruction matches the original. The bright centre holds the overall contrast; the outer regions hold the fine detail and edges.',
    low: 'Only the centre of k-space: contrast survives but edges blur, and the sharp cut-off causes Gibbs ringing next to edges. This is what a lower-resolution scan looks like.',
    high: 'Only the outer k-space: the overall brightness is gone and only edges remain, like an edge detector.',
    under: 'Every R-th phase-encode line plus a fully sampled centre: the scan is faster but aliased copies (ghosts) appear, shifted by N/R pixels. Parallel imaging (SENSE, GRAPPA) uses coil sensitivities to undo this.',
    'under-pure': 'Every R-th line only: the field of view shrinks by R and the head wraps onto itself. This is the classic fold-over artefact.',
    partial: 'Only part of k-space along the phase-encode direction. Because k-space of a real image is nearly symmetric, partial-Fourier methods fill in the rest; zero-filling as here just loses resolution in one direction.',
  };

  let kbox = null, painting = false;
  const cv = $('mr-plot');
  function paint(e) {
    if (!kbox) return;
    const r = cv.getBoundingClientRect(), x = (e.clientX - r.left - kbox.x) / kbox.s * N, y = (e.clientY - r.top - kbox.y) / kbox.s * N;
    if (x < 0 || y < 0 || x >= N || y >= N) return;
    brush = brush || new Uint8Array(N * N);
    const rad = +$('mr-brush').value;
    for (let j = Math.max(0, Math.floor(y - rad)); j < Math.min(N, y + rad); j++) for (let i = Math.max(0, Math.floor(x - rad)); i < Math.min(N, x + rad); i++) if ((i - x) ** 2 + (j - y) ** 2 <= rad * rad) brush[j * N + i] = 1;
    sched();
  }
  let pend = 0; const sched = () => { if (!pend) pend = requestAnimationFrame(() => { pend = 0; draw(); }); };
  cv.addEventListener('pointerdown', e => { painting = true; cv.setPointerCapture(e.pointerId); paint(e); });
  cv.addEventListener('pointermove', e => { if (painting) paint(e); });
  cv.addEventListener('pointerup', () => { painting = false; });
  $('mr-clear').addEventListener('click', () => { brush = null; draw(); });

  Lab.buttons($('mr-mode'), [['full', 'Full k-space'], ['low', 'Centre only (low-pass)'], ['high', 'Edges only (high-pass)'], ['under', 'Skip lines + full centre'], ['under-pure', 'Skip lines (fold-over)'], ['partial', 'Partial Fourier']], mode, k => { mode = k; draw(); });
  Lab.sliders($('mr-ctrls'), [
    ['r', 'Radius kept / removed', 2, 64, 1, v => v + ' px'],
    ['R', 'Acceleration R (lines skipped)', 2, 6, 1, v => '×' + v],
    ['frac', 'Partial Fourier fraction', 0.5, 1, 0.01, v => Math.round(v * 100) + ' %'],
    ['noise', 'Noise', 0, 10, 0.1, v => v.toFixed(1)],
    ['spike', 'Spike (one bad k-space point)', 0, 10, 0.1, v => v.toFixed(1)],
  ], S, sched);
  Lab.onResize(draw);
  draw();
})();
