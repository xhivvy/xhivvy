/* Phase-curve explorer: a tidally locked planet on a circular orbit.
   Thermal emission from the Cowan & Agol (2011) dayside/nightside temperatures,
   a sinusoidal phase curve with a hotspot offset, Lambertian reflected light,
   a limb-darkened transit and a secondary eclipse. */
(() => {
  const root = document.getElementById('phaselab');
  if (!root) return;
  const $ = id => document.getElementById(id);

  const P = { Ts: 6300, aR: 4.5, k: 0.10, inc: 86, Per: 1.5, AB: 0.10, eps: 0.20, dlt: 10, Ag: 0.10, band: 'tess' };
  const DEF = [
    ['Ts', 'Star temperature T★', 2500, 10000, 50, v => v.toFixed(0) + ' K'],
    ['aR', 'Orbit size a / R★', 2, 25, 0.01, v => v.toFixed(1)],
    ['k', 'Planet size Rp / R★', 0.02, 0.18, 0.002, v => v.toFixed(3)],
    ['inc', 'Inclination i', 70, 90, 0.01, v => v.toFixed(1) + '°'],
    ['Per', 'Period P', 0.3, 10, 0.01, v => v.toFixed(2) + ' d'],
    ['AB', 'Bond albedo A_B', 0, 0.7, 0.01, v => v.toFixed(2)],
    ['eps', 'Heat redistribution ε', 0, 1, 0.01, v => v.toFixed(2)],
    ['dlt', 'Hotspot offset δ (east +)', -45, 45, 1, v => (v > 0 ? '+' : '') + v.toFixed(0) + '°'],
    ['Ag', 'Geometric albedo A_g', 0, 0.6, 0.01, v => v.toFixed(2)],
  ];
  const PRESETS = {
    'Hot Jupiter': { Ts: 6000, aR: 8, k: 0.11, inc: 88, Per: 2.5, AB: 0.10, eps: 0.15, dlt: 15, Ag: 0.05 },
    'Ultra-hot Jupiter': { Ts: 7400, aR: 3.2, k: 0.11, inc: 85, Per: 1.1, AB: 0.10, eps: 0.05, dlt: 5, Ag: 0.10 },
    'Warm Jupiter': { Ts: 5600, aR: 15, k: 0.10, inc: 89, Per: 6, AB: 0.30, eps: 0.50, dlt: 25, Ag: 0.15 },
    'Rocky planet, M dwarf': { Ts: 3300, aR: 7, k: 0.04, inc: 89, Per: 0.8, AB: 0.10, eps: 0.0, dlt: 0, Ag: 0.10 },
  };
  const BANDS = { tess: ['TESS (0.6–1.0 µm)', 0.6e-6, 1.0e-6], irac2: ['Spitzer 4.5 µm', 4.0e-6, 5.0e-6] };

  // ---------- build the controls
  const ctrls = $('pl-ctrls');
  DEF.forEach(([key, label, lo, hi, step, fmt]) => {
    const d = document.createElement('div'); d.className = 'ctrl';
    d.innerHTML = `<label for="pl-${key}">${label}</label><output id="pl-${key}-o"></output>` +
      `<input type="range" id="pl-${key}" min="${lo}" max="${hi}" step="${step}" value="${P[key]}">`;
    ctrls.appendChild(d);
    const inp = d.querySelector('input'), out = d.querySelector('output');
    const sync = () => { out.textContent = fmt(+inp.value); };
    inp.addEventListener('input', () => { P[key] = +inp.value; sync(); clearPreset(); recompute(); });
    sync();
  });
  function setAll(obj) {
    Object.assign(P, obj);
    DEF.forEach(([key, , , , , fmt]) => { const i = $('pl-' + key); i.value = P[key]; $('pl-' + key + '-o').textContent = fmt(P[key]); });
    recompute();
  }
  const pres = $('pl-presets');
  Object.keys(PRESETS).forEach(name => {
    const b = document.createElement('button'); b.type = 'button'; b.textContent = name;
    b.addEventListener('click', () => { setAll(PRESETS[name]); clearPreset(); b.classList.add('on'); if (sel) sel.value = ''; if (info) info.hidden = true; });
    pres.appendChild(b);
  });
  function clearPreset() { pres.querySelectorAll('button').forEach(b => b.classList.remove('on')); }

  // ---------- real planets (data in planets.js)
  let current = null;
  const sel = $('pl-planet'), info = $('pl-info');
  if (sel && window.PLANETS) {
    sel.innerHTML = '<option value="">Choose a real planet…</option>' +
      PLANETS.map(p => `<option value="${p.id}">${p.name}</option>`).join('');
    sel.addEventListener('change', () => loadPlanet(sel.value, true));
  }
  function loadPlanet(id, setHash) {
    const p = window.PlanetPhys && PlanetPhys.byId(id);
    current = p || null;
    if (!p) { info.hidden = true; return; }
    const atm = PlanetPhys.atmosphere(p), m = p.meas || {};
    clearPreset();
    P.band = 'tess'; bands.querySelectorAll('button').forEach((b, i) => b.classList.toggle('on', i === 0));
    setAll({ Ts: p.Ts, aR: p.aR, k: p.k, inc: p.inc, Per: +p.P.toFixed(2), AB: atm.AB, eps: atm.eps,
             dlt: m.offset ? Math.round(m.offset[0]) : 0, Ag: m.Ag != null ? m.Ag : 0.1 });
    if (sel) sel.value = p.id;
    const pm = (a, u) => a ? (a[1] == null ? `${a[0]}${u}` : a[1] === a[2] ? `${a[0]} ± ${a[1]}${u}` : `${a[0]} +${a[1]}/−${a[2]}${u}`) : null;
    const bits = [];
    if (m.eclTESS) bits.push(`published TESS eclipse depth <b>${pm(m.eclTESS, ' ppm')}</b>`);
    if (m.ampTESS) bits.push(`phase variation ${pm(m.ampTESS, ' ppm')} (${m.ampTESS[3]})`);
    if (m.Tday) bits.push(`dayside ${pm(m.Tday, ' K')} (${m.Tday[3]})`);
    if (m.Tnight) bits.push(`nightside ${pm(m.Tnight, ' K')} (${m.Tnight[3]})`);
    if (m.offset) bits.push(`offset ${pm(m.offset, '°')} (${m.offset[3]})`);
    if (m.note) bits.push(m.note);
    info.hidden = false;
    info.innerHTML = `<b>${p.name}</b>: star and orbit from the NASA Exoplanet Archive. Atmosphere: ${atm.how}` +
      (m.Ag != null ? `, A<sub>g</sub> = ${m.Ag} as measured` : '') + '.' +
      (bits.length ? `<br>Measured: ${bits.join('; ')}${m.src ? ` (${m.src})` : ''}.` : '<br>No phase-curve measurements listed on the results page yet.');
    if (setHash) try { history.replaceState(null, '', '#' + p.id); } catch (_) { location.hash = p.id; }
  }
  const bands = $('pl-bands');
  Object.entries(BANDS).forEach(([key, [name]]) => {
    const b = document.createElement('button'); b.type = 'button'; b.textContent = name; if (key === P.band) b.classList.add('on');
    b.addEventListener('click', () => { P.band = key; bands.querySelectorAll('button').forEach(x => x.classList.remove('on')); b.classList.add('on'); recompute(); });
    bands.appendChild(b);
  });

  // ---------- physics
  const C2 = 0.014388; // hc/k in m K
  function bandPhotons(T, l1, l2) {           // ∫ λ B_λ dλ, up to constants
    let s = 0; const n = 48;
    for (let i = 0; i < n; i++) {
      const l = l1 + (l2 - l1) * (i + 0.5) / n, x = C2 / (l * T);
      s += x > 700 ? 0 : 1 / (Math.pow(l, 4) * Math.expm1(x));
    }
    return s;
  }
  const U1 = 0.4, U2 = 0.25;
  const I = r => { const mu = Math.sqrt(Math.max(0, 1 - r * r)); return 1 - U1 * (1 - mu) - U2 * (1 - mu) * (1 - mu); };
  const STAR_TOT = Math.PI * (1 - U1 / 3 - U2 / 6);
  function overlap(z, k) {                    // area of overlap of unit circle and circle radius k at separation z
    if (z >= 1 + k) return 0;
    if (z <= 1 - k) return Math.PI * k * k;
    if (z <= k - 1) return Math.PI;
    const a = Math.acos(Math.max(-1, Math.min(1, (z * z + k * k - 1) / (2 * z * k))));
    const b = Math.acos(Math.max(-1, Math.min(1, (z * z + 1 - k * k) / (2 * z))));
    return k * k * a + b - 0.5 * Math.sqrt(Math.max(0, (-z + k + 1) * (z + k - 1) * (z - k + 1) * (z + k + 1)));
  }
  function transitDepth(z, k) {               // fractional loss of starlight, quadratic limb darkening
    if (z >= 1 + k) return 0;
    const r0 = Math.max(0, z - k), r1 = Math.min(1, z + k), n = 60;
    let s = 0;
    for (let i = 0; i < n; i++) {
      const r = r0 + (r1 - r0) * (i + 0.5) / n, dr = (r1 - r0) / n;
      let ang;
      if (z < 1e-9) ang = r < k ? Math.PI : 0;
      else { const c = (r * r + z * z - k * k) / (2 * r * z); ang = c <= -1 ? Math.PI : c >= 1 ? 0 : Math.acos(c); }
      s += I(r) * 2 * r * ang * dr;
    }
    return s / STAR_TOT;
  }
  const lambert = a => (Math.sin(a) + (Math.PI - a) * Math.cos(a)) / Math.PI;

  let M = {};       // derived quantities
  const N = 720, X0 = -0.25;   // phase grid from -0.25 to 0.75
  const curve = { ph: new Float64Array(N), tot: new Float64Array(N), pl: new Float64Array(N), th: new Float64Array(N), rf: new Float64Array(N) };

  function at(ph) {
    const th = 2 * Math.PI * ph, ci = Math.cos(P.inc * Math.PI / 180), si = Math.sin(P.inc * Math.PI / 180);
    const z = P.aR * Math.sqrt(Math.sin(th) ** 2 + (ci * Math.cos(th)) ** 2);
    const front = Math.cos(th) > 0;
    const vis = front ? 1 : 1 - overlap(z, P.k) / (Math.PI * P.k * P.k);
    const therm = M.Fn + (M.Fd - M.Fn) * (1 - Math.cos(th + P.dlt * Math.PI / 180)) / 2;
    const alpha = Math.acos(Math.max(-1, Math.min(1, -si * Math.cos(th))));
    const refl = M.Fr * lambert(alpha);
    const tr = front ? transitDepth(z, P.k) : 0;
    return { th: therm * vis, rf: refl * vis, pl: (therm + refl) * vis, tot: 1 - tr + (therm + refl) * vis, vis, z, front };
  }

  function recompute() {
    const [, l1, l2] = BANDS[P.band];
    const T0 = P.Ts / Math.sqrt(P.aR);
    const f = Math.pow(1 - P.AB, 0.25);
    const Td = T0 * f * Math.pow(2 / 3 - 5 / 12 * P.eps, 0.25);
    const Tn = T0 * f * Math.pow(P.eps / 4, 0.25);
    const Bs = bandPhotons(P.Ts, l1, l2);
    M = { T0, Td, Tn, Fd: P.k * P.k * bandPhotons(Td, l1, l2) / Bs, Fn: Tn > 1 ? P.k * P.k * bandPhotons(Tn, l1, l2) / Bs : 0, Fr: P.Ag * (P.k / P.aR) ** 2 };
    let mx = -1, mn = 1e9, mxph = 0;
    for (let i = 0; i < N; i++) {
      const ph = X0 + i / (N - 1), r = at(ph);
      curve.ph[i] = ph; curve.tot[i] = r.tot; curve.pl[i] = r.pl; curve.th[i] = r.th; curve.rf[i] = r.rf;
      const unocc = M.Fn + (M.Fd - M.Fn) * (1 - Math.cos(2 * Math.PI * ph + P.dlt * Math.PI / 180)) / 2 + M.Fr * lambert(Math.acos(Math.max(-1, Math.min(1, -Math.sin(P.inc * Math.PI / 180) * Math.cos(2 * Math.PI * ph)))));
      if (unocc > mx) { mx = unocc; mxph = ph; } if (unocc < mn) mn = unocc;
    }
    const b = P.aR * Math.cos(P.inc * Math.PI / 180);
    const arg = Math.sqrt(Math.max(0, (1 + P.k) ** 2 - b * b)) / (P.aR * Math.sin(P.inc * Math.PI / 180));
    const transits = b < 1 + P.k;
    const T14 = transits ? P.Per / Math.PI * Math.asin(Math.min(1, arg)) * 24 : 0;
    const ecl = M.Fd + M.Fr;   // flux lost at mid-eclipse (full phase)
    const R = {
      'Equilibrium T₀': M.T0.toFixed(0) + ' K',
      'Dayside T': M.Td.toFixed(0) + ' K',
      'Nightside T': M.Tn < 1 ? '0 K (ε = 0)' : M.Tn.toFixed(0) + ' K',
      'Eclipse depth': (ecl * 1e6).toFixed(ecl * 1e6 < 10 ? 1 : 0) + ' ppm',
      'Semi-amplitude': ((mx - mn) / 2 * 1e6).toFixed((mx - mn) * 1e6 < 20 ? 1 : 0) + ' ppm',
      'Peak at phase': (((mxph % 1) + 1) % 1).toFixed(3),
      'Transit depth': transits ? (P.k * P.k * 100).toFixed(2) + ' %' : 'no transit',
      'Duration T₁₄': transits ? T14.toFixed(2) + ' h' : '–',
      'Impact parameter b': b.toFixed(2),
    };
    $('pl-read').innerHTML = Object.entries(R).map(([k, v]) => `<div><span>${k}</span><b>${v}</b></div>`).join('');
    drawLC(); drawOrbit(); drawDisk();
  }

  // ---------- canvases
  function fit(cv, aspect) {
    const dpr = Math.min(2, window.devicePixelRatio || 1), w = cv.clientWidth, h = Math.round(w * aspect);
    cv.style.height = h + 'px';
    if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); }
    const ctx = cv.getContext('2d'); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return [ctx, w, h];
  }
  const cvO = $('pl-orbit'), cvD = $('pl-disk'), cvL = $('pl-lc');
  let phase = 0.32, playing = !(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const FONT = '11px "JetBrains Mono", monospace';

  function starColour(T) {     // rough blackbody tint
    const t = Math.max(0, Math.min(1, (T - 3000) / 7000));
    const r = 255, g = Math.round(150 + 95 * Math.min(1, t * 1.6)), b = Math.round(70 + 185 * t);
    return [Math.min(255, r - Math.round(40 * Math.max(0, t - 0.6))), g, b];
  }
  function inferno(t) {
    t = Math.max(0, Math.min(1, t));
    const S = [[0, 0, 4], [40, 11, 84], [101, 21, 110], [159, 42, 99], [212, 72, 66], [245, 125, 21], [250, 193, 39], [252, 255, 164]];
    const x = t * (S.length - 1), i = Math.min(S.length - 2, Math.floor(x)), f = x - i;
    return S[i].map((v, j) => v + (S[i + 1][j] - v) * f);
  }
  const tNorm = T => Math.log(Math.max(T, 200) / 200) / Math.log(5000 / 200);

  function drawOrbit() {
    const [ctx, W, H] = fit(cvO, 0.58);
    ctx.clearRect(0, 0, W, H);
    const cx = W / 2, cy = H * 0.47, R = Math.min(W * (W < 500 ? 0.27 : 0.33), H * 0.9), ry = R * 0.36;
    const th = 2 * Math.PI * phase, px = cx + R * Math.sin(th), py = cy + ry * Math.cos(th);
    const sc = starColour(P.Ts), rs = Math.max(14, Math.min(46, R / P.aR * 1.1)), rp = Math.max(7, rs * P.k * 2.4);
    // orbit
    ctx.strokeStyle = 'rgba(160,180,255,0.25)'; ctx.setLineDash([3, 5]); ctx.lineWidth = 1;
    ctx.beginPath(); ctx.ellipse(cx, cy, R, ry, 0, 0, 2 * Math.PI); ctx.stroke(); ctx.setLineDash([]);
    // labels
    ctx.font = FONT; ctx.fillStyle = 'rgba(200,210,240,0.55)'; ctx.textAlign = 'center';
    ctx.fillText('transit · φ = 0', cx, cy + ry + 26); ctx.fillText('eclipse · φ = 0.5', cx, cy - ry - 16);
    ctx.textAlign = 'left'; ctx.fillText('φ = 0.25', cx + R + 8, cy + 4);
    ctx.textAlign = 'right'; ctx.fillText('φ = 0.75', cx - R - 8, cy + 4);
    ctx.textAlign = 'center'; ctx.fillStyle = 'rgba(200,210,240,0.8)'; ctx.fillText('↓ to Earth', cx, H - 8);
    const drawPlanet = () => {
      const a = Math.atan2(cy - py, cx - px), h = a - P.dlt * Math.PI / 180;
      ctx.save(); ctx.beginPath(); ctx.arc(px, py, rp, 0, 2 * Math.PI); ctx.clip();
      const nc = inferno(tNorm(M.Tn) * 0.9); ctx.fillStyle = `rgb(${nc.map(Math.round)})`; ctx.fillRect(px - rp, py - rp, 2 * rp, 2 * rp);
      ctx.fillStyle = 'rgba(40,50,110,0.55)'; ctx.fillRect(px - rp, py - rp, 2 * rp, 2 * rp);
      const dc = inferno(tNorm(M.Td));
      const g = ctx.createRadialGradient(px + rp * 0.7 * Math.cos(h), py + rp * 0.7 * Math.sin(h), 0, px + rp * 0.7 * Math.cos(h), py + rp * 0.7 * Math.sin(h), rp * 1.7);
      g.addColorStop(0, `rgba(${dc.map(Math.round)},1)`); g.addColorStop(0.55, `rgba(${dc.map(Math.round)},0.55)`); g.addColorStop(1, `rgba(${dc.map(Math.round)},0)`);
      ctx.fillStyle = g; ctx.fillRect(px - rp, py - rp, 2 * rp, 2 * rp);
      ctx.restore();
      ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(px, py, rp, 0, 2 * Math.PI); ctx.stroke();
      // hotspot tick
      ctx.strokeStyle = 'rgba(255,220,150,0.9)'; ctx.beginPath();
      ctx.moveTo(px + rp * Math.cos(h), py + rp * Math.sin(h)); ctx.lineTo(px + (rp + 9) * Math.cos(h), py + (rp + 9) * Math.sin(h)); ctx.stroke();
    };
    const drawStar = () => {
      const g = ctx.createRadialGradient(cx, cy, 0, cx, cy, rs * 3.2);
      g.addColorStop(0, `rgba(${sc},1)`); g.addColorStop(0.3, `rgba(${sc},0.9)`); g.addColorStop(0.32, `rgba(${sc},0.35)`); g.addColorStop(1, `rgba(${sc},0)`);
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, rs * 3.2, 0, 2 * Math.PI); ctx.fill();
    };
    if (Math.cos(th) < 0) { drawPlanet(); drawStar(); } else { drawStar(); drawPlanet(); }
    $('pl-phase-o').textContent = 'φ = ' + phase.toFixed(3);
  }

  let diskImg = null;
  function drawDisk() {
    const [ctx, W, H] = fit(cvD, 1);
    ctx.clearRect(0, 0, W, H);
    const n = 120, d = P.dlt * Math.PI / 180, th = 2 * Math.PI * phase;
    const hx = -Math.sin(th + d), hz = -Math.cos(th + d);      // hotspot direction (z towards Earth)
    const sx = -Math.sin(th), sz = -Math.cos(th);              // substellar direction
    if (!diskImg) diskImg = ctx.createImageData(n, n);
    const D = diskImg.data;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n * 2 - 1, v = 1 - (j + 0.5) / n * 2, rr = u * u + v * v, o = 4 * (j * n + i);
      if (rr > 1) { D[o + 3] = 0; continue; }
      const w = Math.sqrt(1 - rr), mu = u * hx + w * hz;
      const T = M.Tn + (M.Td - M.Tn) * Math.pow((1 + mu) / 2, 1.6);
      let c = inferno(tNorm(T));
      const lit = u * sx + w * sz;                             // reflected starlight on the dayside
      if (P.Ag > 0 && lit > 0) c = c.map((x, q) => x + (255 - x) * 0.35 * P.Ag * 2 * lit * (q === 2 ? 0.9 : 1));
      const limb = 0.75 + 0.25 * w;
      D[o] = c[0] * limb; D[o + 1] = c[1] * limb; D[o + 2] = c[2] * limb; D[o + 3] = 255;
    }
    const off = (drawDisk.off ||= document.createElement('canvas')); off.width = n; off.height = n;
    off.getContext('2d').putImageData(diskImg, 0, 0);
    const s = Math.min(W, H) * 0.62, x0 = (W - s) / 2, y0 = (H - s) / 2 - 6;
    ctx.save(); ctx.beginPath(); ctx.arc(W / 2, y0 + s / 2, Math.min(W, H) * 0.46, 0, 2 * Math.PI); ctx.clip();
    ctx.fillStyle = 'rgba(4,6,16,0.9)'; ctx.fill();
    ctx.imageSmoothingEnabled = true; ctx.drawImage(off, x0, y0, s, s);
    // star limb crossing during eclipse / transit
    const r = at(phase);
    if (r.z < 1 + P.k) {
      const ci = Math.cos(P.inc * Math.PI / 180);
      const dx = P.aR * Math.sin(th), dy = -P.aR * ci * Math.cos(th);   // planet relative to star (stellar radii)
      const scale = s / 2 / P.k, scx = x0 + s / 2 - dx * scale, scy = y0 + s / 2 - dy * scale;
      const sc = starColour(P.Ts);
      ctx.save(); ctx.beginPath(); ctx.arc(scx, scy, scale, 0, 2 * Math.PI);
      if (r.front) { ctx.strokeStyle = `rgba(${sc},0.9)`; ctx.lineWidth = 2; ctx.stroke(); }
      else { ctx.fillStyle = `rgba(${sc},0.96)`; ctx.fill(); }
      ctx.restore();
    }
    ctx.restore();
    ctx.strokeStyle = 'rgba(160,180,255,0.2)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(W / 2, y0 + s / 2, Math.min(W, H) * 0.46, 0, 2 * Math.PI); ctx.stroke();
    ctx.font = FONT; ctx.textAlign = 'center';
    const lab = r.front && r.z < 1 + P.k ? 'in transit' : !r.front && r.vis < 1 ? (r.vis <= 0.001 ? 'hidden behind the star' : 'entering / leaving eclipse') : Math.cos(th) > 0.85 ? 'mostly nightside' : Math.cos(th) < -0.85 ? 'mostly dayside' : 'part day, part night';
    const tw = ctx.measureText(lab).width + 14;
    ctx.fillStyle = 'rgba(8,11,24,0.8)'; ctx.beginPath(); ctx.roundRect ? ctx.roundRect(W / 2 - tw / 2, H - 20, tw, 18, 9) : ctx.rect(W / 2 - tw / 2, H - 20, tw, 18); ctx.fill();
    ctx.fillStyle = 'rgba(220,228,250,0.9)'; ctx.fillText(lab, W / 2, H - 7);
  }

  function drawLC() {
    const [ctx, W, H] = fit(cvL, W_ASPECT());
    ctx.clearRect(0, 0, W, H);
    const L = 58, Rm = 14, gap = 34, hTop = (H - gap - 44) * 0.42, hBot = (H - gap - 44) * 0.58;
    const panels = [
      { y0: 8, h: hTop, data: curve.tot, label: 'Total flux (star = 1)', fmt: v => v.toFixed(4), scale: 1 },
      { y0: 8 + hTop + gap, h: hBot, data: curve.pl, label: 'Planet only (ppm)', fmt: v => v.toFixed(0), scale: 1e6, extra: [[curve.th, 'rgba(255,140,90,0.7)', 'thermal'], [curve.rf, 'rgba(140,190,255,0.8)', 'reflected']] },
    ];
    const xs = ph => L + (ph - X0) * (W - L - Rm);
    panels.forEach(p => {
      let mn = Infinity, mx = -Infinity;
      for (let i = 0; i < N; i++) { const v = p.data[i] * p.scale; if (v < mn) mn = v; if (v > mx) mx = v; }
      if (p.scale === 1e6) mn = Math.min(0, mn);
      const pad = (mx - mn) * 0.1 || 1; mn -= pad; mx += pad;
      const ys = v => p.y0 + p.h - (v * p.scale - mn) / (mx - mn) * p.h;
      ctx.strokeStyle = 'rgba(160,180,255,0.14)'; ctx.lineWidth = 1; ctx.strokeRect(L, p.y0, W - L - Rm, p.h);
      ctx.font = FONT; ctx.fillStyle = 'rgba(200,210,240,0.6)'; ctx.textAlign = 'right';
      for (let k = 0; k <= 3; k++) {
        const v = mn + (mx - mn) * k / 3, y = p.y0 + p.h - p.h * k / 3;
        ctx.fillText(p.fmt(v), L - 6, y + 4);
        ctx.strokeStyle = 'rgba(160,180,255,0.07)'; ctx.beginPath(); ctx.moveTo(L, y); ctx.lineTo(W - Rm, y); ctx.stroke();
      }
      ctx.textAlign = 'left';
      (p.extra || []).forEach(([arr, col, name], q) => {
        ctx.strokeStyle = col; ctx.setLineDash([4, 4]); ctx.lineWidth = 1.2; ctx.beginPath();
        for (let i = 0; i < N; i++) { const x = xs(curve.ph[i]), y = ys(arr[i]); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
        ctx.stroke(); ctx.setLineDash([]);
      });
      ctx.strokeStyle = '#ffd36e'; ctx.lineWidth = 2; ctx.shadowColor = 'rgba(255,211,110,0.6)'; ctx.shadowBlur = 8; ctx.beginPath();
      for (let i = 0; i < N; i++) { const x = xs(curve.ph[i]), y = ys(p.data[i]); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
      ctx.stroke(); ctx.shadowBlur = 0;
      // current phase marker
      let ph = ((phase - X0) % 1 + 1) % 1 + X0;
      const r = at(ph), v = p.scale === 1 ? r.tot : r.pl;
      ctx.strokeStyle = 'rgba(255,255,255,0.25)'; ctx.beginPath(); ctx.moveTo(xs(ph), p.y0); ctx.lineTo(xs(ph), p.y0 + p.h); ctx.stroke();
      ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(xs(ph), ys(v), 4, 0, 2 * Math.PI); ctx.fill();
      // panel label and legend, drawn last so they sit on top
      const narrow = W < 560, ex = p.extra || [];
      const lw = ctx.measureText(p.label).width + 12 + (ex.length && !narrow ? 210 : 0);
      const lx = ex.length ? L + 2 : W - Rm - lw - 2;
      ctx.fillStyle = 'rgba(8,11,24,0.88)'; ctx.fillRect(lx, p.y0 + 2, lw, 19);
      ctx.fillStyle = 'rgba(230,236,255,0.9)'; ctx.fillText(p.label, lx + 6, p.y0 + 15);
      ex.forEach(([, col, name], q) => {
        const x = narrow ? L + 8 + q * 92 : L + 8 + ctx.measureText(p.label).width + 18 + q * 100, y = narrow ? p.y0 + p.h + 0 - 6 : p.y0 + 15;
        if (narrow) { ctx.fillStyle = 'rgba(8,11,24,0.88)'; ctx.fillRect(x - 4, y - 12, 90, 16); }
        ctx.fillStyle = col; ctx.fillText('- - ' + name, x, y);
      });
    });
    ctx.fillStyle = 'rgba(200,210,240,0.6)'; ctx.textAlign = 'center'; ctx.font = FONT;
    for (let k = 0; k <= 4; k++) { const ph = X0 + k * 0.25; ctx.fillText(ph.toFixed(2), xs(ph), H - 20); }
    ctx.fillText('orbital phase φ', L + (W - L - Rm) / 2, H - 1);
  }
  const W_ASPECT = () => (cvL.clientWidth < 600 ? 0.75 : 0.36);

  // ---------- phase control and animation
  const ph = $('pl-phase'), play = $('pl-play');
  ph.value = phase;
  ph.addEventListener('input', () => { phase = +ph.value; playing = false; play.textContent = 'Play'; drawOrbit(); drawDisk(); drawLC(); });
  play.textContent = playing ? 'Pause' : 'Play';
  play.addEventListener('click', () => { playing = !playing; play.textContent = playing ? 'Pause' : 'Play'; if (playing) { last = performance.now(); requestAnimationFrame(tick); } });
  let last = performance.now(), onScreen = true;
  function tick(now) {
    if (!playing) return;
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    if (onScreen && !document.hidden) {
      phase = (phase + dt * 0.06) % 1; ph.value = phase;
      drawOrbit(); drawDisk(); drawLC();
    }
    requestAnimationFrame(tick);
  }
  if ('IntersectionObserver' in window) new IntersectionObserver(es => { onScreen = es[0].isIntersecting; }).observe(root);
  window.addEventListener('resize', () => { drawOrbit(); drawDisk(); drawLC(); });
  recompute();
  const fromHash = () => { const id = (location.hash || '').slice(1); if (id && window.PlanetPhys && PlanetPhys.byId(id)) loadPlanet(id, false); };
  fromHash(); window.addEventListener('hashchange', fromHash);
  if (playing) requestAnimationFrame(tick);
})();
