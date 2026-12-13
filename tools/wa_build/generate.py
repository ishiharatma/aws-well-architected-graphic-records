#!/usr/bin/env python3
"""structure.json と ja/*.json から docs/ 配下の HTML と検索インデックスを生成する。

使い方:
    python3 tools/wa_build/generate.py            # 全ページを生成
    WA_ONLY=REL01 python3 tools/wa_build/generate.py   # 特定の質問だけ生成
    WA_OUT=/tmp/out python3 tools/wa_build/generate.py # 出力先を変更(比較検証用)

注意: このスクリプトは、公開済みの HTML を解析して再構築したものです。
      既存の docs/ と同一の出力になることを、差分比較で検証しています。
"""
import html
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = Path(os.environ.get("WA_OUT", ROOT / "docs"))
ONLY = os.environ.get("WA_ONLY")

STRUCTURE = json.loads((HERE / "structure.json").read_text(encoding="utf-8"))
OFFICIAL = STRUCTURE["source"]  # https://docs.aws.amazon.com/wellarchitected/latest/framework/

GA_ID = "G-HZW4YZ13LS"
COMPLIANCE = "AWS Well-Architected Framework 2026年11月16日 更新版"
UPDATED = "2026年12月12日"

# 柱コード -> docs/ 配下のディレクトリ名とページ名
PILLAR_DIR = {
    "FND": "00-cloud-foundations",
    "OPS": "01-operational-excellence",
    "SEC": "02-security",
    "REL": "03-reliability",
    "PERF": "04-performance-efficiency",
    "COST": "05-cost-optimization",
    "SUS": "06-sustainability",
}

RISK = {
    "High": dict(cls="high", ja="高", en="High", icon="fa-triangle-exclamation"),
    "Medium": dict(cls="medium", ja="中", en="Medium", icon="fa-circle-exclamation"),
    "Low": dict(cls="low", ja="低", en="Low", icon="fa-circle-info"),
}


def esc(s):
    return html.escape(s, quote=True)


def head(title, description, css_href, with_description=True):
    desc = f'    <meta name="description" content="{esc(description)}">\n' if with_description else ""
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
    <!-- Google tag (gtag.js) -->
    <script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
    <script>
        window.dataLayer = window.dataLayer || [];
        function gtag(){{dataLayer.push(arguments);}}
        gtag('js', new Date());
        gtag('config', '{GA_ID}');
    </script>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
{desc}    <title>{esc(title)}</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Kaisei+Decol&amp;family=Yomogi&amp;family=Zen+Kurenaido&amp;display=swap">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <link rel="stylesheet" type="text/css" href="{css_href}">
</head>
"""


FOOTER = f"""    <footer class="footer">
        <p>準拠: {COMPLIANCE} ／ 本文は英語の公式ドキュメントを日本語に要約翻訳したものです。正確な内容は公式ドキュメントを参照してください。</p>
        <p>これらのグラフィックレコードは教育目的で作成されたものであり、AWS公式ドキュメントではありません。</p>
        <p>作成者: <a href="https://ishiharatma.github.io/" target="_blank" rel="noopener">issy</a></p>
    </footer>
    <button id="scroll-to-top" type="button" aria-label="ページの先頭へ戻る"><i class="fa-solid fa-arrow-up" aria-hidden="true"></i></button>
"""


def bubble(icon, color, text, classes=""):
    return f"""                <div class="speech-bubble {classes}">
                    <span class="handwritten"><i class="fa-solid {icon} fa-lg" style="color: {color};" aria-hidden="true"></i> {text}</span>
                </div>
