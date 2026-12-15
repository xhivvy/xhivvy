// Turns dist/ into a self-contained, relative-path bundle in .preview/ so it can be
// hosted from any sub-path or file-based host (used for the Claude artifact preview).
//   npm run build && node scripts/make-preview.mjs
import fs from 'node:fs';
import path from 'node:path';

const SRC = 'dist', OUT = '.preview';
fs.rmSync(OUT, { recursive: true, force: true });
fs.cpSync(SRC, OUT, { recursive: true });

const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]);
let removed = 0;
for (const f of walk(OUT)) {
  const rel = path.relative(OUT, f);
  if (/\.(ttf|woff)$/.test(f)) { fs.rmSync(f); removed++; continue; }           // woff2 is enough for modern browsers
  if (f.endsWith('.html')) {
    const depth = rel.split(path.sep).length - 1, prefix = '../'.repeat(depth);
    let html = fs.readFileSync(f, 'utf8');
    html = html.replace(/\b(href|src|data-index|data-full)="([^"]*)"/g, (m, attr, val) => {
      if (/^(https?:|mailto:|\/\/|#|data:)/.test(val) || val === '') return m;
      let v = val.startsWith('/') ? prefix + val.slice(1) : val;
      if (attr === 'href') {
        const [p, h] = v.split('#');
        if (p === '' || p.endsWith('/')) v = p + 'index.html' + (h !== undefined ? '#' + h : '');
      }
      return `${attr}="${v}"`;
    });
    html = html.replace('</title>', '</title><meta name="claude:search" content="A dark-themed academic website for an astrophysics dissertation on tidal interaction in hot-Jupiter systems. Browse literature-review chapters with hover citations, a searchable bibliography with BibTeX copy, project milestones and observation planning. A thesis companion or research portfolio site with a light/dark toggle.">');
    fs.writeFileSync(f, html);
  } else if (f.endsWith('.css')) {
    fs.writeFileSync(f, fs.readFileSync(f, 'utf8').replace(/url\((["']?)\/assets\//g, 'url($1./'));
  } else if (f.endsWith('search-index.json')) {
    const items = JSON.parse(fs.readFileSync(f, 'utf8'));
    for (const it of items) it.url = it.url.replace(/\/#/, '/index.html#').replace(/\/$/, '/index.html');
    fs.writeFileSync(f, JSON.stringify(items));
  }
}
const files = walk(OUT).map(f => path.relative(OUT, f));
fs.writeFileSync(path.join(OUT, '.filelist.json'), JSON.stringify(files));
console.log(`preview: ${files.length} files (${removed} unused font files dropped)`);
