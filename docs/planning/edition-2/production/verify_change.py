"""核对学校包 1 的更正。独立临时库，不启动服务，不接触产品或真实模型。"""

import os
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from zipfile import ZipFile

from fastapi.testclient import TestClient
from sqlalchemy import create_engine

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]

# 对应图中四列。D 是路径中的决定简称，rev 是接口实际返回的修订号。
ROWS = [
    ("01", "接收更正", "M1", "D0", "A1", "1", "12 日 17 时"),
    ("02", "核实改期", "M1", "D1", "B1", "2", "暂停"),
    ("03", "收到补页", "M2", "D1", "B1", "2", "暂停"),
    ("04", "核准日期", "M2", "D2", "B2", "3", "18 日 17 时"),
]
DEADLINES = {
    "12 日 17 时": "2026-06-12T17:00:00+08:00",
    "暂停": None,
    "18 日 17 时": "2026-06-18T17:00:00+08:00",
}


def same(label, actual, expected):
    if actual != expected:
        raise AssertionError(f"{label}，实见 {actual!r}，预期 {expected!r}")


def compare_word(quote):
    # 只读随本次校样提供的本地评审稿。Word 可能把同一句分成多段文字。
    doc = HERE / "04-AI应用工程-第二版全书制作规范与联校样例-评审稿.docx"
    if not doc.exists():
        print("未找到同目录的 Word 评审稿，本次跳过 Word 核对")
        return
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}

    def content(element):
        return "".join(t.text or "" for t in element.findall(".//w:t", ns))

    with ZipFile(doc) as z:
        tree = ElementTree.fromstring(z.read("word/document.xml"))
        image = (ROOT / "docs/images/bid/decision.png").read_bytes()
        same(
            "内嵌原图",
            any(
                z.read(key) == image
                for key in z.namelist()
                if key.startswith("word/media/")
            ),
            True,
        )
    rows = [
        tuple(content(cell) for cell in tr.findall("w:tc", ns))
        for tr in tree.findall(".//w:tr", ns)
    ]
    for row in ROWS:
        same("Word 校样行 " + row[0], rows.count(row), 1)
    same(
        "Word 第三步",
        quote in content(tree) and "补页后，提醒仍然暂停。" in content(tree),
        True,
    )
    print("Word 校样原句、四行状态和内嵌原图一致")


def compare_materials(domain):
    pages = (ROOT / "docs/chapters/bid/samples.md").read_text(encoding="utf-8")
    for key, text in domain.PAGES.items():
        same(
            key, any(key in line and text in line for line in pages.splitlines()), True
        )
    case = (HERE / "07-rehearsal.md").read_text(encoding="utf-8")
    for row in ROWS:
        same(
            "校样行 " + row[0],
            case.splitlines().count("| " + " | ".join(row) + " |"),
            1,
        )
    same("校样第三步", "补页后，提醒仍然暂停。" in case, True)
    same("补页原句", domain.PAGES["B2"] in case, True)
    compare_word(domain.PAGES["B2"])
    cards = (ROOT / "docs/guide/acceptance.md").read_text(encoding="utf-8").splitlines()
    for code, statement in [
        ("AC03", "D1 暂停"),
        ("AC04", "先保持暂停，拒绝 19 日，确认 18 日才启用"),
    ]:
        same(
            "验收卡 " + code,
            any(
                line.startswith("| " + code + " |") and statement in line
                for line in cards
            ),
            True,
        )
    for name in ("decision", "decision-dark", "decision-full"):
        html = (ROOT / "docs/images/bid" / (name + ".html")).read_text(encoding="utf-8")
        texts = re.findall(r"<text\b[^>]*>([^<]*)</text>", html)
        same(name + " 标签总数", len(texts), 24)
        same(name + " 行名", texts[:3], ["手上材料", "最近决定", "站内提醒"])
        same(
            name + " 图注",
            texts[-1],
            "M 表示材料快照，D 表示截止时间决定。第 3 步只改变了 M。",
        )
        for i, (idx, title, material, decision, _, _, reminder) in enumerate(ROWS):
            n, t, m, d, r = texts[3 + i * 5 : 8 + i * 5]
            same(
                name + " 列 " + idx,
                [n, t, m.split()[0], d.split()[0]],
                [idx, title, material, decision],
            )
            same(
                name + " 材料 " + idx,
                m.split(maxsplit=1)[1],
                ["缺 B2", "仍缺 B2", "已收到 B2", "已收到 B2"][i],
            )
            same(
                name + " 决定 " + idx,
                d.split(maxsplit=1)[1],
                ["沿用原决定", "确认已改期", "没有新决定", "采纳新时间"][i],
            )
            expected = {1: "暂停，等待补页", 2: "仍然暂停"}.get(i, "6 月 " + reminder)
            same(name + " 提醒 " + idx, r, expected)
    print("纸页原句、校样四行、第三步措辞与三份 HTML 图源的关键字段一致")