"""


def card(icon_cls, anim, title, sub, body, bubble_html, extra="", span=""):
    sub_html = f'<p class="card-sub">{sub}</p>' if sub else ""
    return f"""            <section class="section-card reveal {span}">
                <div class="mega-icon-container">
                    <i class="fa-solid {icon_cls} fa-5x {anim}" aria-hidden="true"></i>
                    <h2>{title}</h2>{sub_html}
                </div>
                <div class="card-content">
{body}
                </div>
{bubble_html}            </section>
"""


def kw_list(items, kind, icon):
    cls = f"keyword-list {kind}".rstrip()
    if kind == "":
        cls = "keyword-list "
    lis = "".join(
        f'<li><i class="fa-solid {icon}" aria-hidden="true"></i><span>{esc(t)}</span></li>' for t in items
    )
    return f'                    <ul class="{cls}">{lis}</ul>'


def pager(prev, nxt, up_href, up_label):
    left = (
        f'<a class="prev" href="{prev[0]}.html"><i class="fa-solid fa-chevron-left" aria-hidden="true"></i><span><small>前へ</small>{prev[0]} {esc(prev[1])}</span></a>'
        if prev else "<span></span>"
    )
    right = (
        f'<a class="next" href="{nxt[0]}.html"><span><small>次へ</small>{nxt[0]} {esc(nxt[1])}</span><i class="fa-solid fa-chevron-right" aria-hidden="true"></i></a>'
        if nxt else "<span></span>"
    )
    return f"""        <nav class="pager" aria-label="ベストプラクティス間の移動">
            {left}
            <a class="up" href="{up_href}"><i class="fa-solid fa-list" aria-hidden="true"></i><span>{up_label}</span></a>
            {right}
        </nav>
"""


def build_bp(pillar, question, ja_q, idx):
    bp = question["bps"][idx]
    jb = ja_q["bps"][bp["id"]]
    code = pillar["code"]
    pdir = PILLAR_DIR[code]
    qid = question["id"]
    risk = RISK[bp["risk"]]
    pillar_ja = JA_PILLAR[code]["title"]
    prev = (question["bps"][idx - 1]["id"], ja_q["bps"][question["bps"][idx - 1]["id"]]["title"]) if idx > 0 else None
    nxt = (question["bps"][idx + 1]["id"], ja_q["bps"][question["bps"][idx + 1]["id"]]["title"]) if idx + 1 < len(question["bps"]) else None

    s = head(f'{bp["id"]} {jb["title"]} - AWS Well-Architected グラレコ', jb["intro"], "../../css/style.css")
    s += f"""<body class="pillar-{code.lower()}">
    <a class="skip-link" href="#main">本文へスキップ</a>
    <nav class="breadcrumb" aria-label="パンくずリスト"><ol><li><a href="../../index.html">トップ</a></li><li><a href="../{pdir}.html">{esc(pillar_ja)}</a></li><li><a href="{qid}.html">{qid} {esc(ja_q["title"])}</a></li><li aria-current="page">{bp["id"]}</li></ol></nav>
    <header class="header">
        <i class="fa-solid {jb["icon"]} header-icon fa-beat-fade" style="--fa-animation-duration: 3s;" aria-hidden="true"></i>
        <div><span class="bp-id">{bp["id"]}</span></div>
        <h1>{esc(jb["title"])}</h1>
        <p class="title-en">{esc(bp["title_en"])}</p>
        <div class="speech-bubble top header-bubble">
            <span class="handwritten"><i class="fa-solid fa-comment-dots fa-lg" style="color: var(--ui-color-2);" aria-hidden="true"></i> {esc(jb["intro"])}</span>
        </div>
        <p><a class="official-link" href="{OFFICIAL}{bp["href"]}" target="_blank" rel="noopener"><i class="fa-solid fa-arrow-up-right-from-square" aria-hidden="true"></i> 公式ドキュメント ({bp["id"]})</a></p>
        <p class="header-meta">準拠: {COMPLIANCE} ／ 最終更新: {UPDATED}</p>
    </header>

    <main id="main" class="main-content">
        <div class="section-layout">
