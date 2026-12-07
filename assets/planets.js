/* Measurement arrays are [value, +error, −error, note]; null means no error bar was stated.
   Planet data shared by the planet atlas, the phase-curve explorer and the detectability calculator.
   System parameters: NASA Exoplanet Archive, Planetary Systems Composite Parameters (pscomppars), retrieved 6 Dec 2026.
   Measurements: as listed on the "Results by planet" page, with the paper each comes from.
   To add a planet, copy one entry and fill in what you know; leave out what isn't measured. */
window.PLANETS = [
  // id (used in links), name, Teff (K), a/R*, Rp/R*, inclination (deg), period (d), TESS magnitude
  { id: 'wasp-18b', name: 'WASP-18b', Ts: 6432, aR: 3.48, k: 0.1018, inc: 83.5, P: 0.94145223, Tmag: 8.829,
    meas: { eclTESS: [341, 17, 18], offset: [0, null, null, 'TESS; within 2.9° of substellar (2σ)'], src: 'Shporer et al. 2019' } },
  { id: 'wasp-19b', name: 'WASP-19b', Ts: 5616, aR: 3.533, k: 0.1441, inc: 79.08, P: 0.78883852, Tmag: 11.604,
    meas: { eclTESS: [470, 130, 110], ampTESS: [319, 51, 51, 'semi-amplitude'], Tday: [2240, 40, 40, 'TESS retrieval, isothermal dayside'], Ag: 0.16, src: 'Wong et al. 2020b' } },
  { id: 'wasp-121b', name: 'WASP-121b', Ts: 6628, aR: 3.7844, k: 0.122551, inc: 88.49, P: 1.27492504, Tmag: 10.056,
    meas: { Tday: [3012, 40, 42, 'TESS'], Tnight: [2022, 254, 602, 'TESS'], offset: [0, null, null, 'TESS; no significant shift'], src: 'Daylan et al. 2021' } },
  { id: 'kelt-9b', name: 'KELT-9b', Ts: 9270, aR: 3.153, k: 0.08228, inc: 86.79, P: 1.4811235, Tmag: 7.582,
    meas: { eclTESS: [650, 14, 15], ampTESS: [566, 16, 16, 'peak-to-peak'], offset: [5.2, 0.9, 0.9, 'TESS'], Tday: [4600, 100, 100, 'TESS'], src: 'Wong et al. 2020c' } },
  { id: 'wasp-33b', name: 'WASP-33b', Ts: 7430, aR: 3.571, k: 0.1118, inc: 86.63, P: 1.21987, Tmag: 7.876,
    meas: { eclTESS: [305.8, 35.5, 35.5], ampTESS: [100.4, 13.1, 13.1, 'amplitude as reported'], offset: [-28.7, 7.1, 7.1, 'TESS'], Tday: [3014, 60, 60, 'TESS'], Tnight: [1605, 45, 45, 'TESS'], AB: 0.369, eps: 0.189, src: 'von Essen et al. 2020' } },
  { id: 'wasp-12b', name: 'WASP-12b', Ts: 6265, aR: 3.0, k: 0.117, inc: 81.8, P: 1.091418901, Tmag: 11.097,
    meas: { eclTESS: [466, 35, 35], ampTESS: [524, 30, 30, 'peak-to-peak'], offset: [6.2, 2.8, 2.8, 'TESS (marginal)'], Tday: [3128, 64, 68, 'TESS, zero albedo assumed (Owens et al. 2021)'], src: 'Wong et al. 2022; Owens et al. 2021' } },
  { id: 'kepler-7b', name: 'Kepler-7b', Ts: 5933, aR: 6.637, k: 0.08294, inc: 85.161, P: 4.8854892, Tmag: 12.453,
    meas: { Ag: 0.35, note: 'Reflective clouds west of the substellar point (Kepler)', src: 'Demory et al. 2013' } },
  { id: 'hat-p-7b', name: 'HAT-P-7b', Ts: 6389, aR: 4.13, k: 0.075408, inc: 83.11, P: 2.20474, Tmag: 10.027,
    meas: { note: 'Offset claimed to vary between −0.086 and +0.143 in phase (Kepler)', src: 'Armstrong et al. 2016' } },
  { id: 'hd-189733b', name: 'HD 189733b', Ts: 5052, aR: 8.84, k: 0.15534, inc: 85.71, P: 2.21857567, Tmag: 6.848,
    meas: { Tday: [1212, 11, 11, 'Spitzer 8 µm, hottest hemisphere'], Tnight: [973, 33, 33, 'Spitzer 8 µm, coldest hemisphere'], offset: [16, 6, 6, 'Spitzer 8 µm'], src: 'Knutson et al. 2007' } },
  { id: '55-cnc-e', name: '55 Cnc e', Ts: 5172, aR: 3.52, k: 0.0182, inc: 83.59, P: 0.7365474, Tmag: 5.206,
    meas: { Tday: [2697, 268, 275, 'Spitzer 4.5 µm, hottest hemisphere'], Tnight: [1376, 344, 451, 'Spitzer 4.5 µm, coldest hemisphere'], offset: [41, 12, 12, 'Spitzer 4.5 µm'], src: 'Demory et al. 2016' } },
  { id: 'lhs-3844b', name: 'LHS 3844b', Ts: 3080, aR: 7.122, k: 0.06262, inc: 88.9, P: 0.462929709, Tmag: 11.924,
    meas: { Tday: [1040, 40, 40, 'Spitzer 4.5 µm'], Tnight: [0, null, null, 'Spitzer 4.5 µm; consistent with 0 K'], offset: [0, null, null, 'Spitzer 4.5 µm; symmetric phase curve'], src: 'Kreidberg et al. 2019' } },
  { id: 'trappist-1b', name: 'TRAPPIST-1 b', Ts: 2566, aR: 20.843, k: 0.0859, inc: 89.728, P: 1.510826, Tmag: 13.853,
    meas: { note: 'Dayside brightness close to the bare-rock value (JWST 15 µm)', src: 'Greene et al. 2023' } },
  { id: 'kelt-1b', name: 'KELT-1b', Ts: 6516, aR: 3.69, k: 0.0771, inc: 87.8, P: 1.217514, Tmag: 10.224, meas: {} },
  { id: 'kelt-20b', name: 'KELT-20b', Ts: 8720, aR: 7.42, k: 0.1144, inc: 86.12, P: 3.4741085, Tmag: 7.552, meas: {} },
  { id: 'wasp-43b', name: 'WASP-43b', Ts: 4400, aR: 4.86, k: 0.1594, inc: 82.6, P: 0.813475, Tmag: 11.118, meas: {} },
  { id: 'wasp-76b', name: 'WASP-76b', Ts: 6329, aR: 4.08, k: 0.10852, inc: 89.623, P: 1.80988198, Tmag: 9.027, meas: {} },
  { id: 'wasp-103b', name: 'WASP-103b', Ts: 6110, aR: 2.978, k: 0.1093, inc: 86.3, P: 0.925542, Tmag: 11.759, meas: {} },
];

