"""将第 6～13 章指定代码块还原到新目录。构建时不运行用户代码。"""

import argparse
from pathlib import Path
import re
from textwrap import indent

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "examples/bid-study"
BOOK = ROOT / "docs/chapters/bid"


def fragments(n):
    source = next(BOOK.glob(f"part-*/{n:02d}.md")).read_text(encoding="utf-8")
    blocks = re.findall(
        rf"^<!-- lab {n}\.(\d+) -->\n\x60{{3}}\w+\n(.*?)^\x60{{3}}$",
        source,
        flags=re.S | re.M,
    )
    assert len(blocks) == source.count("<!-- lab ") > 0
    return {int(k): b for k, b in blocks}


def stage(chapter, target):
    target.mkdir(parents=True, exist_ok=False)

    def write(path, content):
        dest = target / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content.rstrip() + "\n", encoding="utf-8")

    for filename in ("requirements.lock", "web/package-lock.json", "web/package.json"):
        write(filename, (APP / filename).read_text(encoding="utf-8"))
    b = fragments(6)
    for path, i in {
        "web/index.html": 3,
        "web/tsconfig.json": 4,
        "web/vite.config.mjs": 5,
        "web/src/fixtures.ts": 6,
        "web/src/main.tsx": 8,
        "api/settings.py": 10,
        "web/src/fixtures.test.ts": 11,
        "tests/test_health.py": 12,
    }.items():
        write(path, b[i])
    write("api/__init__.py", "")
    main = "import os\nfrom .settings import check\n" + b[2].replace(
        "app = FastAPI()", "check(os.environ)\napp = FastAPI()"
    )
    app = b[7]
    if chapter >= 7:
        b = fragments(7)
        write("web/src/scope.ts", b[1])
        write("web/src/scope.test.ts", b[5])
        app = 'import { other, viewOf, type Scope } from "./scope"\n' + app.replace(
            "  const [message", indent(b[2], "  ") + "  const [message"
        ).replace(
            '    <p>本轮材料　{missing.pages.join("、")}</p>',
            indent(b[3].rstrip(), "    "),
        )
    if chapter >= 8:
        b = fragments(8)
        app = 'import { Review } from "./Review"\n' + app.replace(
            "  </main>", "    {active === missing && <Review />}\n  </main>"
        )
        write("web/src/model.ts", b[1] + b[2] + b[4])
        write("web/src/model.test.ts", b[6])
        review = 'import { decide, type Draft } from "./model"\n' + b[3] + b[5]
    if chapter >= 9:
        b = fragments(9)
        main = "from .reviews import install\n" + main.replace(
            "app = FastAPI()", "app = FastAPI()\ninstall(app)"
        )
        write("api/reviews.py", b[3] + b[4] + b[5])
        write("web/src/api.ts", b[6])
        write("web/src/PausePanel.tsx", b[7])
        write("tests/test_reviews.py", b[10])
        i, j = (
            review.index("    <form"),
            review.index("  </section>", review.index("    <form")),
        )
        review = (
            'import { PausePanel } from "./PausePanel"\n'
            + review[:i]
            + b[8].replace(
                "{/* 把原表单、上次确认状态和本页暂记提示放在这里 */}", review[i:j]
            )
            + review[j:]
        )
    write("api/main.py", main)
    write("web/src/App.tsx", app)
    if chapter >= 8:
        write("web/src/Review.tsx", review)
    if chapter >= 10:
        b = fragments(10)
        for name, i in {
            "01-schema": 1,
            "02-missing": 2,
            "03-decisions": 7,
            "04-complete": 5,
            "visible": 6,
            "reminder": 13,
        }.items():
            write(f"infra/{name}.sql", b[i])
        # 只允许连接显式指定、本机回环上的 bid_test。补页留给第二个进程。
        preamble = 'import os\nfrom sqlalchemy.engine import make_url\nurl=make_url(os.environ["DATABASE_URL"])\nif url.host != "127.0.0.1" or url.database != "bid_test" or url.query or url.drivername!="postgresql+psycopg":\n    raise RuntimeError("仅限回环 bid_test 库")\n'
        intro = (
            preamble
            + b[8].replace('"postgresql+psycopg://127.0.0.1:5432/bid_test"', "url")
            + b[9]
        )
        write("pause.py", intro + b[10])
        write("resume.py", intro + b[10].split("try:")[0] + b[12] + b[14])
    if chapter >= 11:
        write("call_demo.py", fragments(11)[0])
    if chapter >= 12:
        write("check_notice.py", "\n".join(fragments(12).values()))
    if chapter >= 13:
        b = fragments(13)
        write("trial.py", b[0] + b[2] + b[4])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chapter", type=int, choices=range(6, 14))
    parser.add_argument("directory", type=Path, help="新目录，不会覆盖已有版本")
    args = parser.parse_args()
    stage(args.chapter, args.directory)
