// Sky calculations for the live tracker. Wraps astronomy-engine; times are JS Dates (UTC instants).
import * as A from 'astronomy-engine';

export const rad = Math.PI / 180;
export const makeObserver = (s) => new A.Observer(s.lat, s.lon, s.heightM);
export const jd = (d) => d.getTime() / 86400000 + 2440587.5;
export const mjd = (d) => jd(d) - 2400000.5;

// Local apparent sidereal time in hours (GAST + east longitude).
export const lstHours = (d, lon) => (((A.SiderealTime(d) + lon / 15) % 24) + 24) % 24;
export const hms = (h, dp = 0) => { const t = Math.round(((h % 24) + 24) % 24 * 3600 * 10 ** dp) / 10 ** dp, H = Math.floor(t / 3600), M = Math.floor((t % 3600) / 60), S = t % 60; return `${String(H).padStart(2, '0')}:${String(M).padStart(2, '0')}:${(dp ? S.toFixed(dp) : String(S)).padStart(dp ? 3 + dp : 2, '0')}`; };

// Altitude/azimuth of a J2000 (ICRS) position, with refraction. Precesses J2000 -> date first.
export function altAz(obs, date, raDeg, decDeg) {
  const v = A.VectorFromSphere(new A.Spherical(decDeg, raDeg, 1), date);
  const e = A.EquatorFromVector(A.RotateVector(A.Rotation_EQJ_EQD(date), v));
  const h = A.Horizon(date, obs, e.ra, e.dec, 'normal');
  return { alt: h.altitude, az: h.azimuth };
}
// Kasten & Young (1989) airmass; null below the horizon.
export const airmass = (alt) => (alt <= 0 ? null : 1 / (Math.sin(alt * rad) + 0.50572 * (alt + 6.07995) ** -1.6364));

export function sunAlt(obs, date) { const q = A.Equator(A.Body.Sun, date, obs, true, true); return A.Horizon(date, obs, q.ra, q.dec, 'normal').altitude; }
export function moon(obs, date) {
  const q = A.Equator(A.Body.Moon, date, obs, true, true), h = A.Horizon(date, obs, q.ra, q.dec, 'normal');
  const qj = A.Equator(A.Body.Moon, date, obs, false, true);        // J2000 position for separations with ICRS targets
  return { alt: h.altitude, az: h.azimuth, illum: A.Illumination(A.Body.Moon, date).phase_fraction, phase: A.MoonPhase(date), ra: qj.ra * 15, dec: qj.dec };
}
export function separationDeg(ra1, dec1, ra2, dec2) {
  const c = Math.sin(dec1 * rad) * Math.sin(dec2 * rad) + Math.cos(dec1 * rad) * Math.cos(dec2 * rad) * Math.cos((ra1 - ra2) * rad);
  return Math.acos(Math.min(1, Math.max(-1, c))) / rad;
}

// ---------- time zones (Intl only, no library) ----------
export function tzOffsetMin(date, tz) {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: tz, hourCycle: 'h23', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit' }).formatToParts(date).map(x => [x.type, x.value]));
  return (Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour, +p.minute, +p.second) - Math.floor(date.getTime() / 1000) * 1000) / 60000;
}
export const zonedToUtc = (y, m, d, hh, mm, tz) => { let t = Date.UTC(y, m - 1, d, hh, mm); t -= tzOffsetMin(new Date(t), tz) * 60000; t = Date.UTC(y, m - 1, d, hh, mm) - tzOffsetMin(new Date(t), tz) * 60000; return new Date(t); };
export const fmtZoned = (date, tz, withDate = false) => new Intl.DateTimeFormat('en-GB', { timeZone: tz, hourCycle: 'h23', ...(withDate ? { day: '2-digit', month: 'short' } : {}), hour: '2-digit', minute: '2-digit' }).format(date);
// "YYYY-MM-DD HH:MM:SS" wall-clock string in tz (Plotly draws date strings as-is, so this fixes its axis time zone)
export function wall(date, tz) {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: tz, hourCycle: 'h23', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit' }).formatToParts(date).map(x => [x.type, x.value]));
  return `${p.year}-${p.month}-${p.day} ${p.hour}:${p.minute}:${p.second}`;
}
export const todayIn = (tz) => wall(new Date(), tz).slice(0, 10);

// ---------- one observing night: local noon -> next local noon, 2-minute grid ----------
export function nightGrid(obs, targets, dateStr, tz, stepMin = 2) {
  const [y, m, d] = dateStr.split('-').map(Number), t0 = zonedToUtc(y, m, d, 12, 0, tz), t1 = zonedToUtc(y, m, d + 1, 12, 0, tz);
  const times = []; for (let t = t0.getTime(); t <= t1.getTime(); t += stepMin * 60000) times.push(new Date(t));
  const sun = times.map(t => sunAlt(obs, t));
  const mo = times.map(t => moon(obs, t));
  const tg = targets.map(tr => times.map(t => altAz(obs, t, tr.ra, tr.dec)));
  return { times, sun, moon: mo, targets: tg, t0, t1 };
}
// contiguous [start,end] index ranges where pred(i) is true
export function ranges(n, pred) { const r = []; let s = null; for (let i = 0; i < n; i++) { const v = pred(i); if (v && s === null) s = i; if (!v && s !== null) { r.push([s, i - 1]); s = null; } } if (s !== null) r.push([s, n - 1]); return r; }

export function summarise(grid, targets, minAlt, tz) {
  return targets.map((tr, k) => {
    const a = grid.targets[k], n = grid.times.length;
    // best altitude is searched during the night (Sun below -12 deg); a circumpolar star's daytime culmination is irrelevant
    const nightIdx = grid.sun.map((v, i) => (v < -12 ? i : -1)).filter(i => i >= 0); const pool = nightIdx.length ? nightIdx : a.map((_, i) => i);
    let imax = pool[0]; pool.forEach(i => { if (a[i].alt > a[imax].alt) imax = i; });
    const dark = (i) => grid.sun[i] < -18 && a[i].alt >= minAlt;
    const twi = (i) => grid.sun[i] < -12 && a[i].alt >= minAlt;
    const darkMin = ranges(n, dark).reduce((s, [x, y]) => s + (y - x + 1), 0) * (grid.times[1] - grid.times[0]) / 60000;
    const twiMin = ranges(n, twi).reduce((s, [x, y]) => s + (y - x + 1), 0) * (grid.times[1] - grid.times[0]) / 60000;
    const mo = grid.moon[imax];
    let iall = 0; a.forEach((v, i) => { if (v.alt > a[iall].alt) iall = i; });
    return { name: tr.name, peakAlt: a[iall].alt, peakTime: grid.times[iall], maxAlt: a[imax].alt, maxTime: grid.times[imax], airmassMin: airmass(a[imax].alt), darkHours: darkMin / 60, twilightHours: twiMin / 60, moonSep: separationDeg(tr.ra, tr.dec, mo.ra, mo.dec), moonIllum: mo.illum, moonUp: mo.alt > 0 };
  });
}
export function twilightTimes(grid, tz) {
  const out = {}, n = grid.times.length, find = (pred) => { for (let i = 1; i < n; i++) if (pred(grid.sun[i - 1], grid.sun[i])) return grid.times[i]; return null; };
  out.sunset = find((a, b) => a > -0.833 && b <= -0.833); out.sunrise = find((a, b) => a < -0.833 && b >= -0.833);
  out.astroDusk = find((a, b) => a > -18 && b <= -18); out.astroDawn = find((a, b) => a < -18 && b >= -18);
  return out;
}
