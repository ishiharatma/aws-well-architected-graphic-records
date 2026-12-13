# wa_build — ページ生成ツール

`docs/` 配下の最新版ページ（AWS Well-Architected Framework 2026年11月16日改訂版準拠）を生成するスクリプト一式です。
`docs/v1/` の旧版アーカイブはこのツールの対象外です（手作業で作られた旧ページをそのまま保存しています）。

## 構成

| ファイル | 役割 |
| --- | --- |
| `build_structure.py` | 公式ドキュメントの目次 (`toc-contents.json`) と各ページの Markdown を取得し、英語データ `en.json` と `structure.json` を作る |
| `parse_official.py` | 公式 Markdown を解析して英語データを作る（`build_structure.py` から呼ばれる） |
| `structure.json` | 柱・質問・ベストプラクティスの ID、英語タイトル、リスクレベル、公式 URL（全 261 BP） |
| `ja/_<柱コード>.json` | 柱ページの日本語テキスト（概要、設計原則、エリア） |
| `ja/<質問ID>.json` | 質問（カテゴリ）と配下の各ベストプラクティスの日本語テキスト |
| `generate.py` | `structure.json` と `ja/*.json` から HTML・検索インデックスを生成する |

日本語テキストは公式英語版をもとにした要約翻訳です（公式日本語版は執筆時点で改訂前の内容のため）。

## 使い方

```bash
# 全ページを生成（翻訳 JSON に不足があると exit 1）
python3 tools/wa_build/generate.py
```

```bash
# 特定の質問だけを生成（不足チェックなし）
WA_ONLY=REL01 python3 tools/wa_build/generate.py
```

```bash
# 公式ドキュメントが更新されたとき：構造データを取り直す（作業ディレクトリは .work/、git 管理外）
python3 tools/wa_build/build_structure.py
```

`structure.json` が変わった場合は、差分のある質問の `ja/*.json` を更新してから `generate.py` を実行してください。

## 出力先

| 種類 | パス |
| --- | --- |
| トップ | `docs/index.html` |
| 柱 | `docs/<柱ディレクトリ>/<柱ディレクトリ>.html`（例: `docs/03-reliability/03-reliability.html`） |
| 質問 | `docs/<柱ディレクトリ>/<質問ID小文字>/<質問ID>.html` |
| ベストプラクティス | `docs/<柱ディレクトリ>/<質問ID小文字>/<BP-ID>.html` |
| 検索インデックス | `docs/js/search-index.js` |

柱ディレクトリ: `00-cloud-foundations` / `01-operational-excellence` / `02-security` / `03-reliability` / `04-performance-efficiency` / `05-cost-optimization` / `06-sustainability`

## 翻訳 JSON の形式

```json
{
  "id": "REL01", "title": "…", "icon": "fa-…",
  "intro": ["…"], "intent": ["…"], "issues": ["…"],
  "bps": {
    "REL01-BP01": {
      "title": "…", "icon": "fa-…", "intro": "…",
      "outcome": ["…"], "anti": ["…"], "benefits": ["…"], "steps": ["…"]
    }
  }
}
```

- `icon` は Font Awesome 6.4.0 Free (solid) のアイコン名を使います。
- `steps` の件数は公式の実装手順の件数と揃えます。
