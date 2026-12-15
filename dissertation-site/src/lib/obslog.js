// Observing-log entries: validation and CSV output. The columns match src/data/observations.csv exactly.
export const COLS = ['date', 'telescope', 'instrument', 'target', 'filter', 'exposure_s', 'frames', 'airmass_start', 'airmass_end', 'seeing_arcsec', 'status', 'notes'];
export const STATUSES = ['observed', 'planned', 'cancelled'];
const num = (v) => (v === '' || v === null || v === undefined ? null : Number(v));
export function validate(r) {
  const e = {};
  if (!/^\d{4}-\d{2}-\d{2}$/.test(r.date ?? '') || Number.isNaN(Date.parse(r.date))) e.date = 'Use a date like 2027-03-09 (the evening the night began, UTC).';
  if (!r.target) e.target = 'Choose a target.';
  if (!r.telescope) e.telescope = 'Choose a telescope (TBC is fine for now).';
  const ex = num(r.exposure_s), fr = num(r.frames), a1 = num(r.airmass_start), a2 = num(r.airmass_end), se = num(r.seeing_arcsec);
  if (r.status !== 'cancelled') {
    if (!(ex > 0) || ex > 3600) e.exposure_s = 'Exposure must be between 0 and 3600 s.';
    if (!(Number.isInteger(fr) && fr > 0)) e.frames = 'Frames must be a whole number above 0.';
  }
  for (const [k, v] of [['airmass_start', a1], ['airmass_end', a2]]) if (v !== null && !(v >= 1 && v <= 5)) e[k] = 'Airmass is between 1 and 5.';
  if (se !== null && !(se > 0 && se <= 10)) e.seeing_arcsec = 'Seeing is in arcseconds, between 0 and 10.';
  if (!STATUSES.includes(r.status)) e.status = 'Choose a status.';
  return e;
}
const q = (s) => { s = String(s ?? ''); return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s; };
export const toCsvRow = (r) => COLS.map(c => q(r[c])).join(',');
export const toCsv = (rows, header = true) => [...(header ? [COLS.join(',')] : []), ...rows.map(toCsvRow)].join('\n');
