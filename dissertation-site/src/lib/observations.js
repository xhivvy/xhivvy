import csv from '../data/observations.csv?raw';

// minimal CSV parser (handles "quoted, fields" and "" escapes)
function parse(text) {
  const rows = []; let row = [], cur = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"' && text[i + 1] === '"') { cur += '"'; i++; } else if (c === '"') q = false; else cur += c; }
    else if (c === '"') q = true;
    else if (c === ',') { row.push(cur); cur = ''; }
    else if (c === '\n' || c === '\r') { if (c === '\r' && text[i + 1] === '\n') i++; row.push(cur); cur = ''; if (row.some(x => x !== '')) rows.push(row); row = []; }
    else cur += c;
  }
  if (cur !== '' || row.length) { row.push(cur); rows.push(row); }
  const [head, ...body] = rows;
  return body.map(r => Object.fromEntries(head.map((h, i) => [h.trim(), (r[i] ?? '').trim()])));
}

export const observations = parse(csv).map(o => ({
  ...o,
  exposure_s: o.exposure_s === '' ? null : Number(o.exposure_s),
  frames: o.frames === '' ? null : Number(o.frames),
  airmass_start: o.airmass_start === '' ? null : Number(o.airmass_start),
  airmass_end: o.airmass_end === '' ? null : Number(o.airmass_end),
  seeing_arcsec: o.seeing_arcsec === '' ? null : Number(o.seeing_arcsec),
}));

const real = observations.filter(o => o.status !== 'example');
export const obsStats = {
  rows: observations.length,
  nightsObserved: new Set(real.filter(o => o.status === 'observed' && o.frames > 0).map(o => o.date)).size,
  exposureHours: real.reduce((s, o) => s + ((o.exposure_s ?? 0) * (o.frames ?? 0)) / 3600, 0),
  onlyExamples: real.length === 0,
};