"""
    # リスク
    s += f"""            <section class="section-card reveal ">
                <div class="mega-icon-container">
                    <i class="fa-solid fa-triangle-exclamation fa-5x fa-beat-fade" aria-hidden="true"></i>
                    <h2>リスクレベル</h2>
                </div>
                <div class="card-content">
                    <div class="risk-{risk["cls"]}">
                        <div class="risk-label"><i class="fa-solid {risk["icon"]}" aria-hidden="true"></i> {risk["ja"]}</div>
                        <div class="risk-meter" aria-hidden="true"><span></span><span></span><span></span></div>
                    </div>
                    <p>このベストプラクティスを確立しない場合に晒されるリスクのレベルです。</p>
                </div>
                <div class="speech-bubble variant-2">
                    <span class="handwritten"><i class="fa-solid fa-scale-balanced fa-lg" style="color: var(--ui-color-5);" aria-hidden="true"></i> リスクレベル：<span class="keyword-tag">{risk["ja"]} ({risk["en"]})</span></span>
                </div>
            </section>
"""
    s += card("fa-bullseye", "fa-bounce", "期待される成果", "Desired outcome",
              kw_list(jb["outcome"], "good", "fa-circle-check"),
              bubble("fa-flag-checkered", "var(--ui-color-1)", "目指す姿はこれ！"))
    s += card("fa-ban", "fa-shake", "よくあるアンチパターン", "Common anti-patterns",
              kw_list(jb["anti"], "anti", "fa-xmark"),
              bubble("fa-magnifying-glass", "var(--ui-color-5)", "当てはまっていないかチェック！", "variant-2 right"))
    s += card("fa-thumbs-up", "fa-bounce", "確立するメリット", "Benefits",
              kw_list(jb["benefits"], "", "fa-star"),
              bubble("fa-lightbulb", "var(--ui-color-2)", "取り組むと得られること", "variant-1"))
    steps = "".join(f"<li>{esc(t)}</li>" for t in jb["steps"])
    body = f'                    <ol class="step-flow">{steps}</ol>'
    services = bp.get("services") or []
    if services:
        tags = "".join(f'<span class="keyword-tag">{esc(x)}</span>' for x in services)
        body += (
            '<p style="margin-top:14px;"><i class="fa-brands fa-aws fa-lg" style="color: var(--ui-color-2);" aria-hidden="true"></i> '
            "公式ページ本文で参照されているAWSサービス・ドキュメント:</p>"
            f"<p>{tags}</p>"
        )
    s += card("fa-shoe-prints", "fa-flip", "実装ステップ", "Implementation steps", body,
              bubble("fa-person-walking", "var(--ui-color-1)",
                     "詳しい手順は公式ドキュメントの「Implementation steps」へ", "top"),
              span="span-all")
    res = (bp.get("resources") or [])[:10]  # 公式ページの先頭10件まで
    if res:
        lis = "".join(
            f'<li><i class="fa-solid fa-book-open" aria-hidden="true"></i><a href="{esc(u)}" target="_blank" rel="noopener">{esc(t)}</a></li>'
            for t, u in res
        )
        s += card("fa-book", "", "関連リソース", "Resources (公式ドキュメント掲載のリンク / 英語)",
                  f'                    <ul class="resource-list">{lis}</ul>', "", span="span-all")
    s += "        </div>\n\n"
    s += pager(prev, nxt, f"{qid}.html", f"{qid} 一覧へ")
    s += "    </main>\n" + FOOTER
    s += '    <script src="../../js/main.js"></script>\n</body>\n</html>\n'
    return s


def stats_band(stats):
    items = "\n".join(
        f'            <div class="stat"><span class="num">{n}</span><span class="lbl">{lbl}</span></div>'
        for n, lbl in stats
    )
    return f"""        <div class="stats-band reveal">
{items}
        </div>
"""


def risk_counts(bps):
    return [
        (len(bps), "ベストプラクティス"),
        (sum(b["risk"] == "High" for b in bps), "リスク：高"),
        (sum(b["risk"] == "Medium" for b in bps), "リスク：中"),
        (sum(b["risk"] == "Low" for b in bps), "リスク：低"),
    ]


def link_card(href, icon, cid, title_ja, title_en, desc, foot):
    return f"""            <a class="link-card reveal" href="{href}">
                <div class="lc-head">
                    <i class="fa-solid {icon} lc-icon" aria-hidden="true"></i>
                    <div><div class="lc-id">{cid}</div><h3>{esc(title_ja)}</h3></div>
                </div>
                <p class="lc-en">{esc(title_en)}</p>
                <p class="lc-desc">{esc(desc)}</p>
                <div class="lc-foot">{foot}</div>
            </a>
