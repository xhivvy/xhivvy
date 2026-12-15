import { chapters, plainText } from '../lib/chapters.js';
import { refs, venueLine } from '../lib/refs.js';

export function GET() {
  const items = [
    ...chapters.map(c => ({ type: 'Chapter', title: c.title, url: `research/${c.slug}/`, tags: c.tags, text: `${c.summary} ${plainText(c.raw)}` })),
    ...refs.map(r => ({ type: 'Reference', title: `${r.short} ${r.year}: ${r.title}`, url: `references/#${r.id}`, tags: r.tags, text: `${r.authors.join(' ')} ${venueLine(r)}` })),
  ];
  return new Response(JSON.stringify(items), { headers: { 'Content-Type': 'application/json' } });
}
