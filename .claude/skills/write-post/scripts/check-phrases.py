#!/usr/bin/env python3
"""記事の Markdown から、AI が書いた文に出やすい語と形を探す。

  python3 check-phrases.py index.md [--allow 語,語] [--bang 4] [--emoji 5] [--bold 2] [--desumasu 3] [--code 3]

当たりを行番号つきで出し、1件でもあれば終了コード 1 を返す。
当たった文は語だけを差し替えず、その文で言いたいことを決めてから書き直す。
記事の主題として必要な語は --allow で外す（例: --allow 土台,道具）。
コードブロック・URL・画像の行は語の検査から外す。frontmatter も見ない。

minorun-blog-skill（Apache License 2.0）の check-phrases.py をもとに、このブログ向けに改変した。
"""
import re
import sys

# (正規表現, 何が問題か, どう直すか)
WORDS = [
    (r'効[くきい]|効か', '「効く」', '何がどう変わるかを書く。機能の説明は「適用される」「動作する」'),
    (r'—|──|―', 'ダッシュ', '後ろが対比・理由・補足のどれかを決め、その関係の言葉でつなぐ'),
    (r'届かない|地続き|一撃で|仕込[みむ]|拾ってくれ|刺さ[らりるっ]|たちが悪い', 'こなれた比喩の動詞', '起きたことを普通の動詞で言う'),
    (r'腑に落ち|泣きどころ|方向感|下ごしらえ', '気取った語彙', '納得する・弱点・捉え方・準備'),
    (r'驚くほど|一気に|劇的に|目に見えて', '効果を盛る副詞', '「かなり」か数字にする'),
    (r'(ずっと|ぐっと|格段に)[^。]*やす(い|く)', '「ずっと〜しやすい」', '実際にやった操作と起きたことを書く'),
    (r'だけで[^。]*(でき|書け|済|足り)|おくだけ', '「〜だけで」の請け合い', '手順をそのまま書く'),
    (r'構いません|構わない', '許可の言い回し', '「〜でもOK」「〜で大丈夫です」か言い切る'),
    (r'道具', '「道具」', 'アプリ・スクリプト・スキルのように種類で呼ぶ'),
    (r'静かに|黙って|ひっそり', '擬人化の副詞', '何が起きないのかを書く（エラーを出さずに止まる）'),
    (r'その前提|この構造|この構図', '指示語＋抽象名詞', '何が変わったのかを書く'),
    (r'正直に言', '態度の宣言', '宣言を取って中身を書く'),
    (r'土台|武器|相棒|味方|近道', '見立ての名詞', '具体的に何をしているかを書く'),
    (r'学び|気づき', '動詞を名詞にした語', '「学んだこと」「気づいたこと」と動詞の文に戻す'),
    (r'わけです|嬉しいところ|もう増えません', '段落末の念押し', '前の文へ溶かすか、文ごと消す'),
    (r'することができ', '「〜することができます」', '「〜できます」'),
    (r'についてご紹介|について解説します', '定型の書き出し', '前置きを取り、本題から入る'),
    (r'を活用', '「活用する」', '「使う」'),
    (r'の正体|こそが|本丸|王道|生命線', '決め台詞の語彙', '行動・具体例・数字で言う'),
    (r'〜[！!。]*$', '文末の波線', '「。」か「！」で終える'),
]
EMOJI = re.compile('[\U0001F300-\U0001FAFF☀-➿⬀-⯿]')
# 「です・ます」で終わる文（著者の作法: 3つ続けない）
DESUMASU = re.compile(r'(です|ます|でした|ました|ません|ましょう|でしょう)[。！？!?]$')
LIST = re.compile(r'([-*+]|\d+[.)])\s')


def main(argv):
    o = {'--bang': 4, '--emoji': 5, '--bold': 2, '--desumasu': 3, '--code': 3}
    allow, files = set(), []
    it = iter(argv)
    for a in it:
        if a == '--allow':
            allow |= set(next(it).split(','))
        elif a in o:
            o[a] = int(next(it))
        else:
            files.append(a)
    if not files:
        print(__doc__)
        return 0
    total = 0
    for f in files:
        hits = check(open(f, encoding='utf-8').read(), allow, o)
        total += len(hits)
        for h in hits:
            print(f'{f}:{h}')
    print('OK' if total == 0 else f'{total}件')
    return 1 if total else 0


