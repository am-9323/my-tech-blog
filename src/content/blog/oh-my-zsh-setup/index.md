---
title: ブランチ名が見たくて、Oh My Zsh はじめました
description: zsh の設定フレームワーク Oh My Zsh の導入方法と、テーマ「garyblessington」を選んだ理由、あわせて使っているプラグインをまとめます。
pubDate: 2026-11-29
tags: [zsh, terminal, oh-my-zsh]
draft: false
---

## はじめに

「ターミナルをもっと見やすくしたい！」

ふとそう思い、ターミナルの見た目や使い勝手を手軽に整えられる **Oh My Zsh** を導入しました。  
この記事では、導入した理由とインストール方法、テーマの選び方、今使っているテーマとプラグインについてまとめます。

## Oh My Zsh とは

[Oh My Zsh](https://ohmyz.sh/) は、zsh の設定をまとめて管理できるオープンソースのフレームワーク。  
数百のプラグインとテーマが同梱されていて、`~/.zshrc` を数行書き換えるだけで見た目や機能を切り替えられます。

## 導入した理由

導入前のターミナルは、黒背景に白文字だけのシンプルなもの。

![Oh My Zsh 導入前のターミナル](./before-oh-my-zsh.png)

これはこれでいいのですが、個人的には **Git のブランチ名を表示したい** という思いがありました。  
Oh My Zsh なら、それを手軽に実現できそう。というわけで導入です。

あわせて色を変えられるのも良き点。  
ブランチ名は別の色で表示したほうが、パッと見てわかりやすいので。

## 導入方法

[公式のインストールスクリプト](https://ohmyz.sh/#install)を実行するだけで、導入自体は完了。  
めっちゃ手軽！

```bash
sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)"
```

本体は `~/.oh-my-zsh` に置かれます。  
すでに `~/.zshrc` がある場合は、Oh My Zsh のテンプレートで上書きするかを聞かれるので、どちらかを選びましょう。

- 上書きする：もとの `~/.zshrc` は `~/.zshrc.pre-oh-my-zsh` に退避される。PATH などの自分の設定は、ここから新しい `~/.zshrc` に移す
- 上書きしない：もとの `~/.zshrc` はそのまま。以下の最低限の設定を自分で書き足す

```bash
export ZSH="$HOME/.oh-my-zsh"
ZSH_THEME="robbyrussell"
plugins=(git)

source $ZSH/oh-my-zsh.sh
```

## テーマを変える

### テーマ一覧

標準で入っているテーマは、公式 Wiki にスクリーンショット付きでまとまっています。

- [Themes（標準テーマ）](https://github.com/ohmyzsh/ohmyzsh/wiki/Themes)

### 設定方法

`~/.zshrc` の `ZSH_THEME` にテーマ名を書くだけ。

```bash
ZSH_THEME="garyblessington"
```

保存したら、`exec zsh` でシェルを再起動すれば反映されます。

### 気に入ったテーマを探すには

`ZSH_THEME="random"` にすると、シェルを開くたびにランダムなテーマが適用される仕組み。  
気になったテーマがあれば、`echo $RANDOM_THEME` で名前を確認できます。

## 今使っているテーマ：garyblessington

![garyblessington のプロンプト。「my-tech-blog(add/oh-my-zsh) ✗:」のように、ディレクトリ名・ブランチ名・変更ありの印が表示されている](./garyblessington.png)

表示されるのは、カレントディレクトリ名と Git のブランチ名だけ。

- カレントディレクトリは、フルパスではなく末尾のディレクトリ名だけを表示する
- Git リポジトリの中では、ブランチ名を `(main)` のように括弧付きで表示する
- 未コミットの変更があると、ブランチ名の後ろに赤い `✗` が付く

### 選んだ理由

主目的の「Git のブランチ名が表示される」に加えて、以下の点が決め手でした。

- ユーザー名などが表示されない
  - 個人的には不要なので
- カレントディレクトリ名だけを表示する
  - フルパスだと場所を取って、ノイズになるので
- 余計な装飾がない

つまりは、欲しい情報だけが最低限表示されるテーマ、それが `garyblessington` だったわけです。

## あわせて使っているプラグイン

使っているプラグインは以下の 3 つ。

```bash
plugins=(git zsh-autosuggestions zsh-syntax-highlighting)
```

`plugins` には、使いたいプラグイン名を空白区切りで並べます。  
なお、`zsh-syntax-highlighting` はほかのプラグインの後に読み込む必要があるので、最後に書いておきましょう。

### git

標準で有効になっていたプラグイン。  
Git コマンドの短縮エイリアスが使えるようになります。  
（僕はまだ慣れていないので、あまり使っていませんが…）

| エイリアス | 実行されるコマンド |
|---|---|
| `gst` | `git status` |
| `gaa` | `git add --all` |
| `gcmsg` | `git commit --message` |
| `gsw` | `git switch` |
| `gp` | `git push` |
| `gl` | `git pull` |
| `glog` | `git log --oneline --decorate --graph` |

### zsh-autosuggestions

コマンドを入力していると、過去の履歴から続きを薄い文字で表示してくれるプラグイン。  
`→` キーを押せば、表示された候補で確定できます。

前に打ったコマンドなら途中まで入力するだけで呼び出せるので、長いコマンドを何度も打たずに済むのが嬉しいところ。

### zsh-syntax-highlighting

入力中のコマンドに色を付けてくれるプラグイン。  
存在しないコマンドは赤く表示されるので、Enter を押す前に打ち間違いに気づけます。

### その他のプラグインについて

Oh My Zsh には 300 以上のプラグインが同梱されていて、一覧は公式 Wiki の [Plugins](https://github.com/ohmyzsh/ohmyzsh/wiki/Plugins) にまとまっています。

僕は使っていませんが、AI くんに聞いてみたところ、ほかにも便利そうなプラグインがいっぱいありそう。  
一例を紹介します。

| プラグイン | できること |
|---|---|
| `z` | よく移動するディレクトリを覚えて、`z blog` のように名前の一部だけで移動できる |
| `sudo` | `Esc` を 2 回押すと、入力中（空なら直前）のコマンドの先頭に `sudo` を付ける |
| `extract` | `extract <ファイル名>` だけで、zip や tar.gz などの形式を問わず展開できる |
| `colored-man-pages` | `man` で表示されるマニュアルに色を付けて読みやすくする |

このほか、`docker` や `npm` のように、ツールごとの補完やエイリアスを追加するプラグインもあります。  
普段使っているツールの名前で探してみるといいかもしれません。

## 知っておくと良いこと

- 更新は `omz update`、アンインストールは `uninstall_oh_my_zsh` で行える

## おわりに

Oh My Zsh を導入すれば、味気なかったターミナルを簡単に装飾できます。  
表示できる情報も増やせるので、生産性の向上にもつながるはず。

素の zsh を使っている方は、ぜひ導入してみてください！

それでは(*￣▽￣)ﾉ