/* Derived quantities used by several pages */
window.PlanetPhys = (() => {
  const T0 = p => p.Ts / Math.sqrt(p.aR);
  // Atmosphere settings for the explorer. Where both hemisphere temperatures are measured, invert the
  // Cowan & Agol (2011) relations: x = (1-A_B) T0^4 = 1.5 Td^4 + 2.5 Tn^4, eps = 4 Tn^4 / x.
  function atmosphere(p) {
    const m = p.meas || {}, t0 = T0(p);
    if (m.AB != null && m.eps != null) return { AB: m.AB, eps: m.eps, how: 'published A_B and ε' };
    if (m.Tday && m.Tnight) {
      const x = 1.5 * m.Tday[0] ** 4 + 2.5 * m.Tnight[0] ** 4;
      const AB = Math.min(0.7, Math.max(0, 1 - x / t0 ** 4)), eps = Math.min(1, Math.max(0, 4 * m.Tnight[0] ** 4 / x));
      return { AB: +AB.toFixed(2), eps: +eps.toFixed(2), how: 'inverted from the measured day and night temperatures' };
    }
    if (m.Tday) {
      const eps = 0.1, AB = Math.min(0.7, Math.max(0, 1 - m.Tday[0] ** 4 / (t0 ** 4 * (2 / 3 - 5 / 12 * eps))));
      return { AB: +AB.toFixed(2), eps, how: 'A_B from the measured dayside temperature, assuming ε = 0.1' };
    }
    return { AB: 0.1, eps: 0.2, how: 'placeholder values (no temperatures measured)' };
  }
  // transit duration T14 in hours
  function T14(p) {
    const b = p.aR * Math.cos(p.inc * Math.PI / 180), s = Math.sin(p.inc * Math.PI / 180);
    if (b >= 1 + p.k) return 0;
    return p.P / Math.PI * Math.asin(Math.min(1, Math.sqrt((1 + p.k) ** 2 - b * b) / (p.aR * s))) * 24;
  }
  // expected 1-hour TESS noise in ppm (Kunimoto et al. 2022, eq. 1; 50th or 10th percentile coefficients)
  function sigma1h(T, best = false) {
    const [a, b, c] = best ? [23.1, 140.2, 50.0] : [50.2, 97.4, 92.9];
    return a + b * 10 ** (0.2 * (T - 10)) + c * 10 ** (0.4 * (T - 10));
  }
  const byId = id => window.PLANETS.find(p => p.id === id);
  return { T0, atmosphere, T14, sigma1h, byId };
})();
