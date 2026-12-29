"""检查第一版书稿、图文、PDF 书签、网站、离线包与跨项目清单。"""

import hashlib
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlsplit
import fitz
from bs4 import BeautifulSoup
from reader import ROOT, BOOK, CHAPTERS, PDF, SITE, ZIP, paths, target
from build_materials import sources


def verify_links(site):
    anchors = {}
    refs = []
    pages = [site / target(p) for p in paths()] + [site / "index.html"]
    assert len(set(pages)) == len(pages)
    for html in pages:
        soup = BeautifulSoup(html.read_text(encoding="utf-8"), "html.parser")
        ids = [n["id"] for n in soup.select("[id]")]
        assert len(ids) == len(set(ids)), html
        anchors[html] = set(ids)
        assert soup.title and soup.h1 and soup.html.get("lang") == "zh-CN"
        for figure in soup.select("article figure"):
            caption = figure.figcaption.get_text(strip=True)
            assert caption.startswith("图 ") and caption.endswith(figure.img["alt"])
            assert soup.get_text().count(caption) == 1, (html, caption)
        for node in soup.select("[href],[src]"):
            value = node.get("href", node.get("src"))
            url = urlsplit(value)
            if url.scheme in ("https", "http", "mailto"):
                continue
            assert not url.scheme and not url.netloc, (html, value)
            dest = (site / unquote(url.path)).resolve() if url.path else html
            assert dest.is_file(), (html, value)
            refs.append((html, dest, unquote(url.fragment)))
    for src, dest, slug in refs:
        if slug and dest in anchors:
            assert slug in anchors[dest], (src, dest, slug)
    print("阅读站", len(pages), "页，", len(refs), "处本地引用")
    return anchors


def main():
    subprocess.run(
        [sys.executable, "-B", "scripts/sync_catalog.py", "--check"],
        cwd=ROOT,
        check=True,
    )
    anchors = verify_links(SITE)
    data = json.loads((ROOT / "examples/manifest.json").read_text(encoding="utf-8"))
    assert len(data["lessons"]) == len(CHAPTERS) == 40 and len(data["cases"]) == 8
    assert data["edition"] == BOOK["edition"]
    assert re.fullmatch(r"[0-9a-f]{40}", data["commit"])
    for i, c in enumerate(BOOK["chapters"]):
        lesson = data["lessons"][i]
        assert c["id"] == lesson["chapter"] == i
        assert lesson["topic"] in {case["id"] for case in data["cases"]}
        f = ROOT / c["path"]
        s = f.read_text(encoding="utf-8")
        assert s.splitlines()[0] == "# " + c["title"]
        assert re.findall(r"^## (\d+\.\d+)　(.*)$", s, re.M) == [
            (h["number"], h["title"]) for h in c["sections"]
        ]
        legacy = (ROOT / "docs/chapters/bid" / f.relative_to(ROOT / "book")).read_text(
            encoding="utf-8"
        )
        for h in c["sections"]:
            key = "s" + h["number"].replace(".", "-")
            assert (
                key in anchors[SITE / target(c["path"])] and "#" + key + ")" in legacy
            ), (f, key)
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8").strip()
    assert license_text.startswith("MIT License")
    assert (
        license_text
        in BeautifulSoup(
            (SITE / "books-README.html").read_text(encoding="utf-8"), "html.parser"
        ).get_text()
    )
    meta = json.loads((ROOT / "books/series.json").read_text())[0]
    assert meta["sha256"] == hashlib.sha256((ROOT / PDF).read_bytes()).hexdigest()
    with fitz.open(ROOT / PDF) as doc:
        toc = doc.get_toc()
        assert "".join(license_text.split()) in "".join(doc[-1].get_text().split()), (
            "合订本版权页缺少许可全文"
        )
        assert meta["pages"] == len(doc) and meta["bookmarks"] == len(toc)
        actual = [x[1].split("　")[0] for x in toc if re.match(r"^\d+\.\d+　", x[1])]
        assert actual == [s["number"] for c in BOOK["chapters"] for s in c["sections"]]
        assert all(1 <= t[2] <= len(doc) for t in toc)
        chapters = [
            page
            for level, name, page in toc
            if level == 1 and re.match(r"第 \d+ 章", name)
        ]
        numbers = [
            int(line)
            for page in (doc[1], doc[2])
            for line in page.get_text().splitlines()
            if line.isdecimal() and int(line) > 3
        ]
        assert numbers == chapters and len(chapters) == 39, "纸书目录与章节书签不一致"
        for p in doc:
            if p.number:
                assert len(p.get_text().strip()) > 30, p.number + 1
            for link in p.get_links():
                assert link.get("page", 0) >= 0 and not link.get("uri", "").startswith(
                    "file:"
                ), (p.number, link)
        print("PDF", len(doc), "页，", len(toc), "个书签，", len(actual), "个小节")
    with zipfile.ZipFile(ROOT / ZIP) as z, tempfile.TemporaryDirectory() as tmp:
        assert z.testzip() is None and len(set(z.namelist())) == len(z.namelist())
        for key in z.namelist():
            assert key.startswith("AAE-01/") and ".." not in Path(key).parts
        z.extractall(tmp)
        folder = Path(tmp).resolve() / "AAE-01"
        for name in sources():
            assert (ROOT / name).read_bytes() == (folder / name).read_bytes(), (
                name + " 已变化，请重建学习包"
            )
        verify_links(folder / "site")
        subprocess.run(
            [sys.executable, "-B", "verify_materials.py"], cwd=folder, check=True
        )
    for f in (PDF, ZIP):
        assert (ROOT / f).read_bytes() == (SITE / f).read_bytes()


if __name__ == "__main__":
    main()
