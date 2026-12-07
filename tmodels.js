/* Timing models shared by the O−C explorer and the animations.
   All times in minutes, relative to a reference linear ephemeris; E = epoch (integer orbit number). */
window.TModels = (() => {
  // weighted linear least squares: rows[i] = basis values for point i
  function wls(rows, y, sig) {
    const k = rows[0].length, A = Array.from({ length: k }, () => new Float64Array(k)), b = new Float64Array(k);
    for (let i = 0; i < y.length; i++) {
      const w = 1 / (sig[i] * sig[i]), r = rows[i];
      for (let a = 0; a < k; a++) { b[a] += w * r[a] * y[i]; for (let c = 0; c < k; c++) A[a][c] += w * r[a] * r[c]; }
    }
    const cov = invert(A); if (!cov) return null;
    const coef = Array.from({ length: k }, (_, a) => cov[a].reduce((s, v, c) => s + v * b[c], 0));
    let chi2 = 0; for (let i = 0; i < y.length; i++) { const m = rows[i].reduce((s, v, a) => s + v * coef[a], 0); chi2 += ((y[i] - m) / sig[i]) ** 2; }
    return { coef, cov, chi2 };
  }
  function invert(M) {   // Gauss-Jordan with partial pivoting
    const n = M.length, A = M.map((r, i) => [...r, ...Array.from({ length: n }, (_, j) => (i === j ? 1 : 0))]);
    for (let c = 0; c < n; c++) {
      let p = c; for (let r = c + 1; r < n; r++) if (Math.abs(A[r][c]) > Math.abs(A[p][c])) p = r;
      if (Math.abs(A[p][c]) < 1e-300) return null;
      [A[c], A[p]] = [A[p], A[c]];
      const d = A[c][c]; for (let j = 0; j < 2 * n; j++) A[c][j] /= d;
      for (let r = 0; r < n; r++) if (r !== c) { const f = A[r][c]; if (f) for (let j = 0; j < 2 * n; j++) A[r][j] -= f * A[c][j]; }
    }
    return A.map(r => r.slice(n));
  }
  // E is scaled internally (s = E / scale) to keep the normal equations well conditioned
  function linear(E, y, sig, scale = 1000) {
    const f = wls(E.map(e => [1, e / scale]), y, sig); if (!f) return null;
    return { ...f, k: 2, at: e => f.coef[0] + f.coef[1] * e / scale };
  }
  function quadratic(E, y, sig, scale = 1000) {
    const f = wls(E.map(e => [1, e / scale, (e / scale) ** 2]), y, sig); if (!f) return null;
    const c2 = f.coef[2] / (scale * scale), sc2 = Math.sqrt(f.cov[2][2]) / (scale * scale);   // min per epoch²
    const pred = e => { const r = [1, e / scale, (e / scale) ** 2]; let v = 0; for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) v += r[a] * f.cov[a][b] * r[b]; return Math.sqrt(v); };
    return { ...f, k: 3, dPdE: 2 * c2, dPdE_err: 2 * sc2, at: e => f.coef[0] + f.coef[1] * e / scale + f.coef[2] * (e / scale) ** 2, sigmaAt: pred };
  }
  // apsidal precession: y = t0 + Ps E − A cos(w0 + wdot E); grid over the precession period, linear in the rest
  function apsidal(E, y, sig, Pdays, scale = 1000) {
    let best = null;
    for (let i = 0; i < 160; i++) {
      const years = 4 * Math.pow(60 / 4, i / 159), wdot = 2 * Math.PI * Pdays / (years * 365.25);   // rad per epoch
      const f = wls(E.map(e => [1, e / scale, -Math.cos(wdot * e), Math.sin(wdot * e)]), y, sig);
      if (f && (!best || f.chi2 < best.chi2)) best = { ...f, wdot, years };
    }
    if (!best) return null;
    const [a, b, cc, ss] = best.coef, A = Math.hypot(cc, ss), w0 = Math.atan2(ss, cc);
    return { ...best, k: 5, A, w0, at: e => a + b * e / scale - A * Math.cos(best.wdot * e + w0) };
  }
  const bic = (chi2, k, n) => chi2 + k * Math.log(n);
  return { wls, linear, quadratic, apsidal, bic };
})();
