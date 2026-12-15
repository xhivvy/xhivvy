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

// ---- dates, pace and weekly goals ----
export const parseDay = (s) => new Date(s + 'T12:00:00');
export const addDays = (s, n) => { const d = parseDay(s); d.setDate(d.getDate() + n); return localDay(d); };
export const daysBetween = (a, b) => Math.round((parseDay(b) - parseDay(a)) / 864e5);
export const weekStart = (s = localDay()) => { const d = parseDay(s), k = (d.getDay() + 6) % 7; return addDays(s, -k); };            // Monday
export const fmtDay = (s, o = { day: 'numeric', month: 'short', year: 'numeric' }) => parseDay(s).toLocaleDateString('en-GB', o);
export const fmtWeek = (s) => `week of ${fmtDay(s, { day: 'numeric', month: 'short' })}`;
// "week of X" deadlines are treated as due on the Monday that starts that week (the cautious reading).
export function stageClock(stage, st, today = localDay()) {
  const p = project.progress(stage, st), left = daysBetween(today, stage.due);
  const total = stage.start ? Math.max(1, daysBetween(stage.start, stage.due)) : 1, spent = stage.start ? Math.min(total, Math.max(0, daysBetween(stage.start, today))) : total;
  const expected = spent / total, actual = p.total ? p.done / p.total : 1;
  const state = p.done === p.total ? 'done' : left < 0 ? 'overdue' : actual + 0.15 < expected ? 'behind' : 'ok';
  return { ...p, daysLeft: left, weeksLeft: Math.max(0, left) / 7, expected, actual, state, perWeek: left > 0 ? (p.total - p.done) / (left / 7) : null };
}
export const goals = {
  all: () => read('goals-v1', {}),
  get: (wk) => read('goals-v1', {})[wk] ?? [],
  put(wk, list) { const g = read('goals-v1', {}); if (list.length) g[wk] = list; else delete g[wk]; write('goals-v1', g); window.dispatchEvent(new Event('goalschange')); },
  add(wk, t) { const l = goals.get(wk); l.push({ id: 'g' + Date.now().toString(36) + Math.random().toString(36).slice(2, 5), t, d: false }); goals.put(wk, l); },
  toggle(wk, id, v) { goals.put(wk, goals.get(wk).map(g => g.id === id ? { ...g, d: v } : g)); },
  remove(wk, id) { goals.put(wk, goals.get(wk).filter(g => g.id !== id)); },
};
