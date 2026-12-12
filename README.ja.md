# AWS Well-Architected グラフィックレコード集

AWSウェルアーキテクテッドフレームワークをグラフィックレコーディングで視覚的に解説するリポジトリです。AWS設計原則とベストプラクティスを直感的に理解するための視覚資料を提供しています。

## 🌐 Webサイト

GitHub Pagesサイトはこちら: [https://ishiharatma.github.io/aws-well-architected-graphic-records](https://ishiharatma.github.io/aws-well-architected-graphic-records)

*[English README is here](README.md)*

## 📋 概要

このプロジェクトでは、AWSウェルアーキテクテッドフレームワーク（2026年11月16日改訂版）のクラウド基盤（Cloud Foundations）と6つの柱、全261ベストプラクティスを視覚化したグラフィックレコーディングを提供しています：

- クラウド基盤（Cloud Foundations）
- 運用上の優秀性
- セキュリティ
- 信頼性
- パフォーマンス効率
- コスト最適化
- 持続可能性

これらの視覚資料は、アーキテクト、開発者、意思決定者がAWSのベストプラクティスをより理解しやすくすることを目的としています。

## 🖼️ プレビュー

![サンプルグラフィックレコード](docs/images/sample-preview.png)

## 🗂️ 構成

| パス | 内容 |
| --- | --- |
| `docs/index.html` | トップページ（最新版） |
| `docs/00-cloud-foundations/` 〜 `docs/06-sustainability/` | 柱 → 質問 → ベストプラクティスの各ページ |
| `docs/v1/` | 改訂前（2025年2月版ベース）の旧版アーカイブ |
| `tools/wa_build/` | ページ生成ツール（[使い方](tools/wa_build/README.md)） |

ページ本文は公式英語版をもとにした要約翻訳です。正確な内容は各ページの「公式ドキュメント」リンクから原文を確認してください。

## 🔧 再生成

```bash
python3 tools/wa_build/generate.py
```


## 📜 ライセンス

このプロジェクトは[MITライセンス](LICENSE)の下で公開されています。

## 👏 謝辞

- 包括的なウェルアーキテクテッドフレームワークを作成したAWS

---

*これらのグラフィックレコードは教育目的で作成されたものであり、AWS公式ドキュメントではありません。*