def call(response, status=200, error=None):
    same(response.request.url.path, response.status_code, status)
    body = response.json()
    if error:
        same("拒绝原因", body["detail"]["code"], error)
    return body


def exercise(client, domain, early=False):
    project = call(client.post("/api/projects"), 201)["project"]
    base = f"/api/projects/{project}/lots/1"
    target = base + "/requirements/R2/decisions"

    def add(key):
        data = dict(request_id=key, page=key, body=domain.PAGES[key])
        call(client.post(base + "/pages", json=data), 201)

    def read():
        return call(client.get(base))

    def post(cmd, status, error=None):
        return call(client.post(target, json=cmd), status, error)

    def check(row):
        idx, _, material, _, source, rev, reminder = row
        view = read()
        same(
            "状态 " + idx,
            (
                view["material"],
                view["decisions"]["R2"]["source"],
                view["revision"],
                view["deadline"],
            ),
            (material, source, int(rev), DEADLINES[reminder]),
        )
        decisions = [
            e for e in view["history"] if e["kind"] == "decision" and e["item"] == "R2"
        ]
        same("R2 决定笔数 " + idx, len(decisions), int(rev))
        same("R2 最后决定 " + idx, view["decisions"]["R2"], decisions[-1])
        same(
            "可见页 " + idx,
            sorted(view["pages"]),
            ["A1", "A2", "B1"] + (["B2"] if material == "M2" else []),
        )

    pause = dict(
        request_id="pause-01",
        source_project=project,
        material="M1",
        base_revision=1,
        action="pause",
        source="B1",
        deadline=None,
        reason="核实改期",
    )
    adopt = dict(
        request_id="adopt-02",
        source_project=project,
        material="M2",
        base_revision=2,
        action="adopt",
        source="B2",
        deadline=DEADLINES["18 日 17 时"],
        reason="已核 B2",
    )
    add("B1")
    check(ROWS[0])
    if early:
        add("B2")
        before = read()
        post(pause, 409, "STALE_MATERIAL")
        same("拒绝过时暂停后历史", read(), before)
        post(adopt | dict(base_revision=1), 201)
        check(("提前补页", "直接核准", "M2", "D2", "B2", "2", "18 日 17 时"))
        print("换序通过，旧 M1 被拒，直接核准后的修订号为 2")
        return

    receipt = post(pause, 201)
    same("原样重送", post(pause, 200), receipt)
    post(pause | dict(reason="理由已变"), 409, "REQUEST_REUSED")
    check(ROWS[1])
    add("B2")
    check(ROWS[2])
    before = read()
    post(
        adopt | dict(request_id="bad-19", deadline="2026-06-19T17:00:00+08:00"),
        409,
        "CHECK_SOURCE",
    )
    same("拒绝 19 日后历史", read(), before)
    post(adopt, 201)
    check(ROWS[3])
    same("新决定之后查旧号", call(client.get(target + "/by-request/pause-01")), receipt)
    same("新决定之后重送原命令", post(pause, 200), receipt)
    check(ROWS[3])
    print("AC03、AC04 通过，原号可查可重送，改载荷与 19 日被拒，当前修订号仍为 3")


def main():
    os.environ.update(STORE="sqlite", APP_ENV="test")
    sys.path.insert(0, str(ROOT / "examples/bid-study"))
    from api import domain, store
    from api.main import create_app

    compare_materials(domain)
    with TemporaryDirectory() as tmp:
        engine = create_engine("sqlite:///" + str(Path(tmp) / "case.db"))
        try:
            store.metadata.create_all(engine)
            with TestClient(create_app(engine)) as test:
                exercise(test, domain)
                exercise(test, domain, early=True)
        finally:
            engine.dispose()


if __name__ == "__main__":
    main()
