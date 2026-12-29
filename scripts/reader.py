"""阅读站和纸书共用同一组 Markdown、图源、标题与锚点。"""

import hashlib
import json
import os
from html import escape
from pathlib import Path
from urllib.parse import unquote, urlsplit
from bs4 import BeautifulSoup
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
BOOK = json.loads((ROOT / "book/manifest.json").read_text(encoding="utf-8"))
CHAPTERS = [row["path"] for row in BOOK["chapters"]]
READ = ["book/00-前言.md", "book/00-如何使用本书.md", *CHAPTERS, "book/99-后记.md"]
APPENDIX = [
    "docs/chapters/bid/samples.md",
    "docs/guide/cases.md",
    "docs/guide/acceptance.md",
    "docs/guide/pairing.md",
    "docs/guide/handover.md",
    "docs/extensions.md",
]
PDF_PAGES = READ[:-1] + APPENDIX + READ[-1:]
GIT = "https://github.com/utopian-yuan/ai-app-engineering"
ONLINE = "https://utopian-yuan.github.io/ai-app-engineering/"
PDF = "books/ai-app-engineering.pdf"
ZIP = "books/AAE-01.zip"
DIAGRAMS = json.loads((ROOT / "book/assets/diagrams.json").read_text())
parser = MarkdownIt("commonmark", {"html": True}).enable(["table", "strikethrough"])


def paths():
    pages = [
        "book/目录.md",
        *READ,
        *APPENDIX,
        "docs/README.md",
        "docs/guide/verification.md",
        "examples/实验路线.md",
        "examples/lab/README.md",
        "books/README.md",
        "references/README.md",
        "docs/planning/README.md",
    ]
    for folder in ("project", "guides", "examples/bid-study"):
        pages.extend(
            str(f.relative_to(ROOT))
            for f in sorted(
                (ROOT / folder).rglob("*.md")
                if folder != "examples/bid-study"
                else (ROOT / folder).glob("*.md")
            )
        )
    return pages


def target(path):
    if path in CHAPTERS:
        return f"ch{CHAPTERS.index(path):02}.html"
    if path in READ:
        return {READ[0]: "preface", READ[1]: "start", READ[-1]: "end"}[path] + ".html"
    if path == "book/目录.md":
        return "contents.html"
    return path[:-3].replace("/", "-") + ".html"


def render(path, pages, printing=False):
    soup = BeautifulSoup(
        parser.render((ROOT / path).read_text(encoding="utf-8")), "html.parser"
    )
    prefix = target(path)[:-5]
    if printing:
        if path in CHAPTERS:
            first = soup.find("p")
            if first and "全书目录" in first.get_text():
                first.decompose()
            last = soup.find_all("p")[-1]
            if "验收追踪" in last.get_text():
                last.decompose()
        for det in soup.find_all("details"):
            det.unwrap()
        for h in soup.find_all("summary"):
            h.name = "h3"
        for tag in soup.select("[id]"):
            tag["id"] = prefix + "-" + tag["id"]
    for h in list(soup.find_all("h2")):
        anchor = h.find_previous_sibling()
        if (
            anchor
            and anchor.name == "p"
            and not anchor.get_text(strip=True)
            and anchor.find("a", id=True)
        ):
            h["id"] = anchor.a["id"]
            anchor.decompose()
    for i, block in enumerate(soup.select("code.language-mermaid"), 1):
        fname = Path(path).stem + f"-{i}.png"
        if (
            hashlib.sha256(block.get_text().strip().encode()).hexdigest()
            != DIAGRAMS[fname]
        ):
            raise ValueError("请重新渲染 " + fname)
        image = soup.new_tag("img")
        caption = block.parent.find_previous_sibling()
        label = f"图 {int(Path(path).stem)}-{i}　"
        if (
            not caption
            or caption.name != "p"
            or not caption.get_text().startswith(label)
        ):
            raise ValueError(f"{path} 缺少紧邻图源的图题 {label}")
        title = caption.get_text(strip=True)
        caption.decompose()
        image["alt"] = title.removeprefix(label)
        image["src"] = os.path.relpath(
            ROOT / "book/assets" / fname, (ROOT / path).parent
        )
        fig = soup.new_tag("figure")
        fig.append(image)
        cap = soup.new_tag("figcaption")
        cap.string = title
        fig.append(cap)
        block.parent.replace_with(fig)
    for node in soup.select("a[href],img[src]"):
        attr = "src" if node.name == "img" else "href"
        url = urlsplit(node[attr])
        if url.scheme or url.netloc:
            continue
        dest = (
            os.path.normpath(os.path.join(os.path.dirname(path), unquote(url.path)))
            if url.path
            else path
        )
        if (ROOT / dest).is_dir() and (ROOT / dest / "README.md").is_file():
            dest += "/README.md"
        frag = unquote(url.fragment)
        tail = "#" + frag if frag else ""
        if node.name == "img":
            if not (ROOT / dest).is_file():
                raise ValueError(dest)
            node[attr] = (ROOT / dest).as_uri() if printing else dest
        elif printing and dest in PDF_PAGES:
            node[attr] = "#" + target(dest)[:-5] + ("-" + frag if frag else "")
        elif dest in pages:
            node[attr] = (ONLINE if printing else "") + target(dest) + tail
        elif dest == "README.md":
            node[attr] = ONLINE if printing else "index.html"
        elif dest in (ZIP, PDF) or dest.startswith("docs/images/bid/"):
            node[attr] = (ONLINE if printing else "") + dest + tail
        else:
            node[attr] = (
                GIT
                + ("/tree/main/" if (ROOT / dest).is_dir() else "/blob/main/")
                + dest
                + tail
            )
    if path == "books/README.md":
        license_text = soup.new_tag("pre")
        license_text.string = (ROOT / "LICENSE").read_text(encoding="utf-8").strip()
        soup.append(license_text)
    for table in soup.find_all("table"):
        table.wrap(soup.new_tag("div", attrs={"class": "grid"}))
    if not soup.h1:
        raise ValueError("缺少标题 " + path)
    return soup


def nav(data):
    return "".join(
        f'<a href="{target(r["path"])}">{escape(r["title"])}</a>' for r in data
    )
