---
name: create-pr
description: 現在の変更をブランチ作成・コミット・push し、GitHub の PR を作成して CI の結果まで確認する。ユーザーが /create-pr を実行したときだけ使う
disable-model-invocation: true
argument-hint: "[ブランチ名や PR の補足（任意）]"
---

# PR 作成

現在の作業ツリーの変更から PR を作る。引数: $ARGUMENTS

このスキルの実行は「PR を作る作業を始めてよい」という意味であり、コミット・push の許可ではない。**手順 2 でユーザーの承認を得るまで、コミット・push はしない。**

## 1. 状況の確認

- `git status --short`、`git branch --show-current`、`git diff` で変更内容を把握する
- `pnpm check` と `pnpm build` が通ることを確認する。失敗したら止めて報告する
- 変更が複数の目的にまたがる場合は、コミットを分ける案を出す

## 2. 承認を取る

次の内容をまとめて提示し、承認を得る。

- **ブランチ名**：main にいる場合は新しく作る（手元の main を最新にしてから、そこから作る）。英語の kebab-case で短く（例: `add-ci`、`fix-rss-icon`）。引数で指定があればそれを使う
- **コミット対象のファイル**：一覧で示す
- **コミットメッセージ**：`add: …` / `fix: …`（日本語）
- **PR のタイトルと本文**：タイトルはコミットメッセージと同じでよい。本文は「概要」「変更内容」「確認したこと」の見出しで書く

ユーザーが修正を求めたら直して再提示する。承認されたら手順 3〜6 を続けて進める。

## 3. ブランチ作成・コミット

git は `git -C <リポジトリの絶対パス> ...` の形で単独のコマンドとして実行する（`cd … &&` でつなぐと sandbox 内で動き、`.git` への書き込みで失敗しやすい）。

- main にいる場合は、先に `git pull --ff-only origin main` を `allowed_domains: ["github.com"]` 付きで実行して手元の main を最新にし、それから `git switch -c <ブランチ名>` でブランチを作る（未コミットの変更はそのまま持ち越される）
  - pull が未コミットの変更とぶつかる、または fast-forward できない場合は止めて報告する
- 作業ブランチが手元の古い main から切られていて、origin/main より遅れている場合は、PR を作る前にユーザーに伝えて rebase するか確認する
- `git add` はファイルを個別に指定する（`-A` や `.` は使わない）
- コミットメッセージの末尾には、会話中で指示されている attribution の行を付ける

## 4. push

- `git push origin <ブランチ名>` を `allowed_domains: ["github.com"]` 付きで実行する
- `-u` は付けない（sandbox で `.git/config` に書き込めず失敗する）

## 5. PR 作成

`gh` は sandbox の `excludedCommands` に入っており、sandbox の外で実行される。ただし**単独のコマンドとして実行したときだけ**で、`cd … &&` や `;`、パイプでつなぐと sandbox 内で実行され、ネットワークが拒否されて失敗する。そのため `gh` は常に単独で、`--repo am-9323/my-tech-blog` を付けて実行する。

1. PR 本文を scratchpad ディレクトリの `pr-body.md` に書き出す
2. 次のコマンドを実行する（`--body-file` は絶対パス）

   ```
   gh pr create --repo am-9323/my-tech-blog --base main --head <ブランチ名> --title "<タイトル>" --body-file <pr-body.md の絶対パス>
   ```

3. 出力された PR の URL をユーザーに伝える

## 6. CI の結果確認

次のコマンドを `run_in_background` で実行し、チェックが終わるまで待つ。

```
gh pr checks <PR番号> --repo am-9323/my-tech-blog --watch
```

- チェックは2つある：GitHub Actions の `check` と、Cloudflare の `Workers Builds: my-tech-blog`
- 結果は両方の成否を報告する
- Cloudflare が失敗した場合、ログはダッシュボードでしか見られない。出力に含まれるビルドページの URL を示し、ユーザーにログを貼ってもらう

## 7. マージ後の後片づけ

このスキルはマージまではしない。ユーザーの指示でマージしたとき、またはユーザーがマージしたと伝えてきたときは、次を行う（それぞれ単独で実行する）。

1. `gh pr view <PR番号> --repo am-9323/my-tech-blog --json state,mergeCommit` でマージ済みであることを確認する
2. リモートのブランチが残っていれば消す（`gh pr merge` に `--delete-branch` を付けていれば消えている）
3. 作業ブランチにいるまま `git -C <リポジトリ> fetch origin main:main` で手元の main をリモートの最新に進める（`allowed_domains: ["github.com"]` 付き。ファイルは触らない）
4. `git -C <リポジトリ> switch main`
5. `git -C <リポジトリ> branch -d <ブランチ名>`（`.git/config` を更新できない警告が出るが、ブランチは消える）

main を進める前に切り替えないこと。古い main へ切り替えると、sandbox で書き換えられない `.claude/skills` のファイルを戻せず、未追跡で残って main を更新できなくなる。手順 4 で `unable to unlink` などの警告が出た場合は、`~/Work/_harness/Context/knowledge/claude-code-sandbox-skills.md` の手順（ファイルが origin/main と同じことを確かめてから `git reset origin/main`）で戻す。

## 失敗したときの修正

CI や Cloudflare の失敗を直す場合も、**修正内容を提示して承認を得てから**コミット・push する。PR 作成時の承認は、後から加える変更には及ばない。