"""


def risk_badge(risk):
    r = RISK[risk]
    return f'<span class="risk-badge {r["cls"]}"><i class="fa-solid {r["icon"]}" aria-hidden="true"></i> リスク：{r["ja"]}</span>'


def build_question(pillar, question, ja_q):
    code = pillar["code"]
    pdir = PILLAR_DIR[code]
    qid = question["id"]
    pillar_ja = JA_PILLAR[code]["title"]
    intro = ja_q["intro"]
    s = head(f'{qid} {ja_q["title"]} - AWS Well-Architected グラレコ', intro[0], "../../css/style.css")
    paras = "".join(f"<p>{esc(t)}</p>" for t in intro)
    s += f"""<body class="pillar-{code.lower()}">
    <a class="skip-link" href="#main">本文へスキップ</a>
    <nav class="breadcrumb" aria-label="パンくずリスト"><ol><li><a href="../../index.html">トップ</a></li><li><a href="../{pdir}.html">{esc(pillar_ja)}</a></li><li aria-current="page">{qid} {esc(ja_q["title"])}</li></ol></nav>
    <header class="header">
        <i class="fa-solid {ja_q["icon"]} header-icon fa-bounce" style="--fa-animation-duration: 3s;" aria-hidden="true"></i>
        <div><span class="bp-id">{qid}</span></div>
        <h1>{esc(ja_q["title"])}</h1>
        <p class="title-en">{esc(question["title_en"])}</p>
        <div class="header-description">{paras}</div>
        <p><a class="official-link" href="{OFFICIAL}{question["href"]}" target="_blank" rel="noopener"><i class="fa-solid fa-arrow-up-right-from-square" aria-hidden="true"></i> 公式ドキュメント ({qid})</a></p>
        <p class="header-meta">準拠: {COMPLIANCE} ／ 最終更新: {UPDATED}</p>
    </header>

    <main id="main" class="main-content">

"""
    s += stats_band(risk_counts(question["bps"]))
    s += '        <div class="section-layout">\n'
    s += card("fa-bullseye", "fa-bounce", "このカテゴリが目指すこと", "Capability intent",
              kw_list(ja_q["intent"], "good", "fa-circle-check"),
              bubble("fa-flag-checkered", "var(--ui-color-1)", "目指す状態のチェックリスト"), span="span-2")
    s += card("fa-eye", "fa-beat-fade", "注意すべきよくある問題", "Common issues to watch for",
              kw_list(ja_q["issues"], "anti", "fa-triangle-exclamation"),
              bubble("fa-magnifying-glass", "var(--ui-color-5)", "現場で起きがちな落とし穴", "variant-2 right"), span="span-2")
    s += "        </div>\n"
    s += '        <h2 class="section-title"><i class="fa-solid fa-list-check" aria-hidden="true"></i> ベストプラクティス一覧</h2>\n'
    s += '        <div class="link-grid">\n'
    for bp in question["bps"]:
        jb = ja_q["bps"][bp["id"]]
        s += link_card(f'{bp["id"]}.html', jb["icon"], bp["id"], jb["title"], bp["title_en"], jb["intro"],
                       risk_badge(bp["risk"]) + '<span>詳しく見る <i class="fa-solid fa-arrow-right" aria-hidden="true"></i></span>')
    s += "        </div>\n"
    s += f"""        <nav class="pager" aria-label="移動">
            <span></span>
            <a class="up" href="../{pdir}.html"><i class="fa-solid fa-arrow-turn-up" aria-hidden="true"></i><span>{esc(pillar_ja)}へ戻る</span></a>
            <span></span>
        </nav>
