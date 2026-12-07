/* Transit-window planner (low precision). Sun position and sidereal time from the short formulae in the
   Astronomical Almanac; no refraction, precession or barycentric correction, so times are good to a few minutes
   beyond the ephemeris uncertainty. Always confirm in ExoClock and the TESS Transit Finder. */
window.Planner = (() => {
  const D2R = Math.PI / 180;
  // ephemerides and coordinates: see the table on the planner page for sources
  const TARGETS = [
    { id: 'wasp12', name: 'WASP-12b', host: 'late F', ra: '06 30 32.79', dec: '+29 40 20.4', T0: 2454508.97923, P: 1.09141935, T14: 180.1, V: 11.7, depth: '1.4%' },
    { id: 'xo3', name: 'XO-3b', host: 'F', ra: '04 21 52.70', dec: '+57 49 01.95', T0: 2457417.98760, P: 3.19152308, T14: 177.6, V: 9.9, depth: '≈0.9%' },
    { id: 'tres3', name: 'TrES-3b', host: 'G', ra: '17 52 06.99', dec: '+37 32 46.78', T0: 2460473.89223, P: 1.306186188, T14: 77.4, V: 12.4, depth: '2.7%' },
    { id: 'wasp43', name: 'WASP-43b', host: 'K7V', ra: '10 19 38.01', dec: '-09 48 21.9', T0: 2460431.677532, P: 0.8134741871, T14: 69.5, V: 12.4, depth: '2.7%' },
    { id: 'tres5', name: 'TrES-5b', host: 'cool dwarf', ra: '20 20 53.27', dec: '+59 26 56.05', T0: 2460626.67091, P: 1.482247092, T14: 111.3, V: 13.7, depth: '2.0%' },
    { id: 'wasp45', name: 'WASP-45b', host: 'K2V', ra: '00 20 57.06', dec: '-35 59 54.47', T0: 2458254.7392, P: 3.1260777, T14: 107.4, V: 12.0, depth: '1.1%' },
  ];
  const sex = (s, hours) => { const sg = s.trim()[0] === '-' ? -1 : 1, [a, b, c] = s.replace(/[+-]/, '').trim().split(/\s+/).map(Number); return sg * (a + b / 60 + c / 3600) * (hours ? 15 : 1); };
  TARGETS.forEach(t => { t.raDeg = sex(t.ra, true); t.decDeg = sex(t.dec, false); });

  const jdOf = (y, m, d) => Date.UTC(y, m - 1, d) / 86400000 + 2440587.5;
  const dateOf = jd => new Date((jd - 2440587.5) * 86400000);
  function sun(jd) {
    const n = jd - 2451545.0, L = (280.460 + 0.9856474 * n) % 360, g = ((357.528 + 0.9856003 * n) % 360) * D2R;
    const lam = (L + 1.915 * Math.sin(g) + 0.020 * Math.sin(2 * g)) * D2R, eps = (23.439 - 0.0000004 * n) * D2R;
    return { ra: Math.atan2(Math.cos(eps) * Math.sin(lam), Math.cos(lam)) / D2R, dec: Math.asin(Math.sin(eps) * Math.sin(lam)) / D2R };
  }
  const lst = (jd, lon) => ((18.697374558 + 24.06570982441908 * (jd - 2451545.0)) * 15 + lon) % 360;
  function alt(jd, raDeg, decDeg, lat, lon) {
    const H = (lst(jd, lon) - raDeg) * D2R, d = decDeg * D2R, p = lat * D2R;
    return Math.asin(Math.sin(p) * Math.sin(d) + Math.cos(p) * Math.cos(d) * Math.cos(H)) / D2R;
  }
  const sunAlt = (jd, lat, lon) => { const s = sun(jd); return alt(jd, s.ra, s.dec, lat, lon); };

  // classify every transit whose mid-time falls in [jd1, jd2)
  function transits(t, jd1, jd2, site, opt = {}) {
    const minAlt = opt.minAlt ?? 30, sunMax = opt.sunMax ?? -12, base = (opt.baseline ?? 30) / 1440, half = t.T14 / 2880;
    const ok = jd => alt(jd, t.raDeg, t.decDeg, site.lat, site.lon) > minAlt && sunAlt(jd, site.lat, site.lon) < sunMax;
    const span = (a, b) => { let n = 0, g = 0; for (let k = 0; k <= 24; k++) { const j = a + (b - a) * k / 24; n++; if (ok(j)) g++; } return g / n; };
    const out = [];
    for (let E = Math.ceil((jd1 - t.T0) / t.P); t.T0 + E * t.P < jd2; E++) {
      const tc = t.T0 + E * t.P, i = tc - half, e = tc + half;
      const inT = span(i, e), full = span(i - base, e + base);
      const status = full === 1 ? 'full' : inT === 1 ? 'usable' : inT > 0 ? 'partial' : 'none';
      out.push({ E, tc, ingress: i, egress: e, status, inFrac: inT,
        altI: alt(i, t.raDeg, t.decDeg, site.lat, site.lon), altM: alt(tc, t.raDeg, t.decDeg, site.lat, site.lon), altE: alt(e, t.raDeg, t.decDeg, site.lat, site.lon),
        sunM: sunAlt(tc, site.lat, site.lon) });
    }
    return out;
  }
  return { TARGETS, transits, alt, sunAlt, jdOf, dateOf };
})();

