#!/usr/bin/env python3
"""記事の Markdown の文字の量を、多すぎと少なすぎの両側から測る。

  python3 check-density.py index.md [--line 19] [--para-lines 5] [--sentence 90] [--section-min 60]

行数は、スマホで読んだときの1行の字数（--line）で数える。既定の19字は、
このブログの記事ページを幅390pxで見たときの本文の幅（約316px、文字16px）による。
当たりを出し、1件でもあれば終了コード 1 を返す。超えたら、段落を割る前に情報を削る。

見るもの
  段落    : スマホで --para-lines 行（既定は6行＝114字）を超える段落
  文      : --sentence 字を超える文
  薄い節  : 図・コード・表・箇条書きの無い節の本文が --section-min 字に満たない
            （冒頭の節・「はじめに」「おわりに」・子見出しを持つ節は除く）
  かたまり: 見出し・図・コード・表・箇条書きの間に段落が4つ以上続く
  平均    : 段落の平均が65字を超える
見出し・画像・リンクだけの行・箇条書き・表・コード・引用は段落として数えない。
段落の中の改行（行末の半角スペース2つ）は、つないで1段落として数える。

minorun-blog-skill（Apache License 2.0）の check-density.py をもとに、このブログ向けに改変した。
"""
import re
import sys

SKIP = re.compile(r'(#|!\[|<|\||```|>|https?://|[-*+]\s|\d+[.)]\s)')


def opts(argv):
    o = {'--line': 19, '--para-lines': 6, '--sentence': 90, '--section-min': 60}
    files, it = [], iter(argv)
    for a in it:
        if a in o:
            o[a] = int(next(it))
        else:
            files.append(a)
    return o, files


def join(chunk):
    """段落の行をつなぎ、表示される文字だけにする（リンクの URL、太字やコードの記号を外す）"""
    s = ''.join(l.strip() for l in chunk.split('\n'))
    s = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', s)
    return re.sub(r'\*\*|`', '', s)


def main(argv):
    o, files = opts(argv)
    if not files:
        print(__doc__)
        return 0
    line, para_max = o['--line'], o['--line'] * o['--para-lines']
    s = re.sub(r'\A---.*?---\n', '', open(files[0], encoding='utf-8').read(), flags=re.S)
    s = re.sub(r'```.*?```', '```', s, flags=re.S)
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    chunks = [c.strip() for c in re.split(r'\n\s*\n', s) if c.strip()]
    paras = [join(c) for c in chunks if not SKIP.match(c)]
    hits = []
    for p in paras:
        if len(p) > para_max:
            hits.append(f'段落 {len(p)}字（{para_max}字まで）: {p[:40]}…')
        # 文末は句点のほか、行末に置いた絵文字や顔文字でも区切る
        for x in re.findall(r'[^。！？\U0001F300-\U0001FAFF]+[。！？\U0001F300-\U0001FAFF]', p):
            if len(x) > o['--sentence']:
                hits.append(f'文 {len(x)}字（{o["--sentence"]}字まで）: {x[:40]}…')
    secs = re.split(r'\n(?=#{2,4} )', '\n' + s)[1:]
    for k, sec in enumerate(secs):
        ls = sec.split('\n')
        h = ls[0]
        lv = len(h) - len(h.lstrip('#'))
        nxt = secs[k + 1] if k + 1 < len(secs) else ''
        has_child = bool(nxt) and len(nxt) - len(nxt.lstrip('#')) > lv
        visual = any(SKIP.match(l.strip()) and not l.startswith('#') for l in ls[1:] if l.strip())
        if k == 0 or re.search(r'はじめに|おわりに', h) or has_child or visual:
            continue
        body = ''.join(l.strip() for l in ls[1:] if l.strip())
        if len(body) < o['--section-min']:
            hits.append(f'節が薄い {len(body)}字（図・コード・表・箇条書きなし。{o["--section-min"]}字以上）: {h}')
    blk, blocks = [], []
    for c in chunks:
        if SKIP.match(c):
            blocks.append(blk)
            blk = []
        else:
            blk.append(len(join(c)))
    blocks.append(blk)
    for b in blocks:
        if len(b) > 3:
            rows = [-(-n // line) for n in b]
            hits.append(f'かたまりに{len(b)}段落（3段落まで。間に図・コード・表を挟むか削る）: スマホの行数 {rows}')
    avg = sum(map(len, paras)) // max(len(paras), 1)
    if avg > 65:
        hits.append(f'段落の平均 {avg}字（65字以下）')
    print('\n'.join(hits) if hits else f'OK（段落の平均 {avg}字）')
    return 1 if hits else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