"""
    s += "    </main>\n" + FOOTER
    s += '    <script src="../../js/main.js"></script>\n</body>\n</html>\n'
    return s


def build_pillar(pillar):
    code = pillar["code"]
    pdir = PILLAR_DIR[code]
    jp = JA_PILLAR[code]
    qs = pillar["questions"]
    all_bps = [b for q in qs for b in q["bps"]]
    s = head(f'{jp["title"]} - AWS Well-Architected グラレコ', jp["intro"][0], "../css/style.css")
    paras = "".join(f"<p>{esc(t)}</p>" for t in jp["intro"])
    s += f"""<body class="pillar-{code.lower()}">
    <a class="skip-link" href="#main">本文へスキップ</a>
    <nav class="breadcrumb" aria-label="パンくずリスト"><ol><li><a href="../index.html">トップ</a></li><li aria-current="page">{esc(jp["title"])}</li></ol></nav>
    <header class="header">
        <i class="fa-solid {jp["icon"]} header-icon fa-beat-fade" style="--fa-animation-duration: 3s;" aria-hidden="true"></i>
        <h1>{esc(jp["title"])}</h1>
        <p class="title-en">{esc(pillar["title_en"])}</p>
        <div class="header-description">{paras}</div>
        <p><a class="official-link" href="{OFFICIAL}{pillar["href"]}" target="_blank" rel="noopener"><i class="fa-solid fa-arrow-up-right-from-square" aria-hidden="true"></i> 公式ドキュメント</a></p>
        <p class="header-meta">準拠: {COMPLIANCE} ／ 最終更新: {UPDATED}</p>
    </header>

    <main id="main" class="main-content">

"""
    s += stats_band([(len(qs), "カテゴリ")] + risk_counts(all_bps))
    small = lambda en: f'<small style="font-size:15px;color:#777;font-style:italic;">{esc(en)}</small>'
    s += f'        <h2 class="section-title"><i class="fa-solid fa-compass" aria-hidden="true"></i> 設計原則 {small("Design principles")}</h2>\n'
    s += '        <div class="section-layout">\n'
    for i, pr in enumerate(jp["principles"]):
        en = pillar["principles"][i]["name"]
        s += f"""            <section class="section-card reveal">
                <div class="mega-icon-container">
                    <i class="fa-solid {jp["principle_icons"][i]} fa-5x" aria-hidden="true"></i>
                    <h2>{esc(pr["name"])}</h2>
                    <p class="card-sub">{esc(en)}</p>
                </div>
                <div class="card-content"><p>{esc(pr["desc"])}</p></div>
            </section>
"""
    s += '        </div>\n        <div class="section-divider"></div>\n\n'
    qmap = {q["id"]: q for q in qs}
    for ai, area in enumerate(jp["areas"]):
        en_area = pillar["areas"][ai]
        s += f'        <h2 class="section-title"><i class="fa-solid {area["icon"]}" aria-hidden="true"></i> {esc(area["name"])} {small(en_area["name"])}</h2>\n'
        s += f'        <p class="section-lead">{esc(area["desc"])}</p>\n'
        s += '        <div class="link-grid">\n'
        for qid in en_area["qids"]:
            q = qmap[qid]
            jq = JA_Q[qid]
            bps = q["bps"]
            hi = sum(b["risk"] == "High" for b in bps)
            me = sum(b["risk"] == "Medium" for b in bps)
            lo = sum(b["risk"] == "Low" for b in bps)
            foot = (f'<span><i class="fa-solid fa-list-check" aria-hidden="true"></i> {len(bps)} BP（高 {hi} / 中 {me} / 低 {lo}）</span>'
                    '<span>詳しく見る <i class="fa-solid fa-arrow-right" aria-hidden="true"></i></span>')
            s += link_card(f'{qid.lower()}/{qid}.html', jq["icon"], qid, jq["title"], q["title_en"], jq["intro"][0], foot)
        s += "        </div>\n"
    s += """        <nav class="pager" aria-label="移動">
            <span></span>
            <a class="up" href="../index.html"><i class="fa-solid fa-house" aria-hidden="true"></i><span>トップへ戻る</span></a>
            <span></span>
        </nav>
