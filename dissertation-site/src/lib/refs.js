import bibRaw from '../content/bib/references.bib?raw';
import { Cite } from '@citation-js/core';
import '@citation-js/plugin-bibtex';
import tagMap from '../data/refTags.json';
import { chapters } from './chapters.js';

const fam = (a) => [a['non-dropping-particle'], a.family].filter(Boolean).join(' ');
const title = (s) => s.replace(/[{}]/g, '');

// raw BibTeX text per key, so the "copy BibTeX" button gives exactly what is in references.bib
const rawByKey = {};
for (const chunk of bibRaw.split(/^(?=@\w+\{)/m)) {
  const m = chunk.match(/^@\w+\{([^,\s]+),/);
  if (m) rawByKey[m[1]] = chunk.trim();
}

// which chapters cite which key (scans <Cite id="..."/> and <Cite ids="a,b"/>)
const citedIn = {};
for (const ch of chapters) {
  for (const m of ch.raw.matchAll(/<Cite\b[^>]*?\bids?="([^"]+)"/g)) {
    for (const k of m[1].split(',').map(s => s.trim())) {
      (citedIn[k] ??= new Map()).set(ch.slug, ch.title);
    }
  }
}

export const refs = new Cite(bibRaw).data.map((e) => {
  const id = e.id;
  const authors = (e.author || []).map(fam);
  const year = e.issued?.['date-parts']?.[0]?.[0] ?? '';
  const venue = e['container-title'] || '';
  const arxiv = (venue.match(/arXiv:(\d{4}\.\d{4,5})/i) || [])[1];
  const t = title(e.title || '');
  const short = authors.length === 1 ? authors[0] : authors.length === 2 ? `${authors[0]} & ${authors[1]}` : `${authors[0]} et al.`;
  return {
    id, title: t, authors, short, year, venue, volume: e.volume, number: e.number, page: e.page, arxiv,
    tags: tagMap[id] ?? [],
    bibtex: rawByKey[id] ?? '',
    citedIn: [...(citedIn[id] ?? new Map()).entries()].map(([slug, title]) => ({ slug, title })),
    ads: `https://ui.adsabs.harvard.edu/search/q=${encodeURIComponent(`title:"${t}"`)}`,
    scholar: `https://scholar.google.com/scholar?q=${encodeURIComponent(t)}`,
    arxivUrl: arxiv ? `https://arxiv.org/abs/${arxiv}` : null,
  };
}).sort((a, b) => a.short.localeCompare(b.short) || a.year - b.year);

export const refMap = Object.fromEntries(refs.map(r => [r.id, r]));
export const allRefTags = [...new Set(refs.flatMap(r => r.tags))].sort();
export const venueLine = (r) => [r.venue, r.volume && `${r.volume}`, r.page && `${r.page}`].filter(Boolean).join(', ');
