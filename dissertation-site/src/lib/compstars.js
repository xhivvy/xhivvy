// Comparison-star ranking for differential photometry. Pure functions; no catalogue is bundled (lists come from Gaia via VizieR or are pasted).
import { separationDeg } from './sky.js';
const NUM = /^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$/, norm = (s) => s.toLowerCase().replace(/[^a-z0-9]/g, '');
const split = (l) => l.split(/[,;\t]/).map(s => s.trim().replace(/^"|"$/g, ''));
// CSV/TSV with a header. Recognised: name|source|id, ra|ra_icrs|raj2000|_raj2000, dec|de_icrs|dej2000|_dej2000, mag|gmag|g|vmag|v, colour|color|bp-rp|bprp|bv
export function parseCatalog(text) {
  const lines = text.split(/\r?\n/).map(l => l.trim()).filter(l => l && !l.startsWith('#')), out = { stars: [], issues: [] };
  if (lines.length < 2) { out.issues.push('Paste a table with a header row (name, ra, dec, mag, colour).'); return out; }
  const h = split(lines.shift()).map(norm), f = (n) => h.findIndex(x => n.includes(x));
  const iN = f(['name', 'source', 'id', 'designation']), iR = f(['ra', 'raicrs', 'raj2000', 'raj2000', 'radeg']), iD = f(['dec', 'deicrs', 'dej2000', 'dedeg', 'decdeg']), iM = f(['mag', 'gmag', 'g', 'vmag', 'v', 'rmag']), iC = f(['colour', 'color', 'bprp', 'bpmrp', 'bv', 'bpminusrp']);
  if (iR < 0 || iD < 0 || iM < 0) { out.issues.push('The header needs ra, dec and mag columns (degrees for ra and dec).'); return out; }
  lines.forEach((l, k) => { const c = split(l), ra = +c[iR], de = +c[iD], mag = +c[iM];
    if (!NUM.test(c[iR] ?? '') || !NUM.test(c[iD] ?? '') || !NUM.test(c[iM] ?? '')) { out.issues.push(`Row ${k + 2}: needs numeric ra, dec (degrees) and mag.`); return; }
    out.stars.push({ name: iN >= 0 && c[iN] ? c[iN] : `star ${k + 1}`, ra, dec: de, mag, col: iC >= 0 && NUM.test(c[iC] ?? '') ? +c[iC] : null }); });
  return out;
}
export const sepArcsec = (a, b) => separationDeg(a.ra, a.dec, b.ra, b.dec) * 3600;
export function findTarget(stars, tgt, tolArcsec = 4) { let best = null, bs = Infinity; for (const s of stars) { const d = sepArcsec(s, tgt); if (d < bs) { bs = d; best = s; } } return best && bs <= tolArcsec ? best : null; }
// target = {ra,dec,mag,col?}; opts = {fovArcmin, magWin, colWin, crowdArcsec}
export function rankStars(stars, target, { fovArcmin = 10, magWin = 1, colWin = 0.3, crowdArcsec = 6 } = {}) {
  const R = (fovArcmin / 2) * 60 * 0.85, list = [];
  for (const s of stars) {
    const sep = sepArcsec(s, target); if (sep < 3) continue;                                 // the target itself
    const dmag = s.mag - target.mag, dcol = s.col != null && target.col != null ? s.col - target.col : null, flags = [];
    if (sep > R) flags.push('outside field'); if (dmag > magWin) flags.push('too faint'); if (dmag < -magWin) flags.push('too bright'); if (dcol != null && Math.abs(dcol) > colWin) flags.push('colour');
    const crowded = stars.some(o => o !== s && sepArcsec(s, o) < crowdArcsec && o.mag - s.mag < 2.5) || (sep < crowdArcsec && dmag > -2.5);
    if (crowded) flags.push('blended');
    const score = (dmag / magWin) ** 2 + (dcol != null ? (dcol / colWin) ** 2 : 0) + sep / R;
    list.push({ ...s, sep, dmag, dcol, flags, score, ok: flags.length === 0 });
  }
  return list.sort((a, b) => (b.ok - a.ok) || a.score - b.score);
}
