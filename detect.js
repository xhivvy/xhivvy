/* "Can I detect it?": expected signal-to-noise of a TESS secondary eclipse and phase variation.
   Noise: Kunimoto et al. (2022) 1-hour noise model. Signal: published values or a simple model. */
(() => {
  const root = document.getElementById('detect');
  if (!root || !window.PLANETS) return;
  const PP = PlanetPhys, $ = id => document.getElementById(id);
  const S = { Tmag: 9.0, D: 300, A: 150, T14: 2.5, P: 1.2, sectors: 2, best: 0 };
  const DUTY = 0.9, SECTOR = 27.4; // days per sector, fraction of time with usable data

  const C2 = 0.014388;
  const band = T => { let s = 0; for (let i = 0; i < 48; i++) { const l = 0.6e-6 + 0.4e-6 * (i + 0.5) / 48, x = C2 / (l * T); s += x > 700 ? 0 : 1 / (l ** 4 * Math.expm1(x)); } return s; };
  function model(p) {   // TESS-band dayside depth and semi-amplitude from the explorer's model
    const atm = PP.atmosphere(p), t0 = PP.T0(p), f = (1 - atm.AB) ** 0.25;
    const Td = t0 * f * (2 / 3 - 5 / 12 * atm.eps) ** 0.25, Tn = t0 * f * (atm.eps / 4) ** 0.25;
    const Ag = p.meas && p.meas.Ag != null ? p.meas.Ag : 0.1, Fr = Ag * (p.k / p.aR) ** 2;
    const Fd = p.k ** 2 * band(Td) / band(p.Ts), Fn = Tn > 1 ? p.k ** 2 * band(Tn) / band(p.Ts) : 0;
    return { D: (Fd + Fr) * 1e6, A: ((Fd - Fn) / 2 + Fr / 2) * 1e6, atm };
  }

  const ctl = Lab.sliders($('dt-ctrls'), [
    ['Tmag', 'TESS magnitude', 4, 15, 0.1, v => v.toFixed(1)],
    ['D', 'Eclipse depth', 1, 2000, 1, v => v.toFixed(0) + ' ppm'],
    ['A', 'Phase semi-amplitude', 0, 1000, 1, v => v.toFixed(0) + ' ppm'],
    ['T14', 'Eclipse duration', 0.3, 8, 0.05, v => v.toFixed(2) + ' h'],
    ['P', 'Orbital period', 0.3, 10, 0.01, v => v.toFixed(2) + ' d'],
    ['sectors', 'Number of sectors', 1, 40, 1, v => v.toFixed(0) + (v === 1 ? ' sector' : ' sectors')],
  ], S, () => { $('dt-planet').value = ''; $('dt-src').textContent = ''; draw(); });
  Lab.buttons($('dt-noise'), [[0, 'Typical star (50th percentile)'], [1, 'Quiet star (10th percentile)']], 0, k => { S.best = k; draw(); });

  $('dt-planet').innerHTML = '<option value="">Choose a real planet…</option>' + PLANETS.map(p => `<option value="${p.id}">${p.name}</option>`).join('');
  $('dt-planet').addEventListener('change', e => load(e.target.value, true));
  function load(id, setHash) {
    const p = PP.byId(id); if (!p) return;
    const m = p.meas || {}, mod = model(p);
    let D = mod.D, A = mod.A, srcD = 'model', srcA = 'model';
    if (m.eclTESS) { D = m.eclTESS[0]; srcD = 'published'; }
    if (m.ampTESS) { A = /peak-to-peak/.test(m.ampTESS[3]) ? m.ampTESS[0] / 2 : m.ampTESS[0]; srcA = /peak-to-peak/.test(m.ampTESS[3]) ? 'published peak-to-peak ÷ 2' : 'published (' + m.ampTESS[3] + ')'; }
    ctl.setAll({ Tmag: +p.Tmag.toFixed(1), D: Math.max(1, Math.round(D)), A: Math.round(A), T14: +PP.T14(p).toFixed(2), P: +p.P.toFixed(2) });
    $('dt-planet').value = p.id;
    $('dt-src').innerHTML = `${p.name}: magnitude, duration and period from the NASA Exoplanet Archive. Eclipse depth: <b>${srcD}</b>${srcD === 'model' ? ` (explorer model, ${mod.atm.how})` : m.src ? ` (${m.src})` : ''}. Semi-amplitude: <b>${srcA}</b>.`;
    if (setHash) try { history.replaceState(null, '', '#' + p.id); } catch (_) {}
    draw();
  }

  function calc(sectors) {
    const sig = PP.sigma1h(S.Tmag, !!S.best);
    const nEcl = sectors * SECTOR * DUTY / S.P, hIn = nEcl * S.T14, hTot = sectors * SECTOR * 24 * DUTY;
    const snD = S.D / (sig / Math.sqrt(Math.max(hIn, 1e-9))), snA = S.A / (sig * Math.sqrt(2 / hTot));
    return { sig, nEcl, hIn, hTot, snD, snA };
  }
  function need(key, target) { for (let n = 1; n <= 200; n++) if (calc(n)[key] >= target) return n; return null; }

  function draw() {
    const r = calc(S.sectors), n3 = need('snD', 3), n5 = need('snD', 5), a3 = need('snA', 3);
    const verdict = r.snD >= 5 ? 'Clear detection' : r.snD >= 3 ? 'Tentative detection' : 'Not detectable yet';
    $('dt-verdict').textContent = verdict;
    $('dt-verdict').className = 'dt-verdict ' + (r.snD >= 5 ? 'ok' : r.snD >= 3 ? 'meh' : 'no');
    Lab.readouts($('dt-read'), {
      '1-hour noise': r.sig.toFixed(0) + ' ppm',
      'Eclipses observed': r.nEcl.toFixed(0),
      'Hours in eclipse': r.hIn.toFixed(0) + ' h',
      'Eclipse S/N': r.snD.toFixed(1) + 'σ',
      'Phase-curve S/N': r.snA.toFixed(1) + 'σ',
      'Sectors for 3σ / 5σ eclipse': `${n3 ?? '>200'} / ${n5 ?? '>200'}`,
      'Sectors for 3σ phase curve': `${a3 ?? '>200'}`,
    });

    // S/N against number of sectors
    const [ctx, W, H] = Lab.fit($('dt-plot'), w => (w < 560 ? 1.35 : 0.42));
    ctx.clearRect(0, 0, W, H);
    const half = W >= 720, w1 = half ? W * 0.56 : W, h1 = half ? H : H * 0.55;
    const ns = Array.from({ length: 40 }, (_, i) => i + 1), d = ns.map(n => calc(n));
    const ymax = Math.max(6, ...d.map(x => Math.max(x.snD, x.snA))) * 1.08;
    const f = Lab.frame(ctx, { x: 0, y: 0, w: w1, h: h1 }, { x0: 0, x1: 40, y0: 0, y1: ymax, xlabel: 'sectors of TESS data', ylabel: 'signal-to-noise', title: 'S/N grows as √(time)', yfmt: v => v.toFixed(0) });
    f.clip();
    [[3, 'rgba(255,211,110,0.5)'], [5, 'rgba(94,230,168,0.5)']].forEach(([s, c]) => { ctx.strokeStyle = c; ctx.setLineDash([4, 4]); ctx.beginPath(); ctx.moveTo(f.L, f.ty(s)); ctx.lineTo(f.R, f.ty(s)); ctx.stroke(); ctx.setLineDash([]); });
    Lab.line(ctx, f, ns, d.map(x => x.snD), '#ff9e5e', 2, null, true);
    Lab.line(ctx, f, ns, d.map(x => x.snA), '#6cb8ff', 2, null, true);
    ctx.strokeStyle = 'rgba(255,255,255,0.3)'; ctx.beginPath(); ctx.moveTo(f.tx(S.sectors), f.T); ctx.lineTo(f.tx(S.sectors), f.B); ctx.stroke();
    ctx.restore();
    Lab.label(ctx, 'eclipse', f.L + 8, f.T + 16, '#ff9e5e'); Lab.label(ctx, 'phase curve', f.L + 72, f.T + 16, '#6cb8ff');
    Lab.label(ctx, '3σ', f.R - 4, f.ty(3) - 3, 'rgba(255,211,110,0.9)', 'right'); Lab.label(ctx, '5σ', f.R - 4, f.ty(5) - 3, 'rgba(94,230,168,0.9)', 'right');

    // noise model against magnitude
    const box = half ? { x: w1 + 10, y: 0, w: W - w1 - 10, h: H } : { x: 0, y: h1 + 8, w: W, h: H - h1 - 8 };
    const ms = []; for (let m = 4; m <= 15; m += 0.1) ms.push(m);
    const g = Lab.frame(ctx, box, { x0: 4, x1: 15, y0: 30, y1: 20000, ylog: true, xlabel: 'TESS magnitude', ylabel: '1-hour noise (ppm)', title: 'Noise model', yfmt: v => v >= 1000 ? v / 1000 + 'k' : v + '' });
    g.clip();
    Lab.line(ctx, g, ms, ms.map(m => PP.sigma1h(m, false)), '#c792ea', 1.8);
    Lab.line(ctx, g, ms, ms.map(m => PP.sigma1h(m, true)), 'rgba(199,146,234,0.55)', 1.4, [4, 4]);
    ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(g.tx(S.Tmag), g.ty(r.sig), 4.5, 0, 7); ctx.fill();
    ctx.restore();
    Lab.label(ctx, 'typical', g.L + 8, g.T + 16, '#c792ea'); Lab.label(ctx, 'quiet', g.L + 70, g.T + 16, 'rgba(199,146,234,0.8)');
  }

  Lab.onResize(draw);
  const fromHash = () => { const id = location.hash.slice(1); if (PP.byId(id)) load(id, false); };
  draw(); fromHash(); window.addEventListener('hashchange', fromHash);
})();
