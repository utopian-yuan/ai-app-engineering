"""更新三份读者索引、八个产品对照入口和首页目录。--check 仅比较。"""

import argparse
import posixpath
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
book = json.loads((ROOT / "book/manifest.json").read_text(encoding="utf-8"))
labs = json.loads((ROOT / "examples/manifest.json").read_text(encoding="utf-8"))
cases = {k["id"]: k for k in labs["cases"]}


def generate():
    toc = [
        "# AI 应用工程　从需求到交付",
        "[封面与下载](../README.md) · [前言](00-前言.md) · [如何使用本书](00-如何使用本书.md) · [实验路线](../examples/实验路线.md) · [项目对照](../project/chapter-map.md)",
        "第一版 · 序章及九篇 39 章，313 节。点击章名顺读，展开小节按问题查找。第二版尚在[修订设计](../docs/planning/README.md)阶段。",
    ]
    lab = [
        "# 逐章实验路线",
        "[领取起点](lab/README.md) · [运行教学工程](bid-study/README.md) · [阶段手册](bid-study/STAGES.md) · [独立实验](bid-study/LABS.md)",
        "在书仓根目录用已装好教学依赖的 Python 操作。先做任务并写下自己的判断，再打开参考。复算只检查指定样本，不能替你验收自己的界面、部署或毕业项目。",
    ]
    maps = [
        "# 按章对照三个视角",
        "[项目总览](README.md) · [三书对读](cross-book.md) · [版本边界](version-map.md) · [核对记录](verification/README.md)",
        "按照第一版章号查找。原理与本体章号是建议对读的位置，按本章涉及的业务问题选择。产品入口固定在 dev5 的同一次提交。相似主题不表示代码相同。",
    ]
    short = []
    for part in [
        {"id": 0, "title": "序章", "goal": "用一张缺页公告决定小林今天先做什么。"}
    ] + book["parts"]:
        rows = [x for x in book["chapters"] if x["part"] == part["id"]]
        title = part["title"]
        for out in (toc, lab, maps):
            out.extend(["## " + title, part["goal"]])
        short.extend(["<details>", f"<summary>{title}</summary>", ""])
        for row in rows:
            n = row["id"]
            link = f"[{row['title']}](../{row['path']})"
            key = f"ch{n:02}"
            lesson = labs["lessons"][n]
            case = cases[lesson["topic"]]
            short.append("- " + link.replace("](../", "]("))
            sec = [
                f"- [{r['number']}　{r['title']}](../{row['path']}#s{r['number'].replace('.', '-')})"
                for r in row["sections"]
            ]
            # 以旧标题本身生成链接，让 GitHub 继续按原规则生成小节锚点。
            old = "docs/chapters/bid/" + row["path"].removeprefix("book/")
            relative = posixpath.relpath("book", posixpath.dirname(old))
            canonical = posixpath.relpath(row["path"], posixpath.dirname(old))
            legacy = [
                "# " + row["title"],
                f"**[进入本章正文]({canonical})** · [全书目录]({relative}/目录.md)",
                "这里保留第一版的旧链接。请从下列小节继续阅读。",
                *(
                    f"## [{s['number']}　{s['title']}]({canonical}#s{s['number'].replace('.', '-')})"
                    for s in row["sections"]
                ),
            ]
            yield ROOT / old, "\n\n".join(legacy) + "\n"
            toc.extend(
                [
                    f"### {link} · [动手](../examples/实验路线.md#{key})",
                    f"<details>\n<summary>{len(sec)} 节 · {lesson['deliverable']}</summary>\n\n"
                    + "\n".join(sec)
                    + "\n\n</details>",
                ]
            )
            heading = f'<a id="{key}"></a>\n\n### {link}'
            method = (
                "从上一步装配到本章完成态" if 6 <= n <= 13 else "动手交卷并对照样例"
            )
            if n == 10:
                method = "装配脚本后独立做 PostgreSQL 实验"
            if n == 14:
                method = "先核对配置，再做容器演练"
            lab.extend(
                [
                    heading,
                    lesson["task"] + "。交付一份" + lesson["deliverable"] + "。",
                    f"{method} · [项目对照](../project/chapter-map.md#{key})",
                    f"<details>\n<summary>交卷后核对</summary>\n\n{lesson['expected']}。复算随书基线用 \x60python lab.py verify {n}\x60，范围见[实验说明](lab/README.md)。\n\n</details>",
                ]
            )
            base = f"{labs['product']}/blob/{labs['commit']}/"
            maps.extend(
                [
                    heading,
                    f"**{case['name']}**　{lesson['task']}。对照产品的{case['note']}，记录两边的输入、权限和可见结果有何差别。",
                    f"[Agent 工程第 {lesson['ai']} 章]({labs['reading']['ai'][str(lesson['ai'])]}) · [本体工程第 {lesson['ontology']} 章]({labs['reading']['ontology'][str(lesson['ontology'])]}) · [产品入口]({base}{case['source']}) · [核对依据]({base}{case['check']}) · [本章练习](../examples/实验路线.md#{key})",
                ]
            )
        short.extend(["", "</details>", ""])
    toc.extend(
        [
            "## 附录与后记",
            "[共用材料](../docs/chapters/bid/samples.md) · [术语与编号](../docs/guide/cases.md) · [验收卡](../docs/guide/acceptance.md) · [协作复盘](../docs/guide/pairing.md) · [交付单](../docs/guide/handover.md) · [选学](../docs/extensions.md) · [后记](99-后记.md)",
        ]
    )
    for name, arr in (
        ("book/目录.md", toc),
        ("examples/实验路线.md", lab),
        ("project/chapter-map.md", maps),
    ):
        yield ROOT / name, "\n\n".join(arr) + "\n"
    for name in ["README.md", "README.en.md"]:
        path = ROOT / name
        start = "<!-- contents -->"
        end = "<!-- /contents -->"
        before, after = path.read_text(encoding="utf-8").split(start)
        yield (
            path,
            before
            + start
            + "\n\n"
            + "\n".join(short)
            + "\n"
            + end
            + after.split(end)[1],
        )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    for dest, content in generate():
        if args.check:
            if dest.read_text(encoding="utf-8") != content:
                raise SystemExit("请同步 " + str(dest))
        else:
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.write_text(content, encoding="utf-8")
