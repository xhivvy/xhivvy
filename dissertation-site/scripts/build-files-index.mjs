// Scans public/files/ and writes src/data/files-index.json (run automatically before dev/build).
import fs from 'node:fs'; import path from 'node:path';
const ROOT = 'public/files', OUT = 'src/data/files-index.json';
const KIND = { pdf: ['pdf'], image: ['png', 'jpg', 'jpeg', 'gif', 'webp', 'svg'], table: ['csv', 'tsv'], fits: ['fits', 'fit', 'fts'], text: ['txt', 'md', 'json', 'py', 'bib', 'tex', 'log', 'yml', 'yaml', 'ipynb'] };
const kindOf = (ext) => Object.keys(KIND).find(k => KIND[k].includes(ext)) ?? 'other';
const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.name.startsWith('.') ? [] : e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]);
let manifest = { files: {}, external: [] };
try { manifest = { ...manifest, ...JSON.parse(fs.readFileSync(path.join(ROOT, 'manifest.json'), 'utf8')) }; } catch {}
const files = fs.existsSync(ROOT) ? walk(ROOT).map(f => {
  const rel = path.relative(ROOT, f).split(path.sep).join('/'), st = fs.statSync(f), ext = path.extname(f).slice(1).toLowerCase(), m = manifest.files[rel] ?? {};
  return { path: rel, name: path.basename(f), folder: path.dirname(rel) === '.' ? '' : path.dirname(rel), ext, kind: kindOf(ext), size: st.size, modified: st.mtime.toISOString().slice(0, 10), title: m.title ?? '', description: m.description ?? '', tags: m.tags ?? [], status: m.status ?? '' };
}).filter(f => !['manifest.json', 'README.md'].includes(f.path)).sort((a, b) => a.path.localeCompare(b.path)) : [];
fs.writeFileSync(OUT, JSON.stringify({ files, external: (manifest.external ?? []).filter(x => x.url) }, null, 1));
console.log(`files index: ${files.length} file(s)`);
