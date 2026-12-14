// Every file in src/content/research/ named NN-something.mdx becomes a chapter.
// Files starting with "_" (e.g. _TEMPLATE.mdx) are ignored.
const mods = import.meta.glob('../content/research/[!_]*.mdx', { eager: true });
const raws = import.meta.glob('../content/research/[!_]*.mdx', { query: '?raw', import: 'default', eager: true });

export const chapters = Object.entries(mods)
  .map(([path, m]) => {
    const slug = path.split('/').pop().replace(/\.mdx$/, '');
    const fm = m.frontmatter || {};
    return {
      slug,
      title: fm.title ?? slug,
      order: fm.order ?? 999,
      summary: fm.summary ?? '',
      tags: fm.tags ?? [],
      status: fm.status ?? 'draft',
      Content: m.Content,
      headings: m.getHeadings ? m.getHeadings().filter(h => h.depth === 2) : [],
      raw: raws[path] ?? '',
    };
  })
  .sort((a, b) => a.order - b.order || a.slug.localeCompare(b.slug));

export const plainText = (raw) =>
  raw.replace(/^---[\s\S]*?---/, '').replace(/<[^>]+>/g, ' ').replace(/\$\$?[^$]*\$\$?/g, ' ')
     .replace(/[#*_`>|\\-]+/g, ' ').replace(/\s+/g, ' ').trim();
