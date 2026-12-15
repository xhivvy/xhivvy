// Client-side file previewer. Works for both site files (by URL) and local File objects.
// Everything is built with DOM nodes / textContent, so file contents can never inject HTML.
const el = (tag, attrs = {}, ...kids) => { const n = document.createElement(tag); Object.entries(attrs).forEach(([k, v]) => k === 'class' ? (n.className = v) : n.setAttribute(k, v)); kids.flat().forEach(k => n.append(k)); return n; };
export const kindOf = (name) => { const e = name.split('.').pop().toLowerCase(); return e === 'pdf' ? 'pdf' : ['png', 'jpg', 'jpeg', 'gif', 'webp', 'svg'].includes(e) ? 'image' : ['csv', 'tsv'].includes(e) ? 'table' : ['fits', 'fit', 'fts'].includes(e) ? 'fits' : ['txt', 'md', 'json', 'py', 'bib', 'tex', 'log', 'yml', 'yaml', 'ipynb'].includes(e) ? 'text' : 'other'; };
export const human = (n) => n < 1024 ? `${n} B` : n < 1048576 ? `${(n / 1024).toFixed(1)} kB` : `${(n / 1048576).toFixed(1)} MB`;

export function parseCsv(text, delim = ',') {
  const rows = []; let row = [], cur = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"') { if (text[i + 1] === '"') { cur += '"'; i++; } else q = false; } else cur += c; }
    else if (c === '"') q = true; else if (c === delim) { row.push(cur); cur = ''; }
    else if (c === '\n' || c === '\r') { if (c === '\r' && text[i + 1] === '\n') i++; row.push(cur); cur = ''; if (row.length > 1 || row[0] !== '') rows.push(row); row = []; }
    else cur += c;
  }
  if (cur !== '' || row.length) { row.push(cur); rows.push(row); }
  return rows;
}

// Parse FITS header cards from the first bytes of a file.
export function parseFitsHeader(buf) {
  const u8 = new Uint8Array(buf), dec = new TextDecoder('ascii'), cards = [];
  if (dec.decode(u8.slice(0, 6)) !== 'SIMPLE') throw new Error('Not a FITS file (no SIMPLE keyword at the start).');
  for (let o = 0; o + 80 <= u8.length; o += 80) {
    const c = dec.decode(u8.slice(o, o + 80)); const key = c.slice(0, 8).trim();
    if (key === 'END') return { cards, complete: true };
    if (!key) continue;
    if (c[8] === '=') { let v = c.slice(10), cm = ''; if (v.trim().startsWith("'")) { const e = v.lastIndexOf("'"); const m = v.match(/^\s*'((?:[^']|'')*)'\s*(?:\/\s*(.*))?/); cards.push({ key, value: m ? m[1].replace(/''/g, "'").trimEnd() : v.trim(), comment: m?.[2] ?? '' }); } else { const i = v.indexOf('/'); cards.push({ key, value: (i < 0 ? v : v.slice(0, i)).trim(), comment: i < 0 ? '' : v.slice(i + 1).trim() }); } }
    else cards.push({ key, value: '', comment: c.slice(8).trim() });
  }
  return { cards, complete: false };
}

const table = (head, rows, cls = 'obs') => el('div', { class: 'tablewrap' }, el('table', { class: cls, style: 'min-width:0' }, el('thead', {}, el('tr', {}, head.map(h => el('th', {}, h)))), el('tbody', {}, rows.map(r => el('tr', {}, r.map(c => el('td', {}, String(c))))))));

// src = { name, size, url?: string, file?: File }
export async function renderPreview(box, src) {
  box.replaceChildren(el('p', { class: 'lede' }, 'Loading preview…'));
  const kind = kindOf(src.name);
  const text = async (max = 400000) => src.file ? (await src.file.slice(0, max).text()) : (await (await fetch(src.url)).text()).slice(0, max);
  try {
    if (kind === 'image') {
      const u = src.file ? URL.createObjectURL(src.file) : src.url; box.replaceChildren(el('img', { src: u, alt: src.name, style: 'max-width:100%;max-height:68vh;display:block;margin:auto;background:#02040c;border-radius:8px' }));
    } else if (kind === 'pdf') {
      const u = src.file ? URL.createObjectURL(src.file) : src.url;
      box.replaceChildren(el('iframe', { src: u, title: src.name, style: 'width:100%;height:68vh;border:1px solid var(--line);border-radius:8px;background:#fff' }), el('p', { style: 'color:var(--muted);font-size:.85rem' }, 'If the PDF does not show (some browsers block embedded PDFs), use Open in a new tab.'));
    } else if (kind === 'table') {
      const t = await text(), rows = parseCsv(t, src.name.toLowerCase().endsWith('.tsv') ? '\t' : ','), head = rows[0] ?? [], body = rows.slice(1, 201);
      box.replaceChildren(el('p', { style: 'color:var(--muted);font-size:.85rem' }, `${rows.length - 1} data row(s), ${head.length} column(s)${rows.length > 201 ? ' (first 200 shown)' : ''}.`), table(head, body));
    } else if (kind === 'fits') {
      let buf;
      if (src.file) buf = await src.file.slice(0, 28800).arrayBuffer();
      else { const r = await fetch(src.url); const rd = r.body.getReader(), chunks = []; let n = 0; while (n < 28800) { const { done, value } = await rd.read(); if (done) break; chunks.push(value); n += value.length; } rd.cancel(); const all = new Uint8Array(n); let o = 0; chunks.forEach(c => { all.set(c, o); o += c.length; }); buf = all.buffer; }
      const { cards, complete } = parseFitsHeader(buf), get = (k) => cards.find(c => c.key === k)?.value;
      const nax = +get('NAXIS') || 0, dims = Array.from({ length: nax }, (_, i) => get('NAXIS' + (i + 1))).join(' × ');
      box.replaceChildren(el('p', { style: 'color:var(--muted);font-size:.9rem' }, `Primary header: ${cards.length} cards${nax ? `, ${nax}-D image ${dims}, BITPIX ${get('BITPIX')}` : ', no image data'}.${complete ? '' : ' (Header longer than the first 28.8 kB; truncated.)'} Only the header is read; the image data is not loaded.`), table(['Keyword', 'Value', 'Comment'], cards.map(c => [c.key, c.value, c.comment]), 'obs'));
    } else if (kind === 'text') {
      box.replaceChildren(el('pre', { style: 'max-height:68vh;overflow:auto;padding:14px;border:1px solid var(--line);border-radius:8px;background:var(--panel);font-size:.82rem;white-space:pre-wrap' }, await text()));
    } else box.replaceChildren(el('p', {}, 'No preview for this file type. You can still download it.'));
  } catch (e) { box.replaceChildren(el('p', { class: 'lede' }, `Could not preview this file: ${e?.message ?? e}`)); }
}
