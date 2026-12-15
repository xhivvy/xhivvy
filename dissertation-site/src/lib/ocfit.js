// O-C model comparison on synthetic data: linear vs quadratic (decay) vs apsidal precession.
// All times in seconds, epochs dimensionless. Pure functions, no DOM.
export const SEC_PER_YR = 365.25 * 86400;

export function mulberry32(a) { return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const gauss = (r) => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r());

// Weighted least squares via normal equations (k <= 5). X: n x k, w = 1/sigma^2.
export function wls(X, y, w) {
  const n = X.length, k = X[0].length;
  const A = Array.from({ length: k }, () => new Array(2 * k).fill(0)), b = new Array(k).fill(0);
  for (let i = 0; i < n; i++) for (let a = 0; a < k; a++) { b[a] += w[i] * X[i][a] * y[i]; for (let c = 0; c < k; c++) A[a][c] += w[i] * X[i][a] * X[i][c]; }
  // invert A (Gauss-Jordan) to get both solution and covariance
  for (let a = 0; a < k; a++) A[a][k + a] = 1;
  for (let c = 0; c < k; c++) {
    let p = c; for (let r = c + 1; r < k; r++) if (Math.abs(A[r][c]) > Math.abs(A[p][c])) p = r;
    [A[c], A[p]] = [A[p], A[c]]; const d = A[c][c];
    for (let j = 0; j < 2 * k; j++) A[c][j] /= d;
    for (let r = 0; r < k; r++) if (r !== c) { const f = A[r][c]; for (let j = 0; j < 2 * k; j++) A[r][j] -= f * A[c][j]; }
  }
  const cov = A.map(r => r.slice(k)), beta = cov.map(r => r.reduce((s, v, j) => s + v * b[j], 0));
  let chi2 = 0; for (let i = 0; i < n; i++) { let m = 0; for (let a = 0; a < k; a++) m += beta[a] * X[i][a]; chi2 += w[i] * (y[i] - m) ** 2; }
  return { beta, cov, chi2 };
}

export function simulate({ kind, pdotMsYr, apsAmpS, precPeriodE, n, sigmaS, Emax, Pdays, seed }) {
  const r = mulberry32(seed), Ps = Pdays * 86400;
  const E = Array.from({ length: n }, () => Math.round(r() * Emax)).sort((a, b) => a - b);
  const q = (pdotMsYr * 1e-3 / SEC_PER_YR) * Ps;                    // dP/dE in s per epoch
  const w = 2 * Math.PI / precPeriodE;
  const truth = (e) => kind === 'decay' ? 0.5 * q * e * e : kind === 'apsidal' ? apsAmpS * Math.cos(w * e + 0.7) : 0;
  const sig = E.map(() => sigmaS * (0.7 + 0.6 * r()));                // heteroscedastic, like real archival mid-times
  const y = E.map((e, i) => truth(e) + sig[i] * gauss(r));
  return { E, y, sig, Ps, q };
}

export function fitAll(d, Emax) {
  const { E, y, sig, Ps } = d, n = E.length, x = E.map(e => e / Emax), w = sig.map(s => 1 / (s * s));
  const lin = wls(x.map(v => [1, v]), y, w);
  const quad = wls(x.map(v => [1, v, v * v]), y, w);
  let best = null;                                                  // scan precession frequency; others are linear
  for (let i = 0; i < 400; i++) {
    const P = Math.exp(Math.log(800) + (Math.log(40000) - Math.log(800)) * i / 399), om = 2 * Math.PI / P;
    const f = wls(E.map((e, j) => [1, x[j], Math.cos(om * e), Math.sin(om * e)]), y, w);
    if (!best || f.chi2 < best.chi2) best = { ...f, om, P };
  }
  const q = 2 * quad.beta[2] / (Emax * Emax), qErr = 2 * Math.sqrt(quad.cov[2][2]) / (Emax * Emax);
  const toMs = (v) => (v / Ps) * SEC_PER_YR * 1e3;
  const bic = (chi2, k) => chi2 + k * Math.log(n);
  const models = [
    { id: 'linear', name: 'Linear (constant period)', k: 2, chi2: lin.chi2, curve: (e) => lin.beta[0] + lin.beta[1] * e / Emax, note: '—' },
    { id: 'decay', name: 'Quadratic (orbital decay)', k: 3, chi2: quad.chi2, curve: (e) => quad.beta[0] + quad.beta[1] * e / Emax + quad.beta[2] * (e / Emax) ** 2, note: `Ṗ = ${toMs(q).toFixed(1)} ± ${Math.abs(toMs(qErr)).toFixed(1)} ms/yr` },
    { id: 'apsidal', name: 'Apsidal precession', k: 5, chi2: best.chi2, curve: (e) => best.beta[0] + best.beta[1] * e / Emax + best.beta[2] * Math.cos(best.om * e) + best.beta[3] * Math.sin(best.om * e), note: `precession ≈ ${Math.round(best.P)} epochs, amplitude ${Math.hypot(best.beta[2], best.beta[3]).toFixed(0)} s` },
  ];
  models.forEach(m => (m.bic = bic(m.chi2, m.k)));
  const min = Math.min(...models.map(m => m.bic)); models.forEach(m => (m.dbic = m.bic - min));
  const winner = models.find(m => m.dbic === 0), second = Math.min(...models.filter(m => m !== winner).map(m => m.dbic));
  return { models, winner, margin: second, n };
}
