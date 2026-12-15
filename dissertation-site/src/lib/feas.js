// White-noise timing precision of one transit (Carter et al. 2008), as used on Methods > Data review.
// scatterMmag: per-exposure scatter in mmag; cadenceS: exposure + overhead in s; beta: red-noise factor.
export function timingSigma(tr, t14Hours, scatterMmag = 3, cadenceS = 60, beta = 1.3) {
  const k = tr.k, b = tr.aRs * Math.cos(tr.incDeg * Math.PI / 180), delta = k * k, tau = t14Hours * 3600 * k / (1 - b * b);
  const sigma = beta * ((scatterMmag / 1000) / delta) * Math.sqrt(tau * cadenceS / 2);
  return { sigmaS: sigma, depth: delta, b, tauMin: tau / 60, nIn: Math.floor(t14Hours * 3600 / cadenceS), nFor10s: Math.ceil((sigma / 10) ** 2) };
}
