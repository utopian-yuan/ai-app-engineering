"""仓库根目录运行。离线核对目录与章序、相对链接、材料原文、课件摘录和试装文件。"""

import ast
import argparse
import json
import hashlib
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


def verify_blocks(chapters, update):
    record = ROOT / "examples/stages/blocks.json"
    inventory = {}
    for f in chapters:
        blocks = re.findall(
            r"^\x60\x60\x60\w*\n.*?^\x60\x60\x60",
            f.read_text(encoding="utf-8"),
            re.S | re.M,
        )
        if blocks:
            inventory[f.relative_to(ROOT).as_posix()] = {
                "count": len(blocks),
                "sha256": hashlib.sha256("\n".join(blocks).encode()).hexdigest(),
            }
    if update:
        record.write_text(json.dumps(inventory, indent=2) + "\n", encoding="utf-8")
    else:
        baseline = json.loads(record.read_text(encoding="utf-8"))
        delta = sorted(
            k
            for k in inventory.keys() | baseline.keys()
            if baseline.get(k) != inventory.get(k)
        )
        if delta:
            raise ValueError(
                f"代码围栏发生变化，请核对差异并复跑实验，再用 --update-blocks 更新清单 {delta}"
            )
    print("核对围栏", sum(x["count"] for x in inventory.values()))


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument(
        "--update-blocks", action="store_true", help="经复验后主动更新围栏清单"
    )
    args = cli.parse_args()
    sections = 0
    chapter_paths = [BOOK / "00.md"] + sorted(BOOK.glob("part-*/[0-9][0-9].md"))
    assert len(chapter_paths) == 40
    toc = (BOOK / "目录.md").read_text().replace("](../book/", "](")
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
    verify_blocks(chapter_paths, args.update_blocks)
    pages = [
        p
        for sub in [
            "book",
            "docs",
            "project",
            "guides",
            "references",
            "books",
            "examples/lab",
        ]
        for p in (ROOT / sub).rglob("*.md")
    ] + [
        ROOT / "README.md",
        ROOT / "README.en.md",
        ROOT / "先读我.md",
        ROOT / "WRITING.md",
        ROOT / "examples/实验路线.md",
        ROOT / "CONTRIBUTING.md",
        ROOT / "examples/README.md",
        ROOT / "CHANGELOG.md",
        ROOT / "AGENTS.md",
    ]
    pages.extend((ROOT / "examples").glob("*/*.md"))
    pages = sorted(set(pages))
    links = sum(check_links(p) for p in pages)
    material = (ROOT / "docs/chapters/bid/samples.md").read_text()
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
