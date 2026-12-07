/* The modified Shepp-Logan head phantom (Toft's contrast-enhanced version), used by the MRI and CT labs.
   Each ellipse: intensity A, semi-axes a and b, centre (x0, y0), rotation phi in degrees; image spans -1..1. */
window.Phantom = (() => {
  const E = [
    [1.0, 0.69, 0.92, 0, 0, 0], [-0.8, 0.6624, 0.874, 0, -0.0184, 0],
    [-0.2, 0.11, 0.31, 0.22, 0, -18], [-0.2, 0.16, 0.41, -0.22, 0, 18],
    [0.1, 0.21, 0.25, 0, 0.35, 0], [0.1, 0.046, 0.046, 0, 0.1, 0], [0.1, 0.046, 0.046, 0, -0.1, 0],
    [0.1, 0.046, 0.023, -0.08, -0.605, 0], [0.1, 0.023, 0.023, 0, -0.606, 0], [0.1, 0.023, 0.046, 0.06, -0.605, 0],
  ];
  // image on an n x n grid, row 0 at the top (y = +1)
  function image(n) {
    const f = new Float64Array(n * n);
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const x = -1 + (2 * i + 1) / n, y = 1 - (2 * j + 1) / n; let v = 0;
      for (const [A, a, b, x0, y0, p] of E) {
        const c = Math.cos(p * Math.PI / 180), s = Math.sin(p * Math.PI / 180);
        const u = (x - x0) * c + (y - y0) * s, w = -(x - x0) * s + (y - y0) * c;
        if ((u / a) ** 2 + (w / b) ** 2 <= 1) v += A;
      }
      f[j * n + i] = v;
    }
    return f;
  }
  // exact parallel-beam projection: line integral along the ray at angle theta and offset s
  function projection(theta, s) {
    let p = 0;
    for (const [A, a, b, x0, y0, ph] of E) {
      const t = theta - ph * Math.PI / 180, a2 = a * a * Math.cos(t) ** 2 + b * b * Math.sin(t) ** 2;
      const sp = s - (x0 * Math.cos(theta) + y0 * Math.sin(theta));
      if (sp * sp < a2) p += 2 * A * a * b * Math.sqrt(a2 - sp * sp) / a2;
    }
    return p;
  }
  return { image, projection };
})();