(() => {
  const root = document.getElementById('planner');
  if (!root) return;
  const PL = window.Planner, $ = id => document.getElementById(id);
  const site = { lat: 37.2236, lon: -2.5461 };
  let target = 'wasp12';
  const S = { minAlt: 30, sunMax: -12, baseline: 30 };
  $('pl-start').value = '2027-03-01'; $('pl-end').value = '2027-03-31';

  Lab.buttons($('pl-targets'), PL.TARGETS.map(t => [t.id, t.name]), target, k => { target = k; run(); });
  Lab.sliders($('pl-ctrls'), [
    ['minAlt', 'Minimum altitude', 15, 60, 1, v => v + '°'],
    ['sunMax', 'Sun below', -18, -6, 1, v => v + '°'],
    ['baseline', 'Baseline either side', 0, 90, 5, v => v + ' min'],
  ], S, run);
  ['pl-start', 'pl-end', 'pl-lat', 'pl-lon'].forEach(id => $(id).addEventListener('change', run));

  const fmtT = jd => { const d = PL.dateOf(jd); return d.toISOString().slice(11, 16); };
  const fmtD = jd => { const d = PL.dateOf(jd); return d.toISOString().slice(0, 10); };
  const CH = { full: ['ok', 'full'], usable: ['ok', 'usable'], partial: ['open', 'partial'], none: ['fail', 'not observable'] };

  function run() {
    site.lat = parseFloat($('pl-lat').value) || 37.2236; site.lon = parseFloat($('pl-lon').value) || -2.5461;
    const t = PL.TARGETS.find(x => x.id === target);
    const [y1, m1, d1] = $('pl-start').value.split('-').map(Number), [y2, m2, d2] = $('pl-end').value.split('-').map(Number);
    let jd1 = PL.jdOf(y1, m1, d1), jd2 = PL.jdOf(y2, m2, d2) + 1;
    if (!(jd2 > jd1)) jd2 = jd1 + 31; if (jd2 - jd1 > 120) jd2 = jd1 + 120;
    const list = PL.transits(t, jd1, jd2, site, S);
    const shown = list.filter(x => x.status !== 'none' || x.inFrac > 0 || $('pl-all').checked);
    $('pl-info').innerHTML = `<b>${t.name}</b> · host ${t.host} · V = ${t.V} · depth ${t.depth} · T₁₄ = ${(t.T14 / 60).toFixed(1)} h · P = ${t.P} d · ` +
      `${list.filter(x => x.status === 'full').length} full, ${list.filter(x => x.status === 'usable').length} usable, ${list.filter(x => x.status === 'partial').length} partial of ${list.length} transits in range.`;
    $('pl-table').innerHTML = shown.length ? '<table><thead><tr><th>UT date of mid-transit</th><th>Ingress</th><th>Mid</th><th>Egress</th><th>Altitude in / mid / out</th><th>Sun at mid</th><th>Status</th></tr></thead><tbody>' +
      shown.map(x => `<tr><td class="num">${fmtD(x.tc)}</td><td class="num">${fmtT(x.ingress)}</td><td class="num"><b>${fmtT(x.tc)}</b></td><td class="num">${fmtT(x.egress)}</td>` +
        `<td class="num">${x.altI.toFixed(0)}° / ${x.altM.toFixed(0)}° / ${x.altE.toFixed(0)}°</td><td class="num">${x.sunM.toFixed(0)}°</td><td><span class="st ${CH[x.status][0]}">${CH[x.status][1]}</span></td></tr>`).join('') + '</tbody></table>'
      : '<p class="lab-info" style="padding:12px">No transits with any part observable in this range.</p>';
    drawNights(t, jd1, jd2, list);
  }

  // one strip per night: darkness, the target's altitude, and the transit window
  function drawNights(t, jd1, jd2, list) {
    const nights = Math.round(jd2 - jd1), rowH = 15, top = 26, left = 64;
    const [ctx, W, H] = Lab.fit($('pl-plot'), w => (top + nights * rowH + 48) / w);
    ctx.clearRect(0, 0, W, H);
    const R = W - 12, x = h => left + (h - 16) / 16 * (R - left);           // 16:00 to 08:00 UT next day
    ctx.font = Lab.FONT; ctx.textAlign = 'center'; ctx.fillStyle = 'rgba(200,210,240,0.7)';
    for (let h = 16; h <= 32; h += 2) { ctx.fillText(String(h % 24).padStart(2, '0') + 'h', x(h), 14); ctx.strokeStyle = 'rgba(160,180,255,0.08)'; ctx.beginPath(); ctx.moveTo(x(h), top - 4); ctx.lineTo(x(h), top + nights * rowH); ctx.stroke(); }
    for (let n = 0; n < nights; n++) {
      const j0 = jd1 + n, y = top + n * rowH;
      for (let s = 0; s < 64; s++) {
        const h = 16 + 16 * s / 64, jd = j0 + h / 24, sa = PL.sunAlt(jd, site.lat, site.lon), ta = PL.alt(jd, t.raDeg, t.decDeg, site.lat, site.lon);
        const dark = sa < -18 ? 1 : sa < S.sunMax ? 0.75 : sa < 0 ? 0.35 : 0;
        ctx.fillStyle = `rgba(20,30,80,${0.15 + 0.65 * dark})`; ctx.fillRect(x(h), y, (R - left) / 64 + 0.5, rowH - 2);
        if (ta > S.minAlt && sa < S.sunMax) { ctx.fillStyle = 'rgba(108,184,255,0.18)'; ctx.fillRect(x(h), y, (R - left) / 64 + 0.5, rowH - 2); }
      }
      ctx.textAlign = 'right'; ctx.fillStyle = 'rgba(200,210,240,0.75)'; ctx.fillText(PL.dateOf(j0).toISOString().slice(5, 10), left - 6, y + rowH - 5);
    }
    const COL = { full: '#5ee6a8', usable: '#9be7c4', partial: '#ffd36e', none: 'rgba(255,138,138,0.6)' };
    list.forEach(tr => {
      const n = Math.floor(tr.tc - jd1 - 16 / 24 + 1e-9); if (n < 0 || n >= nights) return;
      const base = jd1 + n, h1 = (tr.ingress - base) * 24, h2 = (tr.egress - base) * 24, y = top + n * rowH;
      if (h2 < 16 || h1 > 32) return;
      ctx.fillStyle = COL[tr.status]; ctx.fillRect(x(Math.max(16, h1)), y + 3, x(Math.min(32, h2)) - x(Math.max(16, h1)), rowH - 8);
    });
    ctx.textAlign = 'left'; ctx.font = Lab.FONT; let lx = left, ly = top + nights * rowH + 18;
    [['full transit + baselines', COL.full], ['transit only', COL.usable], ['partial', COL.partial], ['not observable', COL.none], ['target up in darkness', 'rgba(108,184,255,0.5)']].forEach(([n, c]) => {
      ctx.fillStyle = c; ctx.fillRect(lx, ly - 9, 14, 9); ctx.fillStyle = 'rgba(220,228,250,0.85)'; ctx.fillText(n, lx + 18, ly); lx += ctx.measureText(n).width + 34;
      if (lx > W - 120) { lx = left; ly += 16; }
    });
  }
  Lab.onResize(run);
  run();
})();