def check(text, allow, o):
    out = []
    # frontmatter は行数を保って空にする
    text = re.sub(r'\A---\n.*?\n---\n', lambda m: '\n' * m.group(0).count('\n'), text, flags=re.S)
    lines = text.split('\n')
    in_code = False
    bangs = emojis = bolds = 0
    prev_kind = None                    # 直前の中身のある行の種類（heading / text / code）
    dm_run, dm_start = 0, 0             # 「です・ます」で終わる文の連続
    for i, raw in enumerate(lines, 1):
        line = raw.rstrip()
        s = line.strip()
        if s.startswith('```'):
            if not in_code and s[3:].strip().lower().startswith('mermaid'):
                out.append(f'{i}: Mermaid の図。配置を自分で決めた画像にする')
            in_code = not in_code
            prev_kind = 'code'
            dm_run = 0
            continue
        if in_code or not s:
            continue
        is_heading = bool(re.match(r'#{1,6} ', s))
        is_url = bool(re.match(r'<?https?://\S+>?$', s))
        is_image = s.startswith('![') or s.startswith('<img')
        is_list = bool(LIST.match(s))
        # 形の検査
        if is_heading:
            h = s.lstrip('# ')
            if re.match(r'# ', s):
                out.append(f'{i}: 本文に # の見出し。タイトルが h1 になるので、章は ## から始める')
            if EMOJI.search(h):
                out.append(f'{i}: 見出しに絵文字: {s}')
            if re.search(r'[:：]', h):
                out.append(f'{i}: 見出しにコロン: {s}')
            if re.search(r'(です|ます|ました|でした)[。！!]?$', h):
                out.append(f'{i}: 見出しが「です・ます」: {s}')
            if re.fullmatch(r'(まとめ|最後に)', h):
                out.append(f'{i}: 見出し「{h}」。締めは「おわりに」で、感想と読者への一言にする')
        if is_image and prev_kind == 'heading':
            out.append(f'{i}: 見出しの直後が画像。図を受ける文を1文置いてから出す')
        if is_url:
            out.append(f'{i}: URL がむき出し（このブログにリンクカードは無い）。文中の言葉にリンクを貼る')
        if re.match(r'[-*+] (\*\*|<b>)', s):
            out.append(f'{i}: 箇条書きの行頭が太字ラベル。箇条書きごと地の文へ戻す: {s[:30]}')
        if re.match(r'・', s) or '<br>・' in s:
            out.append(f'{i}: 行頭の中点。リストの記号にする: {s[:30]}')
        if s.startswith('<details'):
            out.append(f'{i}: 折りたたみ。長いコードを載せる手順書以外では使わない')
        # 語の検査（URL・画像以外。コードは対象外）
        if not is_url and not is_image:
            body = re.sub(r'`[^`]*`|https?://\S+', '', s)
            for pat, name, fix in WORDS:
                m = re.search(pat, body)
                if m and m.group(0) not in allow and not any(a in m.group(0) for a in allow):
                    out.append(f'{i}: {name}「{m.group(0)}」→ {fix}')
            if not is_heading:
                # リンクと HTML コメント（下書きの TODO）の「!」は数えない
                bangs += len(re.findall(r'[！!]', re.sub(r'\[[^\]]*\]\([^)]*\)|<!--.*?(-->|$)', '', body)))
                bolds += len(re.findall(r'\*\*[^*]+\*\*', body))
                emojis += len(EMOJI.findall(body))
                if len(re.findall(r'`[^`]+`', s)) >= o['--code']:
                    out.append(f'{i}: 1行にインラインコードが{o["--code"]}つ以上。コードブロックにするか、日本語で言う')
        # 文末の「です・ます」の連続（地の文だけ。見出し・箇条書き・表・引用で区切る）
        if is_heading or is_list or s.startswith(('|', '>', '!', '<')) or is_url:
            dm_run = 0
        else:
            plain = re.sub(r'`[^`]*`', 'x', s)
            for sent in re.findall(r'[^。！？!?]+[。！？!?]+', plain):
                if DESUMASU.search(sent.strip()):
                    if dm_run == 0:
                        dm_start = i
                    dm_run += 1
                    if dm_run == o['--desumasu']:
                        out.append(f'{dm_start}: 「です・ます」で終わる文が{dm_run}つ続く（{i}行目まで）。体言止めや「〜はず」で文末を崩す')
                else:
                    dm_run = 0
        # 次の行のために種類を覚える
        prev_kind = 'heading' if is_heading else 'text'
    if bangs > o['--bang']:
        out.append(f'全体: 本文の「！」が{bangs}か所（{o["--bang"]}か所まで。冒頭の掴みと締めの呼びかけに）')
    if emojis > o['--emoji']:
        out.append(f'全体: 絵文字が{emojis}個（{o["--emoji"]}個まで。文末のワンポイントだけ）')
    if bolds > o['--bold']:
        out.append(f'全体: 本文の太字が{bolds}か所（{o["--bold"]}か所まで。読み飛ばされると困る所だけ）')
    return out


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
