import type { MarkdownHeading } from 'astro';
import { useId, useState } from 'react';
import styles from './TableOfContents.module.css';
import { useTableOfContents } from './useTableOfContents';

interface Props {
  headings: MarkdownHeading[];
}

export default function TableOfContents({ headings }: Props) {
  const { items, activeSlug } = useTableOfContents(headings);
  // スマホでの開閉状態。本文まで遠くならないよう、初期状態は閉じておく
  // （PCでは CSS で常に展開するので、この状態は使われない）
  const [open, setOpen] = useState(false);
  const listId = useId();

  if (items.length === 0) return null;

  return (
    <nav className={styles.toc} aria-label="目次">
      {/* スマホ用の開閉ボタン。PCでは CSS で隠し、下の見出しを表示する */}
      <button
        type="button"
        className={styles.toggle}
        aria-expanded={open}
        aria-controls={listId}
        onClick={() => setOpen((v) => !v)}
      >
        目次
        <span className={styles.icon} aria-hidden="true" />
      </button>
      <p className={styles.title}>目次</p>
      <ul id={listId} className={styles.list} data-open={open}>
        {items.map((h) => (
          <li key={h.slug} className={h.depth === 3 ? styles.depth3 : undefined}>
            <a href={`#${h.slug}`} aria-current={h.slug === activeSlug ? 'true' : undefined}>
              {h.text}
            </a>
          </li>
        ))}
      </ul>
    </nav>
  );
}
