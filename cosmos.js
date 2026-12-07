/* Interactive wireframe cosmos for the home page.
   Each object stands for a section: drag to rotate, hover to highlight, click to open.
   Plain Canvas 2D, no libraries. */
(() => {
  const cv = document.getElementById('cosmos');
  if (!cv || !cv.getContext) return;
  const ctx = cv.getContext('2d');
  const reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  let W = 0, H = 0, CX = 0, CY = 0, DPR = 1, F = 1;
  const cam = { yaw: 0.55, pitch: 0.3, dist: 13, tYaw: null };
  const mouse = { x: -1e9, y: -1e9, down: false, moved: 0, lx: 0, ly: 0 };
  let hover = -1, chipHover = -1, visible = true, t0 = performance.now(), last = t0;

  function resize() {
    DPR = Math.min(2, window.devicePixelRatio || 1);
    const r = cv.getBoundingClientRect();
    W = r.width; H = r.height;
    cv.width = Math.round(W * DPR); cv.height = Math.round(H * DPR);
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
    const wide = W > 900;
    CX = wide ? W * 0.64 : W * 0.5;
    CY = wide ? H * 0.43 : H * 0.25;
    F = wide ? Math.min(W * 0.55, H) * 0.95 : Math.min(W * 0.95, H * 0.5);
  }

  // ---------- 3D helpers
  function rotY(p, a) { const c = Math.cos(a), s = Math.sin(a); return [p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c]; }
  function rotX(p, a) { const c = Math.cos(a), s = Math.sin(a); return [p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c]; }
  function proj(p) {
    const cy = Math.cos(cam.yaw), sy = Math.sin(cam.yaw), cp = Math.cos(cam.pitch), sp = Math.sin(cam.pitch);
    const x = p[0] * cy - p[2] * sy, z = p[0] * sy + p[2] * cy;
    const y2 = p[1] * cp - z * sp, z2 = p[1] * sp + z * cp;
    const zc = z2 + cam.dist;
    if (zc < 0.6) return null;
    const f = F / zc;
    return [CX + x * f, CY - y2 * f, f, zc];
  }
  const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
  const hex = (h, a) => { const n = parseInt(h.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; };

  function strokeLines(lines, xform, col, alpha, width) {
    ctx.beginPath();
    for (const L of lines) {
      let started = false;
      for (const q of L) {
        const s = proj(xform(q));
        if (!s) { started = false; continue; }
        if (started) ctx.lineTo(s[0], s[1]); else { ctx.moveTo(s[0], s[1]); started = true; }
      }
    }
    ctx.strokeStyle = hex(col, alpha * 0.16); ctx.lineWidth = width * 3.2; ctx.stroke();
    ctx.strokeStyle = hex(col, alpha); ctx.lineWidth = width; ctx.stroke();
  }

  // ---------- geometry builders
  function circle(r, n, plane = 'xz') {
    const L = [];
    for (let i = 0; i <= n; i++) {
      const a = 2 * Math.PI * i / n, c = Math.cos(a) * r, s = Math.sin(a) * r;
      L.push(plane === 'xz' ? [c, 0, s] : plane === 'xy' ? [c, s, 0] : [0, c, s]);
    }
    return L;
  }

  // planet: latitude/longitude wireframe split into day / terminator / night by direction to the star
  const STAR = [6.0, 0.8, -4.8];
  const starDir = (() => { const l = Math.hypot(...STAR); return STAR.map(v => v / l); })();
  function planetLines(R) {
    const buckets = { day: [], term: [], night: [] };
    const push = (a, b) => {
      const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
      const d = (m[0] * starDir[0] + m[1] * starDir[1] + m[2] * starDir[2]) / R;
      (d > 0.18 ? buckets.day : d > -0.12 ? buckets.term : buckets.night).push([a, b]);
    };
    const nLat = 11, nLon = 20, seg = 40;
    for (let i = 1; i < nLat; i++) {
      const th = Math.PI * i / nLat, y = R * Math.cos(th), r = R * Math.sin(th);
      for (let j = 0; j < seg; j++) {
        const a1 = 2 * Math.PI * j / seg, a2 = 2 * Math.PI * (j + 1) / seg;
        push([r * Math.cos(a1), y, r * Math.sin(a1)], [r * Math.cos(a2), y, r * Math.sin(a2)]);
      }
    }
    for (let j = 0; j < nLon; j++) {
      const ph = 2 * Math.PI * j / nLon;
      for (let i = 0; i < seg; i++) {
        const t1 = Math.PI * i / seg, t2 = Math.PI * (i + 1) / seg;
        push([R * Math.sin(t1) * Math.cos(ph), R * Math.cos(t1), R * Math.sin(t1) * Math.sin(ph)],
             [R * Math.sin(t2) * Math.cos(ph), R * Math.cos(t2), R * Math.sin(t2) * Math.sin(ph)]);
      }
    }
    return buckets;
  }
  const PLANET_R = 1.55;
  const planet = planetLines(PLANET_R);

  function torusKnot() {
    const L = [[], [], []];
    for (let i = 0; i <= 420; i++) {
      const t = 2 * Math.PI * i / 420, r = Math.cos(3 * t) + 2.2;
      const p = [r * Math.cos(2 * t), r * Math.sin(2 * t), -Math.sin(3 * t)];
      [0.94, 1.0, 1.06].forEach((s, k) => L[k].push([p[0] * 0.36 * s, p[1] * 0.36 * s, p[2] * 0.36 + (k - 1) * 0.05]));
    }
    return L;
  }
  const knot = torusKnot();

  function helix() {
    const a = [], b = [], rungs = [];
    for (let i = 0; i <= 160; i++) {
      const t = i / 160, y = -1.7 + 3.4 * t, ang = 2 * Math.PI * 2.4 * t;
      const p = [0.55 * Math.cos(ang), y, 0.55 * Math.sin(ang)], q = [-p[0], y, -p[2]];
      a.push(p); b.push(q);
      if (i % 8 === 4) rungs.push([p, q]);
    }
    return { strands: [a, b], rungs };
  }
  const dna = helix();

  function lorenz() {
    let x = 1, y = 1, z = 1; const pts = [];
    for (let i = 0; i < 5200; i++) {
      const dt = 0.006;
      const dx = 10 * (y - x), dy = x * (28 - z) - y, dz = x * y - 8 / 3 * z;
      x += dx * dt; y += dy * dt; z += dz * dt;
      if (i > 200) pts.push([x * 0.055, (z - 25) * 0.055, y * 0.055]);
    }
    return pts;
  }
  const attractor = lorenz();

  const NODES = (() => {
    const n = 8, out = [];
    for (let i = 0; i < n; i++) {
      const y = 1 - 2 * (i + 0.5) / n, r = Math.sqrt(1 - y * y), th = i * 2.399963;
      out.push([Math.cos(th) * r * 1.25, y * 1.25, Math.sin(th) * r * 1.25]);
    }
    const edges = [];
    out.forEach((p, i) => {
      const d = out.map((q, j) => [Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]), j]).sort((a, b) => a[0] - b[0]);
      d.slice(1, 4).forEach(([, j]) => { if (!edges.some(e => (e[0] === j && e[1] === i))) edges.push([i, j]); });
    });
    return { pts: out, edges };
  })();

  // ---------- the objects (one per section)
  const OBJ = [
    { name: 'Dissertation', sub: 'Transit timing & orbital decay', href: 'dr-overview.html', col: '#ff9e5e', pos: [0, 0, 0], r: 1.9 },
    { name: 'Phase-curve explorer', sub: 'Interactive lab', href: 'diss-explorer.html', col: '#ffd36e', pos: STAR, r: 1.3 },
    { name: 'Python', sub: 'Guides', href: 'python.html', col: '#6cb8ff', pos: [4.9, -1.5, 2.0], r: 1.6 },
    { name: 'Python libraries', sub: 'Reference', href: 'lib-numpy.html', col: '#7fe3d4', pos: [-3.4, -1.9, 3.4], r: 1.5 },
    { name: 'LaTeX', sub: 'Reports & templates', href: 'latex.html', col: '#5ee6a8', pos: [-5.4, 1.9, 0.3], r: 1.6 },
    { name: 'Animation', sub: 'Matplotlib course', href: 'animation.html', col: '#b18cff', pos: [-1.6, 2.4, -4.6], r: 1.7 },
    { name: 'Medical physics', sub: 'Primer', href: 'med-interactions.html', col: '#ff6b6b', pos: [3.3, 2.5, -3.6], r: 1.6 },
  ];

  // stars: fixed points on a large shell, so they move with the camera (parallax)
  const STARS = [];
  for (let i = 0; i < 1100; i++) {
    const u = Math.random() * 2 - 1, th = Math.random() * 2 * Math.PI, r = 35 + Math.random() * 40, s = Math.sqrt(1 - u * u);
    STARS.push([r * s * Math.cos(th), r * u, r * s * Math.sin(th), Math.random(), Math.random() * 6.28]);
  }

  // ---------- drawing
  function draw(now) {
    const t = (now - t0) / 1000, dt = Math.min(0.05, (now - last) / 1000); last = now;
    ctx.clearRect(0, 0, W, H);
    if (!mouse.down && !reduce) {
      if (cam.tYaw !== null) {
        let d = cam.tYaw - cam.yaw; d = Math.atan2(Math.sin(d), Math.cos(d));
        cam.yaw += d * Math.min(1, dt * 3);
      } else if (hover < 0) cam.yaw += dt * 0.045;
    }
    ctx.globalCompositeOperation = 'lighter';

    // background stars
    for (const s of STARS) {
      const p = proj(s); if (!p) continue;
      const tw = 0.55 + 0.45 * Math.sin(t * (0.6 + s[3]) + s[4]);
      const a = (0.25 + 0.6 * s[3]) * tw, sz = s[3] > 0.93 ? 1.8 : 1.1;
      ctx.fillStyle = `rgba(220,230,255,${a.toFixed(3)})`;
      ctx.fillRect(p[0], p[1], sz, sz);
    }

    // orbital plane grid
    const grid = [];
    for (let r = 2.5; r <= 10; r += 2.5) grid.push(circle(r, 90));
    for (let k = 0; k < 24; k++) { const a = 2 * Math.PI * k / 24; grid.push([[2.5 * Math.cos(a), 0, 2.5 * Math.sin(a)], [10 * Math.cos(a), 0, 10 * Math.sin(a)]]); }
    strokeLines(grid, q => [q[0], q[1] - 3.6, q[2]], '#8fa8ff', 0.07, 1);

    const active = chipHover >= 0 ? chipHover : hover;
    const alphaFor = (i, base = 0.75) => (active === i ? 1 : active >= 0 ? base * 0.45 : base);

    // star of the planet + orbit ring
    {
      const s = proj(STAR);
      if (s) {
        const rr = 0.9 * s[2], g = ctx.createRadialGradient(s[0], s[1], 0, s[0], s[1], rr * 4);
        g.addColorStop(0, 'rgba(255,245,220,0.95)'); g.addColorStop(0.12, 'rgba(255,214,140,0.7)');
        g.addColorStop(0.35, 'rgba(255,158,94,0.18)'); g.addColorStop(1, 'rgba(255,158,94,0)');
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(s[0], s[1], rr * 4, 0, 7); ctx.fill();
        const ray = [];
        for (let k = 0; k < 12; k++) { const a = 2 * Math.PI * k / 12 + t * 0.15; ray.push([[1.2 * Math.cos(a), 1.2 * Math.sin(a), 0], [(1.6 + 0.25 * (k % 2)) * Math.cos(a), (1.6 + 0.25 * (k % 2)) * Math.sin(a), 0]]); }
        strokeLines(ray, q => add(q, STAR), '#ffd36e', alphaFor(1, 0.5), 1);
      }
      const orbitR = Math.hypot(STAR[0], STAR[2]);
      strokeLines([circle(orbitR, 160)], q => [q[0] + STAR[0], q[1] * 0 + STAR[1] * 0.0, q[2] + STAR[2]], '#ffffff', 0.12, 1);
    }

    // planet
    {
      const a = alphaFor(0, 0.8);
      const id = q => q;
      ctx.lineWidth = 1;
      strokeLines(planet.night, id, '#6f86ff', a * 0.55, 1);
      strokeLines(planet.term, id, '#ff7eb6', a * 0.8, 1);
      strokeLines(planet.day, id, '#ffb070', a, 1.1);
      const c = proj([0, 0, 0]);
      if (c) {   // atmosphere glow and hot spot
        const R = PLANET_R * c[2];
        const g = ctx.createRadialGradient(c[0], c[1], R * 0.85, c[0], c[1], R * 1.35);
        g.addColorStop(0, 'rgba(140,160,255,0)'); g.addColorStop(0.4, 'rgba(140,160,255,0.10)'); g.addColorStop(1, 'rgba(140,160,255,0)');
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(c[0], c[1], R * 1.35, 0, 7); ctx.fill();
        const hs = proj(rotY(starDir.map(v => v * PLANET_R), 0.35));
        if (hs && hs[3] < c[3] + 0.3) {
          const h = ctx.createRadialGradient(hs[0], hs[1], 0, hs[0], hs[1], R * 0.7);
          h.addColorStop(0, 'rgba(255,200,120,0.55)'); h.addColorStop(1, 'rgba(255,140,80,0)');
          ctx.fillStyle = h; ctx.beginPath(); ctx.arc(hs[0], hs[1], R * 0.7, 0, 7); ctx.fill();
        }
      }
    }

    // python: travelling wave surface
    {
      const o = OBJ[2], rows = [], cols = [], N = 15, sp = 0.2, off = (N - 1) * sp / 2;
      const yv = (x, z) => 0.32 * Math.sin(2.2 * x - 2.2 * t) * Math.cos(1.6 * z);
      for (let i = 0; i < N; i++) {
        const r = [], c = [];
        for (let j = 0; j < N; j++) {
          const x1 = j * sp - off, z1 = i * sp - off; r.push([x1, yv(x1, z1), z1]);
          const x2 = i * sp - off, z2 = j * sp - off; c.push([x2, yv(x2, z2), z2]);
        }
        rows.push(r); cols.push(c);
      }
      strokeLines(rows.concat(cols), q => add(rotY(q, 0.4), o.pos), o.col, alphaFor(2), 1);
    }

    // libraries: network with pulses travelling along the edges
    {
      const o = OBJ[3], spin = t * 0.25, xf = q => add(rotY(q, spin), o.pos);
      const lines = NODES.edges.map(([i, j]) => [NODES.pts[i], NODES.pts[j]]);
      const a = alphaFor(3);
      strokeLines(lines, xf, o.col, a * 0.7, 1);
      NODES.pts.forEach(p => {
        const s = proj(xf(p)); if (!s) return;
        const r = 0.09 * s[2];
        const g = ctx.createRadialGradient(s[0], s[1], 0, s[0], s[1], r * 3);
        g.addColorStop(0, hex(o.col, a)); g.addColorStop(1, hex(o.col, 0));
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(s[0], s[1], r * 3, 0, 7); ctx.fill();
      });
      NODES.edges.forEach(([i, j], k) => {
        const u = (t * 0.5 + k * 0.37) % 1, P = NODES.pts[i], Q = NODES.pts[j];
        const s = proj(xf([P[0] + (Q[0] - P[0]) * u, P[1] + (Q[1] - P[1]) * u, P[2] + (Q[2] - P[2]) * u]));
        if (s) { ctx.fillStyle = hex('#ffffff', a * 0.9); ctx.beginPath(); ctx.arc(s[0], s[1], 1.6, 0, 7); ctx.fill(); }
      });
    }

    // latex: torus knot
    { const o = OBJ[4]; strokeLines(knot, q => add(rotY(rotX(q, 0.6), t * 0.3), o.pos), o.col, alphaFor(4), 1); }

    // animation: Lorenz attractor being traced
    {
      const o = OBJ[5], xf = q => add(rotY(q, t * 0.12), o.pos), a = alphaFor(5);
      strokeLines([attractor], xf, o.col, a * 0.16, 1);
      const n = attractor.length, head = Math.floor((t * 220) % n), seg = 260;
      for (let k = 0; k < 4; k++) {
        const s0 = head - seg * (4 - k), part = [];
        for (let i = s0; i <= s0 + seg; i++) part.push(attractor[(i + n) % n]);
        strokeLines([part], xf, o.col, a * (0.25 + 0.25 * k), 1 + 0.3 * k);
      }
      const hp = proj(xf(attractor[head]));
      if (hp) { ctx.fillStyle = 'rgba(255,255,255,0.95)'; ctx.beginPath(); ctx.arc(hp[0], hp[1], 2.2, 0, 7); ctx.fill(); }
    }

    // medical: DNA helix
    {
      const o = OBJ[6], xf = q => add(rotY(q, t * 0.5), o.pos);
      strokeLines(dna.strands, xf, o.col, alphaFor(6), 1.2);
      strokeLines(dna.rungs, xf, '#ffb3c6', alphaFor(6) * 0.6, 1);
    }

    // hover detection and label
    hover = -1;
    let best = 1e9;
    OBJ.forEach((o, i) => {
      const s = proj(o.pos); if (!s) return;
      const d = Math.hypot(mouse.x - s[0], mouse.y - s[1]);
      if (d < o.r * s[2] && d < best) { best = d; hover = i; }
    });
    cv.style.cursor = mouse.down ? 'grabbing' : hover >= 0 ? 'pointer' : 'grab';
    const show = chipHover >= 0 ? chipHover : hover;
    // fade the scene out behind the text column on wide screens
    if (W > 900) {
      ctx.globalCompositeOperation = 'destination-out';
      const g = ctx.createLinearGradient(0, 0, W * 0.5, 0);
      g.addColorStop(0, 'rgba(0,0,0,0.85)'); g.addColorStop(0.55, 'rgba(0,0,0,0.55)'); g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = g; ctx.fillRect(0, 0, W * 0.5, H);
    }
    ctx.globalCompositeOperation = 'source-over';
    if (show >= 0) {
      const o = OBJ[show], s = proj(o.pos);
      if (s) {
        const k = Math.min(o.r * s[2], 140);
        const left = s[0] + k + 200 > W;           // flip the label if it would run off the right edge
        const down = s[1] - k * 0.75 < 40;          // or off the top
        const sx = left ? -1 : 1, sy = down ? 1 : -1;
        const x = s[0] + sx * k * 0.75, y = s[1] + sy * k * 0.75;
        ctx.strokeStyle = hex(o.col, 0.8); ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(s[0] + sx * k * 0.45, s[1] + sy * k * 0.45); ctx.lineTo(x, y); ctx.lineTo(x + sx * 24, y); ctx.stroke();
        ctx.textAlign = left ? 'right' : 'left';
        const tx = x + sx * 30;
        ctx.font = '600 15px Sora, system-ui, sans-serif'; ctx.fillStyle = '#ffffff'; ctx.fillText(o.name, tx, y + 5);
        ctx.font = '500 11px "JetBrains Mono", monospace'; ctx.fillStyle = hex(o.col, 0.95); ctx.fillText(o.sub.toUpperCase(), tx, y + 22);
        ctx.textAlign = 'left';
      }
    }
    if (visible) requestAnimationFrame(draw);
  }

  // ---------- interaction
  const pos = e => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  cv.addEventListener('pointerdown', e => { mouse.down = true; mouse.moved = 0; [mouse.lx, mouse.ly] = pos(e); cam.tYaw = null; cv.setPointerCapture(e.pointerId); });
  cv.addEventListener('pointermove', e => {
    const [x, y] = pos(e); mouse.x = x; mouse.y = y;
    if (mouse.down) {
      const dx = x - mouse.lx, dy = y - mouse.ly; mouse.lx = x; mouse.ly = y; mouse.moved += Math.abs(dx) + Math.abs(dy);
      cam.yaw -= dx * 0.006; cam.pitch = Math.max(-0.15, Math.min(1.0, cam.pitch + dy * 0.004));
    }
  });
  cv.addEventListener('pointerup', e => {
    mouse.down = false;
    if (mouse.moved < 6 && hover >= 0) window.location.href = OBJ[hover].href;
  });
  cv.addEventListener('pointerleave', () => { mouse.x = mouse.y = -1e9; });
  cv.addEventListener('dblclick', () => { cam.tYaw = 0.55; cam.pitch = 0.3; });

  document.querySelectorAll('[data-cosmos]').forEach(ch => {
    const i = +ch.dataset.cosmos;
    ch.addEventListener('mouseenter', () => { chipHover = i; const p = OBJ[i].pos; cam.tYaw = -(Math.PI / 2 - 0.5) - Math.atan2(p[2], p[0]); });
    ch.addEventListener('mouseleave', () => { chipHover = -1; cam.tYaw = null; });
    ch.addEventListener('focus', () => { chipHover = i; });
    ch.addEventListener('blur', () => { chipHover = -1; });
  });

  new ResizeObserver(resize).observe(cv);
  resize();
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(es => {
      const v = es[0].isIntersecting;
      if (v && !visible) { visible = true; last = performance.now(); requestAnimationFrame(draw); }
      visible = v;
    }).observe(cv);
  }
  document.body.classList.add('cosmos-on');
  requestAnimationFrame(draw);
})();
