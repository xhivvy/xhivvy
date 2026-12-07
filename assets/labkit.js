/* Small shared toolkit for the interactive labs: canvases, plots, sliders, colour maps.
   Each lab page loads this first, then its own script. */
window.Lab = (() => {
  const FONT = '11px "JetBrains Mono", ui-monospace, monospace';
  const css = name => getComputedStyle(document.body).getPropertyValue(name).trim() || '#6cb8ff';

  // size a canvas to its CSS width (and an aspect ratio), for sharp drawing on any screen
  function fit(cv, aspect, minH = 0) {
    const dpr = Math.min(2, window.devicePixelRatio || 1), w = cv.clientWidth || cv.parentNode.clientWidth;
    const h = Math.max(minH, Math.round(w * (typeof aspect === 'function' ? aspect(w) : aspect)));
    cv.style.height = h + 'px';
    if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); }
    const ctx = cv.getContext('2d'); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return [ctx, w, h];
  }

  // "nice" tick values between lo and hi
  function ticks(lo, hi, n = 5, log = false) {
    if (log) {
      const out = [];
      for (let e = Math.floor(Math.log10(lo)); e <= Math.ceil(Math.log10(hi)); e++) { const v = 10 ** e; if (v >= lo * 0.999 && v <= hi * 1.001) out.push(v); }
      return out;
    }
    const span = hi - lo || 1, raw = span / n, mag = 10 ** Math.floor(Math.log10(raw));
    const step = [1, 2, 2.5, 5, 10].map(m => m * mag).find(s => span / s <= n + 1) || mag * 10;
    const out = []; for (let v = Math.ceil(lo / step) * step; v <= hi + step * 1e-9; v += step) out.push(+v.toPrecision(12));
    return out;
  }
  const fmtNum = v => { const a = Math.abs(v); return a === 0 ? '0' : a >= 1e4 || a < 1e-3 ? v.toExponential(0) : +v.toPrecision(4) + ''; };

  // a plot frame: returns transforms and draws axes, grid and labels
  function frame(ctx, box, opt) {
    const { x0, x1, y0, y1, xlabel = '', ylabel = '', xlog = false, ylog = false, title = '' } = opt;
    const L = box.x + (opt.padL ?? 54), R = box.x + box.w - (opt.padR ?? 12), T = box.y + (opt.padT ?? (title ? 24 : 10)), B = box.y + box.h - (opt.padB ?? 34);
    const tx = v => xlog ? L + (Math.log10(v) - Math.log10(x0)) / (Math.log10(x1) - Math.log10(x0)) * (R - L) : L + (v - x0) / (x1 - x0) * (R - L);
    const ty = v => ylog ? B - (Math.log10(v) - Math.log10(y0)) / (Math.log10(y1) - Math.log10(y0)) * (B - T) : B - (v - y0) / (y1 - y0) * (B - T);
    const ix = px => xlog ? 10 ** (Math.log10(x0) + (px - L) / (R - L) * (Math.log10(x1) - Math.log10(x0))) : x0 + (px - L) / (R - L) * (x1 - x0);
    const iy = py => ylog ? 10 ** (Math.log10(y0) + (B - py) / (B - T) * (Math.log10(y1) - Math.log10(y0))) : y0 + (B - py) / (B - T) * (y1 - y0);
    ctx.save();
    ctx.fillStyle = 'rgba(8,12,30,0.55)'; ctx.fillRect(L, T, R - L, B - T);
    ctx.font = FONT; ctx.lineWidth = 1;
    const xt = opt.xticks || ticks(x0, x1, Math.max(2, Math.floor((R - L) / 80)), xlog), yt = opt.yticks || ticks(y0, y1, Math.max(2, Math.floor((B - T) / 40)), ylog);
    ctx.textAlign = 'center'; ctx.fillStyle = 'rgba(200,210,240,0.65)';
    xt.forEach(v => { const x = tx(v); ctx.strokeStyle = 'rgba(160,180,255,0.08)'; ctx.beginPath(); ctx.moveTo(x, T); ctx.lineTo(x, B); ctx.stroke(); ctx.fillText((opt.xfmt || fmtNum)(v), x, B + 14); });
    ctx.textAlign = 'right';
    yt.forEach(v => { const y = ty(v); ctx.strokeStyle = 'rgba(160,180,255,0.08)'; ctx.beginPath(); ctx.moveTo(L, y); ctx.lineTo(R, y); ctx.stroke(); ctx.fillText((opt.yfmt || fmtNum)(v), L - 6, y + 4); });
    ctx.strokeStyle = 'rgba(160,180,255,0.22)'; ctx.strokeRect(L, T, R - L, B - T);
    ctx.fillStyle = 'rgba(210,218,245,0.8)'; ctx.textAlign = 'center';
    if (xlabel) ctx.fillText(xlabel, (L + R) / 2, B + 29);
    if (ylabel) { ctx.save(); ctx.translate(box.x + 11, (T + B) / 2); ctx.rotate(-Math.PI / 2); ctx.fillText(ylabel, 0, 0); ctx.restore(); }
    if (title) { ctx.textAlign = 'left'; ctx.fillStyle = 'rgba(235,240,255,0.92)'; ctx.fillText(title, L, T - 8); }
    ctx.restore();
    return { L, R, T, B, tx, ty, ix, iy, clip() { ctx.save(); ctx.beginPath(); ctx.rect(L, T, R - L, B - T); ctx.clip(); } };
  }

  function line(ctx, f, xs, ys, col, w = 1.6, dash = null, glow = false) {
    ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = w; if (dash) ctx.setLineDash(dash);
    if (glow) { ctx.shadowColor = col; ctx.shadowBlur = 8; }
    ctx.beginPath(); let on = false;
    for (let i = 0; i < xs.length; i++) {
      const y = ys[i]; if (!isFinite(y)) { on = false; continue; }
      const X = f.tx(xs[i]), Y = f.ty(y); on ? ctx.lineTo(X, Y) : ctx.moveTo(X, Y); on = true;
    }
    ctx.stroke(); ctx.restore();
  }
  function dots(ctx, f, xs, ys, col, r = 1.6) {
    ctx.fillStyle = col;
    for (let i = 0; i < xs.length; i++) { const X = f.tx(xs[i]), Y = f.ty(ys[i]); ctx.fillRect(X - r, Y - r, 2 * r, 2 * r); }
  }
  function label(ctx, text, x, y, col = 'rgba(230,236,255,0.9)', align = 'left') {
    ctx.save(); ctx.font = FONT; ctx.textAlign = align; const w = ctx.measureText(text).width + 10;
    const x0 = align === 'left' ? x - 5 : align === 'right' ? x - w + 5 : x - w / 2;
    ctx.fillStyle = 'rgba(8,11,24,0.85)'; ctx.fillRect(x0, y - 12, w, 17); ctx.fillStyle = col; ctx.fillText(text, x, y); ctx.restore();
  }

  // slider rows: spec = [key, label, min, max, step, format]; state object is updated in place
  function sliders(host, spec, state, onChange) {
    const api = {};
    spec.forEach(([key, lab, lo, hi, step, fmt]) => {
      const d = document.createElement('div'); d.className = 'ctrl';
      const id = host.id + '-' + key;
      d.innerHTML = `<label for="${id}">${lab}</label><output id="${id}-o"></output><input type="range" id="${id}" min="${lo}" max="${hi}" step="${step}" value="${state[key]}">`;
      host.appendChild(d);
      const inp = d.querySelector('input'), out = d.querySelector('output');
      const sync = () => { out.textContent = fmt(+inp.value); };
      inp.addEventListener('input', () => { state[key] = +inp.value; sync(); onChange(key); });
      sync();
      api[key] = v => { state[key] = v; inp.value = v; sync(); };
    });
    api.setAll = obj => { Object.entries(obj).forEach(([k, v]) => api[k] && api[k](v)); };
    return api;
  }
  // a row of toggle buttons; returns a setter
  function buttons(host, items, current, onPick) {
    const bs = items.map(([key, text]) => {
      const b = document.createElement('button'); b.type = 'button'; b.textContent = text; if (key === current) b.classList.add('on');
      b.addEventListener('click', () => { set(key); onPick(key); }); host.appendChild(b); return [key, b];
    });
    function set(key) { bs.forEach(([k, b]) => b.classList.toggle('on', k === key)); }
    return set;
  }
  function readouts(host, obj) { host.innerHTML = Object.entries(obj).map(([k, v]) => `<div><span>${k}</span><b>${v}</b></div>`).join(''); }

  // colour maps
  const MAPS = {
    inferno: [[0, 0, 4], [40, 11, 84], [101, 21, 110], [159, 42, 99], [212, 72, 66], [245, 125, 21], [250, 193, 39], [252, 255, 164]],
    gray: [[0, 0, 0], [255, 255, 255]],
    ice: [[4, 6, 19], [28, 40, 100], [50, 110, 190], [120, 190, 230], [230, 245, 255]],
  };
  function cmap(t, name = 'inferno') {
    const S = MAPS[name]; t = Math.max(0, Math.min(1, t));
    const x = t * (S.length - 1), i = Math.min(S.length - 2, Math.floor(x)), f = x - i;
    return [S[i][0] + (S[i + 1][0] - S[i][0]) * f, S[i][1] + (S[i + 1][1] - S[i][1]) * f, S[i][2] + (S[i + 1][2] - S[i][2]) * f];
  }
  // draw a Float array (n x n) as an image into a box, values mapped lo..hi
  function image(ctx, data, n, m, box, lo, hi, map = 'gray') {
    const off = document.createElement('canvas'); off.width = n; off.height = m;
    const oc = off.getContext('2d'), im = oc.createImageData(n, m), D = im.data;
    for (let i = 0; i < n * m; i++) { const c = cmap((data[i] - lo) / (hi - lo || 1), map); D[4 * i] = c[0]; D[4 * i + 1] = c[1]; D[4 * i + 2] = c[2]; D[4 * i + 3] = 255; }
    oc.putImageData(im, 0, 0); ctx.imageSmoothingEnabled = false; ctx.drawImage(off, box.x, box.y, box.w, box.h);
  }

  // seeded random numbers, so "new data" is reproducible per seed
  function rng(seed = 1) {
    let s = seed >>> 0 || 1;
    const u = () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return (s + 0.5) / 4294967296; };
    const n = () => { let a = u(), b = u(); return Math.sqrt(-2 * Math.log(a)) * Math.cos(2 * Math.PI * b); };
    return { u, n };
  }

  // redraw on resize, pause loops when the page is hidden
  function onResize(fn) { let t; window.addEventListener('resize', () => { clearTimeout(t); t = setTimeout(fn, 80); }); }
  const reduced = () => window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  return { fit, frame, ticks, line, dots, label, sliders, buttons, readouts, cmap, image, rng, onResize, reduced, css, FONT, fmtNum };
})();
