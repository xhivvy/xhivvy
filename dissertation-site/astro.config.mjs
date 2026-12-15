import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';

// SITE / BASE let the same build deploy to Netlify (root) or GitHub Pages (sub-path).
//   GitHub Pages:  SITE=https://<user>.github.io BASE=/<repo> npm run build
export default defineConfig({
  site: process.env.SITE || undefined,
  base: process.env.BASE || '/',
  trailingSlash: 'always',
  build: { assets: 'assets' },
  integrations: [mdx()],
  markdown: {
    remarkPlugins: [remarkMath],
    rehypePlugins: [[rehypeKatex, { strict: false }]],
    shikiConfig: { theme: 'github-dark-dimmed' },
  },
});
