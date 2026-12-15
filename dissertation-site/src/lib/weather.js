// Open-Meteo forecast (free, no API key). Times are requested in UTC.
export const forecastUrl = (s) =>
  'https://api.open-meteo.com/v1/forecast' +
  `?latitude=${s.lat}&longitude=${s.lon}&elevation=${s.heightM}` +
  '&current=temperature_2m,relative_humidity_2m,dew_point_2m,cloud_cover,wind_speed_10m,wind_gusts_10m,wind_direction_10m,pressure_msl' +
  '&hourly=cloud_cover,cloud_cover_low,cloud_cover_mid,cloud_cover_high,relative_humidity_2m,wind_speed_10m,temperature_2m' +
  '&past_days=1&forecast_days=3&wind_speed_unit=ms&timezone=UTC';

const utc = (t) => new Date(t + 'Z');
export async function fetchWeather(site, signal) {
  const r = await fetch(forecastUrl(site), { signal });
  if (!r.ok) throw new Error(`Open-Meteo returned HTTP ${r.status}`);
  const j = await r.json();
  if (!j.hourly || !j.current) throw new Error('Unexpected Open-Meteo response');
  const h = j.hourly;
  return { current: { ...j.current, time: utc(j.current.time) }, times: h.time.map(utc), hourly: h, units: j.current_units || {} };
}
export const compass = (deg) => ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW'][Math.round(deg / 22.5) % 16];
export const goNoGo = (v, th) => {
  const why = []; if (v.cloud > th.cloudPct) why.push(`cloud ${Math.round(v.cloud)}%`); if (v.rh > th.humidityPct) why.push(`humidity ${Math.round(v.rh)}%`); if (v.wind > th.windMs) why.push(`wind ${v.wind.toFixed(1)} m/s`);
  return { ok: why.length === 0, why };
};
