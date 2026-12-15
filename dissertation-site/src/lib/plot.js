// Shared Plotly helper: lazy-loads the library, themes it from the site's CSS variables,
// and re-themes on the light/dark toggle.
let P;
export const loadPlotly = async () => (P ??= (await import('plotly.js-basic-dist-min')).default);
const css = (n) => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
export const palette = () => [css('--c-obs'), css('--c-research'), css('--c-live'), css('--c-python'), css('--c-refs')];
export function themeLayout() {
  const ink = css('--muted'), grid = css('--line');
  return {
    paper_bgcolor: 'rgba(0,0,0,0)', plot_bgcolor: 'rgba(0,0,0,0)',
    font: { family: css('--body') || 'sans-serif', color: ink, size: 13 },
    xaxis: { gridcolor: grid, zerolinecolor: css('--line-strong'), linecolor: grid },
    yaxis: { gridcolor: grid, zerolinecolor: css('--line-strong'), linecolor: grid },
    legend: { bgcolor: 'rgba(0,0,0,0)' }, hoverlabel: { font: { family: css('--mono') || 'monospace' } },
  };
}
export async function draw(el, data, layout = {}, config = {}) {
  const Plotly = await loadPlotly(), t = themeLayout();
  await Plotly.react(el, data, { ...t, ...layout, xaxis: { ...t.xaxis, ...layout.xaxis }, yaxis: { ...t.yaxis, ...layout.yaxis }, margin: { l: 64, r: 20, t: 20, b: 52, ...layout.margin } }, { responsive: true, displaylogo: false, ...config });
  if (!el._themed) { el._themed = true; document.addEventListener('themechange', () => Plotly.relayout(el, themeLayout())); }
  return Plotly;
}
