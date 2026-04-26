<p align="center">
  <a href="https://github.com/izag8216/envsnap">
    <img src="assets/header.svg" alt="envsnap header" width="100%">
  </a>
</p>

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)
[![CI](https://img.shields.io/badge/CI-GitHub_Actions-2088FF?style=for-the-badge&logo=github-actions&logoColor=white)](https://github.com/izag8216/envsnap/actions)
[![Version](https://img.shields.io/badge/Version-0.1.0-blueviolet?style=for-the-badge)](https://github.com/izag8216/envsnap/releases)

**[English](README.md) | [日本語](README.ja.md)**

</div>

---

## 概要

`envsnap` は、開発環境の状態 -- ランタイムのバージョンとパッケージ一覧 -- をキャプチャ、比較、レポートする軽量CLIツールです。Python、Node.js、Ruby、Go、Rust、Homebrewに対応しています。

新しいマシンへの移行、「私の環境では動く」問題のデバッグ、環境の経時変化の追跡など、envsnapは構造化された差分可能なスナップショットをYAMLまたはJSONで提供します。

## 特徴

- **マルチランタイム対応** -- Python、Node.js、Ruby、Go、Rust（pyenv、nvm、rbenvなどのバージョンマネージャー対応）
- **マルチパッケージマネージャー対応** -- pip、npm、Homebrew、gem
- **2つのスナップショットを比較** -- 追加、削除、アップグレードされたパッケージとランタイムを確認
- **リッチなレポート** -- Markdown、プレーンテキスト、JSON出力
- **ドライラン復元** -- 任意のスナップショットから復元コマンドを生成
- **ゼロコンフィグ** -- すぐに使えます。セットアップ不要

## インストール

### PyPIから（推奨）

```bash
pip install envsnap
```

### uvで

```bash
uv tool install envsnap
```

### ソースから

```bash
git clone https://github.com/izag8216/envsnap.git
cd envsnap
pip install -e ".[dev]"
```

## クイックスタート

### スナップショットを取得

```bash
envsnap capture --output env_20260418.yml
```

### 2つのスナップショットを比較

```bash
envsnap diff env_20260401.yml env_20260418.yml
```

### レポートを生成

```bash
envsnap report env_20260418.yml --format markdown --output report.md
```

### 復元をプレビュー

```bash
envsnap restore env_20260418.yml --dry-run
```

## コマンド

| コマンド | 説明 |
|---------|-------------|
| `envsnap capture` | 現在の環境スナップショットを取得 |
| `envsnap diff <old> <new>` | 2つのスナップショットを比較 |
| `envsnap report <snapshot>` | フォーマットされたレポートを生成 |
| `envsnap restore <snapshot>` | 復元プランを表示（ドライラン） |

詳細なオプションは各コマンドに `--help` を付けて確認してください。

## 出力例

### キャプチャ（YAML）

```yaml
timestamp: "2026-04-18T12:00:00+00:00"
os: "macOS-14.4-arm64-arm-64bit"
shell: "/bin/zsh"
runtimes:
  - name: "python"
    version: "Python 3.12.0"
    path: "/usr/local/bin/python3"
    manager: "pyenv"
  - name: "node"
    version: "v21.0.0"
    path: "/usr/local/bin/node"
    manager: "nvm"
packages:
  - name: "requests"
    version: "2.31.0"
    manager: "pip"
  - name: "git"
    version: "2.42.0"
    manager: "brew"
```

### 差分サマリー

```yaml
summary:
  runtimes_added: 0
  runtimes_removed: 0
  runtimes_changed: 1
  packages_added: 3
  packages_removed: 1
  packages_changed: 5
```

## 開発

セットアップ手順は [CONTRIBUTING.md](CONTRIBUTING.md) を参照してください。

```bash
pytest              # テスト実行
ruff check src tests # リント
mypy src/envsnap     # 型チェック
```

## ライセンス

MIT License -- 詳細は [LICENSE](LICENSE) を参照してください。

---

> Generated with [yusaku](https://github.com/izag8216) -- OSS Idea Generator & Builder
