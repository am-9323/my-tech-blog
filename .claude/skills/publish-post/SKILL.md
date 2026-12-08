---
name: publish-post
description: 下書きのブログ記事を公開する。draft を外して pubDate を公開日にし、コミット・PR 作成・CI 確認・マージ・Cloudflare のデプロイ確認までを行う。「記事を公開して」「〇〇の記事を公開してください」「この記事をリリースして」などと頼まれたとき、または /publish-post が実行されたときに使う
argument-hint: "[記事の slug（任意）]"
---

# 記事の公開

下書きの記事を本番に公開する。引数: $ARGUMENTS

このスキルが起動しても、コミット・push・マージの許可が出たわけではない。**手順 3 でユーザーの承認を得るまで、ファイルの変更・コミット・push はしない。** 手順 3 の承認は、その内容でコミットしてからマージするまでをまとめて許可するものとする。

途中で失敗したら、その場で止めて報告する。直す場合は、修正内容を提示して改めて承認を得る（手順 3 の承認は、後から加える変更には及ばない）。

## 1. 対象の記事を決める

- 引数に slug があればそれを使う。なければ会話の流れから決める
- 決まらない場合は、`src/content/blog/*/index.md` のうち `draft: true` の記事を一覧にしてユーザーに選んでもらう
- 対象の `index.md` が存在し、`draft: true` であることを確認する。すでに公開済みなら止めて報告する

## 2. 公開前のチェック

次を確認し、問題があれば止めて報告する。

- 記事に `TODO` や `<!--` で始まるコメントが残っていない
- 本文で参照している画像（`./xxx.png` など）が記事フォルダに存在する
- slug が README.md の「slug の決め方」に沿っている。**公開後は変更できない**ことをユーザーに念押しする
- 作業ツリーに、この記事以外の未コミットの変更がない。ある場合は、コミットに含めないことを手順 3 で明示する
- 現在のブランチに origin/main にないコミットがある場合は、止めてユーザーに確認する

## 3. 承認を取る

次の内容をまとめて提示し、承認を得る。

- **記事**：タイトル、slug、公開後の URL（`https://tech-blog.am9323.com/blog/<slug>/`）
- **frontmatter の変更**：`draft: true` → `false`、`pubDate` を今日の日付（日本時間。`TZ=Asia/Tokyo date +%F`）に変更
- **ブランチ名**：`add/<slug>`（手元の main を最新にしてから、そこから作る）
- **コミット対象のファイル**：記事フォルダ内のファイルを一覧で示す
- **コミットメッセージ**：`add: 「<記事タイトル>」の記事を公開`
- **PR のタイトルと本文**：タイトルはコミットメッセージと同じ。本文は「概要」「変更内容」「確認したこと」の見出しで書く
- **マージ方法**：CI（`check` と `Workers Builds: my-tech-blog`）がすべて成功したら、マージコミットでマージし、リモートとローカルの作業ブランチを削除して、手元の main を最新にする

ユーザーが修正を求めたら直して再提示する。承認されたら手順 4〜9 を続けて進める。

## 4. ブランチの準備と frontmatter の更新

git は `git -C <リポジトリの絶対パス> ...` の形で単独のコマンドとして実行する（`cd … &&` でつなぐと sandbox 内で動き、`.git` への書き込みで失敗しやすい）。

1. main にいない場合は `git switch main` で切り替える（未追跡の記事ファイルはそのまま持ち越される）
2. `git pull --ff-only origin main` を `allowed_domains: ["github.com"]` 付きで実行し、手元の main を最新にする。fast-forward できない場合は止めて報告する
3. `git switch -c add/<slug>` でブランチを作る。同名のブランチがすでにある場合は止めて確認する
4. `index.md` の frontmatter を Edit で更新する（`draft: false`、`pubDate: <今日の日付>`）

## 5. ローカルでの確認

- `pnpm check`、`pnpm build`、`pnpm check:dist` がすべて通ることを確認する
- `dist/blog/<slug>/index.html` が生成されていることを確認する

## 6. コミット・push・PR 作成

- `git add` は記事フォルダ内のファイルを個別に指定する（`-A` や `.` は使わない）
- コミットメッセージに Claude の署名行（`Co-Authored-By` など）は付けない
- push と PR 作成は `.claude/skills/create-pr/SKILL.md` の手順 4・5 に従う（`-u` を付けない、`gh` は単独のコマンドで `--repo am-9323/my-tech-blog` を付けて実行する、など）

## 7. CI の確認

`create-pr` の手順 6 に従い、`gh pr checks <PR番号> --repo am-9323/my-tech-blog --watch` を `run_in_background` で実行して終わるまで待つ。

- `check` と `Workers Builds: my-tech-blog` の両方が成功したときだけ手順 8 に進む
- どちらかが失敗したら、マージせずに止めて報告する。Cloudflare のログはダッシュボードでしか見られないので、出力にあるビルドページの URL を示す

## 8. マージ

次のコマンドを単独で実行する。

```
gh pr merge <PR番号> --repo am-9323/my-tech-blog --merge --delete-branch
```

マージ後、`gh pr view <PR番号> --repo am-9323/my-tech-blog --json mergeCommit,state` でマージされたことと、マージコミットの SHA を確認する。

続けて、手元の後片づけをする（それぞれ単独で実行する）。

1. 作業ブランチにいるまま `git -C <リポジトリ> fetch origin main:main` で手元の main をリモートの最新に進める（`allowed_domains: ["github.com"]` 付き。ファイルは触らない）
2. `git -C <リポジトリ> switch main`
3. `git -C <リポジトリ> branch -d add/<slug>`（`.git/config` を更新できない警告が出るが、ブランチは消える）

main を進める前に切り替えないこと（理由と、切り替えで警告が出たときの戻し方は `create-pr` の手順 7 を参照）。

## 9. デプロイの確認

1. 公開 URL が表示されるまで待つ。次のようなループを `run_in_background` で、`allowed_domains: ["tech-blog.am9323.com"]` 付きで実行する（最大 15 分）

   ```
   for i in $(seq 1 30); do
     if curl -fsS "https://tech-blog.am9323.com/blog/<slug>/" | grep -q "<記事タイトル>"; then echo OK; exit 0; fi
     sleep 30
   done
   echo TIMEOUT; exit 1
   ```

2. 終わったら、main のマージコミットに付いたチェックの結果を確認する（単独で実行する）

   ```
   gh api repos/am-9323/my-tech-blog/commits/<マージコミットのSHA>/check-runs --jq '.check_runs[] | {name, status, conclusion}'
   ```

3. TIMEOUT になった、または `Workers Builds` が失敗した場合は、その旨とビルドページの URL を報告する

## 10. 報告

次をまとめて報告する。

- 公開した記事の URL
- PR の URL とマージコミット
- 作業ブランチを削除し、手元の main を最新にしたこと
- CI（`check`）と Cloudflare（`Workers Builds`）の結果
- 手順 2 で見つけた注意点（あれば）
