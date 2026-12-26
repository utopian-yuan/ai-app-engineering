"""仓库根目录运行。离线核对目录与章序、相对链接、材料原文、课件摘录和试装文件。"""

import ast
import re
from urllib.parse import unquote, urlsplit
from stage import APP, BOOK, ROOT, fragments


def check_links(page):
    body = page.read_text(encoding="utf-8")
    assert len(re.findall(r"^\x60{3}", body, re.M)) % 2 == 0, page
    plain = re.sub(r"^\x60{3}.*?^\x60{3}$", "", body, flags=re.M | re.S)
    plain = re.sub(r"`[^`\n]+`", "inline", plain)
    refs = re.findall(r"\[[^\]\n]*\]\(([^)\n]+)\)", plain)
    refs += re.findall(r'<img\s+src="([^"]+)"', plain)
    for url in refs:
        dest = urlsplit(url)
        if dest.scheme in ("http", "https", "mailto"):
            continue
        assert not dest.scheme and not dest.netloc and not dest.path.startswith("/"), (
            page,
            url,
        )
        path = (page.parent / unquote(dest.path)).resolve() if dest.path else page
        assert path.is_relative_to(ROOT) and path.exists(), (page, url)
        if dest.fragment and path.suffix == ".md":
            content = path.read_text(encoding="utf-8")
            slug = unquote(dest.fragment)
            headings = re.findall(r"^#+ (.*)$", content, re.M)
            assert f'id="{slug}"' in content or slug in {
                re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings
            }, (page, url)
    return len(refs)


def main():
    sections = 0
    chapter_paths = [BOOK / "00.md"] + sorted(BOOK.glob("part-*/[0-9][0-9].md"))
    assert len(chapter_paths) == 40
    toc = (BOOK / "README.md").read_text()
    parts = (5, 10, 14, 20, 25, 29, 33, 37, 39)
    for n, p in enumerate(chapter_paths):
        body = p.read_text()
        title = body.splitlines()[0]
        assert title.startswith(f"# 第 {n} 章　" if n else "# 序章　"), p
        if n:
            part = next(i for i, last in enumerate(parts, 1) if n <= last)
            assert p.relative_to(BOOK).as_posix() == f"part-{part:02d}/{n:02d}.md"
            assert toc.count(f"[{title[2:]}]({p.relative_to(BOOK).as_posix()})") == 1, p
        ids = re.findall(r"^## (\d+\.\d+)　", body, re.M)
        assert ids and ids == [f"{n}.{i}" for i in range(1, len(ids) + 1)], p
        sections += len(ids)
        assert (
            "[全书目录]" in body and "[验收追踪]" in body and "[术语与编号]" in body
        ), p
        for adj in (n - 1, n + 1):
            if 0 <= adj < len(chapter_paths):
                assert chapter_paths[adj] in {
                    (p.parent / link).resolve()
                    for link in re.findall(r"\]\(([^)\n]+\.md)\)", body)
                }, (n, adj)
    assert sections == 313, sections
    pages = list((ROOT / "docs").rglob("*.md")) + [
        ROOT / "README.md",
        ROOT / "CONTRIBUTING.md",
    ]
    pages.extend((ROOT / "examples").glob("*/*.md"))
    links = sum(check_links(p) for p in pages)
    material = (BOOK / "samples.md").read_text()
    ast_domain = ast.parse((APP / "api/domain.py").read_text())
    literals = next(
        ast.literal_eval(x.value)
        for x in ast_domain.body
        if isinstance(x, ast.Assign) and getattr(x.targets[0], "id", "") == "PAGES"
    )
    assert set(literals) == {"A1", "A2", "B1", "B2"}
    for key, quote in literals.items():
        assert quote in material and quote in fragments(12)[0], key
        if key.startswith("B"):
            assert quote in (APP / "web/src/model.ts").read_text(), key
    for i in range(1, 8):
        key = f"AC{i:02d}"
        assert (
            key in chapter_paths[2].read_text()
            and key in (ROOT / "docs/guide/acceptance.md").read_text()
        )
        assert f"def test_{key.lower()}_" in (APP / "tests/test_review.py").read_text()
    for i, name in (
        (1, "infra/web.Dockerfile"),
        (2, "infra/api.Dockerfile"),
        (4, "compose.yaml"),
        (10, "infra/default.conf"),
    ):
        assert fragments(14)[i].strip() == (APP / name).read_text().strip(), name
    print(
        f"序章 + 9 篇 39 章，{sections} 节，{len(pages)} 份 Markdown，{links} 处链接及图片引用。已核对本地目标、四页原文、七项用例和第 14 章配置。"
    )


if __name__ == "__main__":
    main()
