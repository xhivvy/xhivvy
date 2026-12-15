// Tiny localStorage helpers shared by the project board and the overview widgets (all data stays in this browser).
const read = (k, d) => { try { return JSON.parse(localStorage.getItem(k) ?? 'null') ?? d; } catch { return d; } };
const write = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} };
export const project = {
  state: () => read('project-v1', {}),
  isDone: (item, st) => (item.id in st ? !!st[item.id] : !!item.done),
  set(id, v) { const s = read('project-v1', {}); s[id] = v; write('project-v1', s); window.dispatchEvent(new Event('projectchange')); },
  progress(stage, st) { const items = [...stage.tasks, ...stage.outputs], d = items.filter(i => project.isDone(i, st)).length; return { done: d, total: items.length, pct: items.length ? Math.round(100 * d / items.length) : 0 }; },
};
export const checkins = {
  get: () => read('checkins-v1', {}),
  toggle(day, act) { const c = read('checkins-v1', {}), a = new Set(c[day] ?? []); a.has(act) ? a.delete(act) : a.add(act); if (a.size) c[day] = [...a]; else delete c[day]; write('checkins-v1', c); return c; },
  streak(c, today) { let n = 0; const d = new Date(today + 'T12:00:00'); if (!(c[today]?.length)) d.setDate(d.getDate() - 1); for (;;) { const k = d.toISOString().slice(0, 10); if (!c[k]?.length) break; n++; d.setDate(d.getDate() - 1); } return n; },
};
export const localDay = (d = new Date()) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
export const note = { get: () => read('quicknote-v1', ''), set: (t) => write('quicknote-v1', t) };