"""
    s += "    </main>\n" + FOOTER
    s += '    <script src="../js/main.js"></script>\n</body>\n</html>\n'
    return s


INDEX_INTRO = """        <div class="author-speech-row">
            <img src="images/author-icon.png" alt="作成者のアイコン（AWS Community Builder）" class="author-image" width="130" height="144">
            <div class="speech-bubble left">
                <span class="handwritten">
                    <i class="fa-solid fa-lightbulb fa-lg" style="color: var(--ui-color-2);" aria-hidden="true"></i>
                    AWS Well-Architected Framework の Cloud Foundations と 6つの柱を
                    グラフィックレコーディング風にわかりやすく解説します！<br>
                    <span class="keyword-tag">視覚的理解</span><span class="keyword-tag">ベストプラクティス</span>
                </span>
                <p class="official-links" style="margin-top: 12px; display: flex; flex-wrap: wrap; gap: 10px;">
                    <a class="official-link" href="https://docs.aws.amazon.com/wellarchitected/latest/framework/cloud-foundations.html" target="_blank" rel="noopener"><i class="fa-solid fa-arrow-up-right-from-square" aria-hidden="true"></i> 公式: Well-Architected Cloud Foundations</a>
                    <a class="official-link" href="https://docs.aws.amazon.com/wellarchitected/latest/framework/workloads.html" target="_blank" rel="noopener"><i class="fa-solid fa-arrow-up-right-from-square" aria-hidden="true"></i> 公式: Well-Architected Cloud Workloads</a>
                </p>
            </div>
        </div>

        <div class="notice" lang="en">
            <i class="fa-solid fa-language" aria-hidden="true" style="color: var(--ui-color-2);"></i>
            <strong>English readers:</strong> This site is written in Japanese only. Please use your browser's built-in translation feature (for example, in Chrome, Edge or Safari) to read it in English.
        </div>

        <div class="notice">
            <i class="fa-solid fa-circle-info" aria-hidden="true" style="color: var(--ui-color-2);"></i>
            2026年11月16日の公式フレームワーク改訂（6つの柱のホワイトペーパー統合、Cloud Foundations 新設、全ベストプラクティスの刷新）に合わせて全面的に作り直しました。
            改訂前（2025年2月版ベース）のページは <a href="v1/index.html">v1 アーカイブ</a> に残しています。
        </div>

        <div class="search-box" role="search">
            <i class="fa-solid fa-magnifying-glass" aria-hidden="true"></i>
            <label for="bp-search" class="skip-link">ベストプラクティスを検索</label>
            <input id="bp-search" type="search" placeholder="ベストプラクティスを検索（例: REL01、バックアップ、quota）" autocomplete="off">
            <ul id="bp-search-results" class="search-results"></ul>
        </div>

"""


def build_index():
    total = sum(len(q["bps"]) for p in STRUCTURE["pillars"] for q in p["questions"])
    s = head("AWS Well-Architected Framework - グラフィックレコーディング",
             "AWS Well-Architected Framework のベストプラクティスをグラフィックレコーディング風に解説", "css/style.css")
    s += f"""<body>
    <a class="skip-link" href="#main">本文へスキップ</a>
    <header class="header">
        <i class="fa-solid fa-building-columns header-icon fa-beat-fade" style="--fa-animation-duration: 3s;" aria-hidden="true"></i>
        <h1>AWS Well-Architected Framework</h1>
        <p class="title-en">グラフィックレコーディング風インフォグラフィック</p>
        <p class="header-meta">準拠: AWS Well-Architected Framework 2026年11月16日 更新版（Cloud Foundations ＋ 6つの柱 / 全 {total} ベストプラクティス） ／ 最終更新: {UPDATED}</p>
    </header>

    <main id="main" class="main-content">
