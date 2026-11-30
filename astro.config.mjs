// @ts-check
import { defineConfig } from 'astro/config';

import expressiveCode from 'astro-expressive-code';
import react from '@astrojs/react';
import sitemap from '@astrojs/sitemap';
import { existsSync, readFileSync } from 'node:fs';

const BLOG_DIR = new URL('./src/content/blog/', import.meta.url);

/**
 * 記事の最終更新日（updatedDate、なければ pubDate）を frontmatter から読む。
 * 設定ファイルでは astro:content を使えないので、該当する行だけを正規表現で拾う
 * @param {string} slug
 * @returns {string | undefined}
 */
function getPostLastmod(slug) {
  const file = new URL(`${slug}/index.md`, BLOG_DIR);
  if (!existsSync(file)) return undefined;
  const frontmatter = readFileSync(file, 'utf-8').match(/^---\r?\n([\s\S]*?)\r?\n---/)?.[1] ?? '';
  const pick = (/** @type {string} */ key) =>
    frontmatter.match(new RegExp(`^${key}:\\s*['"]?([^'"\\s#]+)`, 'm'))?.[1];
  const value = pick('updatedDate') ?? pick('pubDate');
  const date = value ? new Date(value) : undefined;
  return date && !Number.isNaN(date.valueOf()) ? date.toISOString() : undefined;
}

export default defineConfig({
  site: 'https://tech-blog.am9323.com',

  // expressiveCode は MDX などより前に置く必要がある
  integrations: [
    expressiveCode({
      // ライト・ダークどちらのモードでもコードブロックは暗い配色にする
      themes: ['github-dark'],
      styleOverrides: {
        borderRadius: '6px',
        codeFontFamily: 'ui-monospace, SFMono-Regular, Menlo, Consolas, monospace',
        codeFontSize: '0.875rem',
        uiFontFamily: 'system-ui, -apple-system, sans-serif',
      },
    }),
    sitemap({
      // 記事ページ（/blog/<slug>/）にだけ lastmod を付ける
      serialize(item) {
        const slug = new URL(item.url).pathname.match(/^\/blog\/([^/]+)\/$/)?.[1];
        const lastmod = slug && getPostLastmod(slug);
        return lastmod ? { ...item, lastmod } : item;
      },
    }),
    react(),
  ],
});