"""生成可离线查找的静态读本。仅将明确列入清单的公开材料写入站点。"""

import json
import shutil
import tempfile
from pathlib import Path
from reader import (
    ROOT,
    SITE,
    CHAPTERS,
    READ,
    BOOK,
    ZIP,
    PDF,
    GIT,
    target,
    render,
    nav,
    paths,
    escape,
)


def layout(title, current, content):
    menu = "".join(
        f"<details {'open' if any(c['path'] == current and c['part'] == p['id'] for c in BOOK['chapters']) else ''}><summary>{p['title']}</summary>"
        + nav([c for c in BOOK["chapters"] if c["part"] == p["id"]])
        + "</details>"
        for p in BOOK["parts"]
    )
    links = '<a href="contents.html">完整目录</a><a href="examples-lab-README.html">实验室</a><a href="project-README.html">实战项目</a><a href="guides-README.html">指南</a>'
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · AI 应用工程</title><link rel="stylesheet" href="reader.css"><link rel="icon" href="images/logo.svg"></head>
<body><a href="#article" class="skip">跳到正文</a>
<header><div><a class="name" href="index.html"><img src="images/logo.svg" width="32" alt="">AI 应用工程</a>
<nav>{links}</nav><button id="find">搜索</button><button id="theme" aria-label="切换深浅色">深色</button><button id="menu" aria-expanded="false">目录</button></div></header>
<div class="shell"><aside id="side">
<div class="minor">第一版　 /　AAE–01</div>
<a href="preface.html">前言</a><a href="start.html">如何使用本书</a><a href="ch00.html">序章　小林的车票</a>
{menu}<a href="end.html">后记</a><hr>{links}
<a href="examples-实验路线.html">逐章任务</a><a href="project-cross-book.html">三书对读</a>
<a href="docs-guide-cases.html">术语与编号</a><a href="docs-guide-acceptance.html">验收追踪</a>
<a href="books-README.html">下载与版本</a><a href="{GIT}">GitHub ↗</a></aside>
<main id="article">{content}<footer>AI 工程技术系列　 /　袁梦伟　 ·　<a href="{GIT}/issues">勘误</a>　 ·　<a href="books-README.html#license">MIT 许可</a>　 ·　<a href="#">回到页首 ↑</a></footer></main></div>
<dialog id="dialog"><form method="dialog"><label for="query">查章节、小节或正文</label><button>关闭</button></form>
<input type="search" id="query" placeholder="搜索回执、撤权或 7.3" autofocus><div id="matches" aria-live="polite"></div></dialog>
<script src="index-data.js"></script><script src="reader.js"></script></body></html>"""


def build(site, offline=False):
    site.mkdir(parents=True, exist_ok=True)
    pages = paths()
    index = []
    hero = (
        f"""<div class="hero"><div><div class="minor">AI 工程技术系列　 /　03</div>
        <h1>AI 应用工程</h1><h2>从需求到交付</h2>
        <p>一页没收到的公告，一个已经按下的按钮。跟着一笔决定，做出可以由别人接手的系统。</p>
        <nav class="start"><a class="primary" href="ch00.html">从序章开始 →</a><a id="resume" hidden>继续阅读</a></nav></div>
        <img src="images/cover.png" width="220" alt="AI 应用工程书封"></div>
        <div class="strip"><a href="contents.html">九篇 39 章</a> · <a href="{("../" if offline else "") + PDF}">整书 PDF</a> · """
        + (
            '<a href="../先读我.md">离线包说明</a>'
            if offline
            else f'<a href="{ZIP}">下载离线包</a>'
        )
        + """</div>
        <h2>今天先做哪件事？</h2>
        <div class="options"><a href="docs-chapters-bid-samples.html"><b>01　拿一份更正</b><br>先凭手中三页给同事答复。</a>
        <a href="examples-bid-study-README.html"><b>02　运行工作台</b><br>复现断线，查回刚才的决定。</a>
        <a href="project-cases-contract-review.html"><b>03　核对三版稿</b><br>同一份合同，为什么只得两分？</a></div>
        <h2>按篇阅读</h2>"""
    )
    for part in BOOK["parts"]:
        first = next(c for c in BOOK["chapters"] if c["part"] == part["id"])
        hero += f'<p class="route"><a href="{target(first["path"])}">{escape(part["title"])} →</a><br>{escape(part["goal"])}</p>'
    (site / "index.html").write_text(layout("从需求到交付", "", hero), encoding="utf-8")
    for path in pages:
        soup = render(path, pages)
        title = soup.h1.get_text()
        for h in soup.select("h1,h2"):
            snippets = []
            for e in h.next_siblings:
                if e.name in ("h1", "h2"):
                    break
                if e.name in (
                    "p",
                    "ul",
                    "ol",
                    "blockquote",
                    "table",
                    "div",
                    "h3",
                    "h4",
                    "pre",
                    "figure",
                ):
                    snippets.append(e.get_text(" ", strip=True))
            index.append(
                [
                    target(path) + ("#" + h["id"] if h.has_attr("id") else ""),
                    title,
                    h.get_text(),
                    " ".join(snippets),
                ]
            )
        if offline:
            for link in soup.select("a[href]"):
                if link["href"] in (PDF, ZIP):
                    link["href"] = (
                        "../" + PDF if link["href"] == PDF else "../先读我.md"
                    )
        body = f"<article>{soup}</article>"
        if path in READ:
            i = READ.index(path)
            if path in CHAPTERS:
                chapter = BOOK["chapters"][CHAPTERS.index(path)]
                part = chapter["part"]
                tag = BOOK["parts"][part - 1]["title"] if part else "开篇体验"
                body = f'<div class="minor">{tag}</div>' + body
            prev = target(READ[i - 1]) if i else "index.html"
            nxt = target(READ[i + 1]) if i + 1 < len(READ) else "index.html"
            body += f'<nav class="turn"><a href="{prev}">← 上一章</a><a href="contents.html">目录</a><a href="{nxt}">{"下一章 →" if i + 1 < len(READ) else "返回首页"}</a></nav>'
        (site / target(path)).write_text(layout(title, path, body), encoding="utf-8")
    (site / "index-data.js").write_text(
        "window.bookIndex=" + json.dumps(index, ensure_ascii=False) + ";",
        encoding="utf-8",
    )
    for folder in ("images", "book/assets", "docs/images/bid"):
        for f in (ROOT / folder).iterdir():
            if f.suffix in (".png", ".svg", ".html"):
                dest = site / f.relative_to(ROOT)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(f, dest)
    for suffix in ("css", "js"):
        shutil.copyfile(ROOT / f"scripts/reader.{suffix}", site / f"reader.{suffix}")
    if not offline:
        (site / "books").mkdir(exist_ok=True)
        for f in (PDF, ZIP, "books/series.json"):
            shutil.copyfile(ROOT / f, site / f)
    print("离线" if offline else "站点", len(pages), "份材料", len(index), "条搜索记录")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        build(Path(tmp))
        if SITE.is_symlink():
            raise SystemExit("site 不能是软链接")
        if SITE.exists() and any(SITE.iterdir()) and not (SITE / ".aae-build").exists():
            raise SystemExit("site 已含其他文件，请另存后重试")
        if SITE.exists():
            shutil.rmtree(SITE)
        shutil.copytree(tmp, SITE)
        (SITE / ".aae-build").touch()
