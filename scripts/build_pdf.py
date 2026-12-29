"""从浏览器与阅读站共用的 HTML 排印，保留书签和原型内部跳转。"""

from pathlib import Path
import os
import json
import hashlib
import tempfile
import fitz
from playwright.sync_api import sync_playwright
from reader import ROOT, BOOK, PDF_PAGES, CHAPTERS, PDF, paths, target, render, escape


def main():
    pages = paths()
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_BIN"))
        page = browser.new_page(
            viewport={"width": 960, "height": 1320}, device_scale_factor=1.5
        )
        page.route("https://**/*", lambda r: r.abort())
        page.route("http://**/*", lambda r: r.abort())
        page.goto((ROOT / "images/cover.svg").as_uri())
        page.screenshot(path=str(ROOT / "images/cover.png"))
        toc = []
        for p in BOOK["parts"]:
            num = p["id"]
            if num in (1, 6):
                toc.append(
                    '<section class="toc"><h1>目录　'
                    + ("上" if num == 1 else "下")
                    + "</h1>"
                )
            if num == 1:
                toc.append(
                    '<a href="#preface">前言</a>　<a href="#start">如何使用本书</a>　<a href="#ch00">序章</a>'
                )
            toc.append("<h3>" + escape(p["title"]) + "</h3>")
            for row in BOOK["chapters"]:
                if row["part"] == num:
                    toc.append(
                        f'<div><a href="#ch{row["id"]:02}">{escape(row["title"])}</a></div>'
                    )
            if num == 9:
                toc.append(
                    '<h3>书后材料</h3><a href="#docs-chapters-bid-samples">练习与验收</a>　<a href="#end">后记</a>　<a href="#license">版权与许可</a>'
                )
            if num in (5, 9):
                toc.append("</section>")
        chapters = []
        for path in PDF_PAGES:
            markup = render(path, pages, printing=True)
            if path in CHAPTERS:
                part = BOOK["chapters"][CHAPTERS.index(path)]["part"]
                if part:
                    label = markup.new_tag("div", attrs={"class": "part"})
                    label.string = BOOK["parts"][part - 1]["title"]
                    markup.h1.insert_before(label)
            chapters.append(f'<section id="{target(path)[:-5]}">{markup}</section>')
        license_text = escape((ROOT / "LICENSE").read_text(encoding="utf-8").strip())
        chapters.append(
            '<section id="license"><h1>版权与许可</h1>'
            "<p>《AI 应用工程：从需求到交付》　袁梦伟 著　广州启明致远</p>"
            "<p>本项目自有书稿与源码采用 MIT 许可。复制或分发这些内容或其实质部分时，请保留版权声明和许可声明。引用资料和关联项目适用各自的许可。</p>"
            '<p><a href="https://github.com/utopian-yuan/ai-app-engineering">github.com/utopian-yuan/ai-app-engineering</a></p>'
            f"<pre>{license_text}</pre></section>"
        )
        full = Path(tmp) / "edition.html"
        full.write_text(
            '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>AI 应用工程 · 从需求到交付</title><style>'
            + (ROOT / "scripts/print.css").read_text()
            + '</style><body><div class="cover"><img src="'
            + (ROOT / "images/cover.png").as_uri()
            + '"></div>'
            + "".join(toc + chapters)
            + "</body></html>"
        )
        page.goto(full.as_uri())
        page.emulate_media(media="print")
        page.evaluate("document.fonts.ready")
        missing = page.evaluate(
            """()=>[...document.images].filter(img=>!img.naturalWidth).map(img=>img.src)"""
        )
        if missing:
            raise ValueError(missing)
        browser_pdf = Path(tmp) / "raw.pdf"
        page.pdf(
            path=str(browser_pdf), print_background=True, prefer_css_page_size=True
        )
        with fitz.open(browser_pdf) as first:
            starts = {
                key: value["page"] + 1
                for key, value in first.resolve_names().items()
                if "page" in value
            }
        page.evaluate(
            """pages=>{for (const a of document.querySelectorAll(".toc div a")) {
            const marker=document.createElement("span");
            marker.textContent=pages[a.hash.slice(1)];marker.style.float="right";
            a.prepend(marker);
        }}""",
            starts,
        )
        page.pdf(
            path=str(browser_pdf),
            print_background=True,
            prefer_css_page_size=True,
            outline=True,
            tagged=True,
        )
        browser.close()
        with fitz.open(browser_pdf) as doc:
            for key, position in doc.resolve_names().items():
                if key in starts and position["page"] + 1 != starts[key]:
                    raise ValueError(f"请核对目录页码 {key}")
            doc.set_metadata(
                {
                    "title": "AI 应用工程 · 从需求到交付",
                    "author": "袁梦伟",
                    "subject": BOOK["edition"],
                }
            )
            (ROOT / PDF).parent.mkdir(exist_ok=True)
            doc.save(ROOT / PDF, garbage=4, deflate=True)
            info = dict(
                edition=BOOK["edition"],
                file=PDF,
                pages=len(doc),
                bookmarks=len(doc.get_toc()),
                sha256=hashlib.sha256((ROOT / PDF).read_bytes()).hexdigest(),
            )
            print(info)
            (ROOT / "books/series.json").write_text(
                json.dumps([info], indent=2, ensure_ascii=False) + "\n"
            )


if __name__ == "__main__":
    main()