"""
    s += INDEX_INTRO
    s += '        <div class="section-layout">\n'
    for pillar in STRUCTURE["pillars"]:
        code = pillar["code"]
        pdir = PILLAR_DIR[code]
        jp = JA_PILLAR[code]
        qs = pillar["questions"]
        nbp = sum(len(q["bps"]) for q in qs)
        lis = "".join(
            f'<li><i class="fa-solid {JA_Q[q["id"]]["icon"]}" aria-hidden="true"></i><span>{q["id"]} {esc(JA_Q[q["id"]]["title"])}</span></li>'
            for q in qs[:4]
        )
        if len(qs) > 4:
            lis += f'<li><i class="fa-solid fa-ellipsis" aria-hidden="true"></i><span>ほか {len(qs) - 4} カテゴリ</span></li>'
        s += f"""            <section class="section-card reveal pillar-{code.lower()}">
                <div class="mega-icon-container">
                    <i class="fa-solid {jp["icon"]} fa-5x" aria-hidden="true"></i>
                    <h2>{esc(jp["title"])}</h2>
                    <p class="card-sub">{esc(pillar["title_en"])}</p>
                </div>
                <div class="card-content">
                    <p>{esc(jp["summary"])}</p>
                    <p><span class="keyword-tag">{len(qs)} カテゴリ</span><span class="keyword-tag">{nbp} BP</span></p>
                    <ul class="keyword-list">{lis}</ul>
                    <p style="text-align:center;"><a class="official-link" href="{pdir}/{pdir}.html"><i class="fa-solid fa-arrow-right" aria-hidden="true"></i> 詳細を見る</a></p>
                </div>
            </section>
"""
    s += "        </div>\n    </main>\n" + FOOTER
    s += '    <script src="js/main.js"></script>\n    <script src="js/search-index.js"></script>\n    <script src="js/search.js"></script>\n</body>\n</html>\n'
    return s


def build_search_index():
    items = []
    for pillar in STRUCTURE["pillars"]:
        pdir = PILLAR_DIR[pillar["code"]]
        for q in pillar["questions"]:
            for bp in q["bps"]:
                ja = JA_Q[q["id"]]["bps"][bp["id"]]["title"]
                url = f'{pdir}/{q["id"].lower()}/{bp["id"]}.html'
                items.append(
                    "{\n"
                    f'"id": {json.dumps(bp["id"], ensure_ascii=False)},\n'
                    f'"ja": {json.dumps(ja, ensure_ascii=False)},\n'
                    f'"en": {json.dumps(bp["title_en"], ensure_ascii=False)},\n'
                    f'"url": {json.dumps(url, ensure_ascii=False)}\n'
                    "}"
                )
    return "// 自動生成ファイル (tools/wa_build/generate.py)\nconst WA_INDEX = [\n" + ",\n".join(items) + "\n];\n"


def load_ja():
    ja_q = {}
    for p in HERE.joinpath("ja").glob("*.json"):
        if p.name.startswith("_"):
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        ja_q[d["id"]] = d
    ja_p = {}
    for p in HERE.joinpath("ja").glob("_*.json"):
        ja_p[p.stem[1:]] = json.loads(p.read_text(encoding="utf-8"))
    return ja_q, ja_p


JA_Q, JA_PILLAR = load_ja()


def write(path, text):
    path = OUT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="")


def main():
    if not ONLY:
        write("index.html", build_index())
        write("js/search-index.js", build_search_index())
    for pillar in STRUCTURE["pillars"]:
        pdir = PILLAR_DIR[pillar["code"]]
        if not ONLY:
            write(f"{pdir}/{pdir}.html", build_pillar(pillar))
        for q in pillar["questions"]:
            if ONLY and q["id"] != ONLY:
                continue
            ja_q = JA_Q[q["id"]]
            write(f'{pdir}/{q["id"].lower()}/{q["id"]}.html', build_question(pillar, q, ja_q))
            for i, bp in enumerate(q["bps"]):
                write(f'{pdir}/{q["id"].lower()}/{bp["id"]}.html', build_bp(pillar, q, ja_q, i))


if __name__ == "__main__":
    main()
