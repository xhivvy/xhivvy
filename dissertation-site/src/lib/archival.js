// Archival mid-times -> O-C (seconds) against the ExoClock ephemeris, ready for ocfit.fitAll. Pure functions, no DOM.
const NUM = /^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$/;
const split = (l) => l.split(/[,;\t]| {2,}/).map(s => s.trim().replace(/^"|"$/g, ''));
const norm = (s) => s.toLowerCase().replace(/[^a-z0-9]/g, '');

// text: CSV / TSV / spaces. A header row is optional. Recognised columns:
//   time:  tc, tmid, midtime, bjd, bjdtdb          (full BJD_TDB, e.g. 2457368.4973)
//   error: sigma, err, error, unc, e               (days unless the name says s / sec / seconds / min)
//   epoch: epoch, e (optional; otherwise the nearest epoch to the ephemeris is used)
//   Without a header the columns are taken as time, error[, epoch].
export function parseTimes(text, eph) {
  const rows = [], issues = [], lines = text.split(/\r?\n/).map(l => l.trim()).filter(l => l && !l.startsWith('#'));
  if (!lines.length) return { rows, issues: ['No data yet.'] };
  let head = null, first = split(lines[0]);
  if (first.some(c => c && !NUM.test(c))) { head = first.map(norm); lines.shift(); }
  const find = (names) => head ? head.findIndex(h => names.includes(h)) : -1;
  let it = head ? find(['tc', 'tmid', 'midtime', 'bjd', 'bjdtdb', 'time', 'tmidbjdtdb']) : 0;
  let ie = head ? find(['sigma', 'err', 'error', 'unc', 'uncertainty', 'sigmad', 'sigmas', 'errs', 'errd', 'sigmasec', 'sigmamin', 'sigmamins', 'sigmaday', 'sigmadays']) : 1;
  const ip = head ? find(['epoch', 'ep', 'n']) : 2;
  if (head && it < 0) { issues.push('Could not find a time column (use a header such as tc or bjd_tdb).'); return { rows, issues }; }
  if (head && ie < 0) { issues.push('Could not find an uncertainty column (use sigma_d, sigma_s or sigma_min).'); return { rows, issues }; }
  const hn = head ? head[ie] : '', unit = /(^|[^a-z])(s|sec|secs|seconds)$|sigmas|errs|sigmasec/.test(hn) || hn.endsWith('s') && hn.length > 1 && /sec|^s$|sigmas|errs/.test(hn) ? 's' : /min/.test(hn) ? 'min' : 'd';
  const scale = unit === 's' ? 1 : unit === 'min' ? 60 : 86400;                                   // to seconds
  lines.forEach((l, n) => {
    const c = split(l), tc = +c[it], sg = +c[ie], line = n + 1 + (head ? 1 : 0);
    if (!NUM.test(c[it] ?? '') || !NUM.test(c[ie] ?? '')) { issues.push(`Line ${line}: expected a number in the time and error columns.`); return; }
    if (tc < 2.4e6) { issues.push(`Line ${line}: ${c[it]} looks like a reduced date. Use the full BJD_TDB (about 2.4 million or more).`); return; }
    if (!(sg > 0)) { issues.push(`Line ${line}: the uncertainty must be positive.`); return; }
    const sigS = sg * scale;
    if (sigS > 3600) issues.push(`Line ${line}: an uncertainty of ${Math.round(sigS)} s is over an hour. Is the unit right (${unit === 'd' ? 'days' : unit})?`);
    const E = ip >= 0 && NUM.test(c[ip] ?? '') ? Math.round(+c[ip]) : Math.round((tc - eph.t0Bjd) / eph.periodDays);
    const oc = (tc - (eph.t0Bjd + eph.periodDays * E)) * 86400;
    if (Math.abs(oc) > eph.periodDays * 86400 / 4) issues.push(`Line ${line}: O−C is ${(oc / 3600).toFixed(1)} h, a quarter of the period or more. Check the time system (BJD_TDB, not UTC or HJD) and the epoch.`);
    rows.push({ line, tc, E, y: oc, sig: sigS });
  });
  rows.sort((a, b) => a.E - b.E);
  const dup = rows.filter((r, i) => i && r.E === rows[i - 1].E).length;
  if (dup) issues.push(`${dup} row(s) share an epoch with another row. That is fine for separate observers, but check for duplicates.`);
  issues.unshift(`Unit for the uncertainty column: ${unit === 'd' ? 'days' : unit === 's' ? 'seconds' : 'minutes'} (${head ? 'from the header' : 'assumed, because there was no header: days'}).`);
  return { rows, issues, unit };
}

// Standard normal CDF (Abramowitz-Stegun 7.1.26 via erf)
export const Phi = (z) => { const t = 1 / (1 + 0.3275911 * Math.abs(z) / Math.SQRT2), y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-z * z / 2); return z >= 0 ? (1 + y) / 2 : (1 - y) / 2; };

// What one new transit could add: separation of the model predictions at epoch E and the chance a single timing lands closer to the right one.
export function newPointOutlook(models, E, sigNewS) {
  const pred = Object.fromEntries(models.map(m => [m.id, m.curve(E)]));
  const pair = (a, b) => { const d = Math.abs(pred[a] - pred[b]); return { a, b, sepS: d, sigmas: d / sigNewS, pCorrect: Phi(d / (2 * sigNewS)) }; };
  return { pred, pairs: [pair('decay', 'linear'), pair('apsidal', 'linear'), pair('decay', 'apsidal')] };
}
