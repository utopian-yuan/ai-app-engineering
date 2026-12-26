"""第 17、26～29 章。只读自己生成的合成 PDF，按页保留证据。不接收外部文件。"""

from contextlib import closing
from dataclasses import dataclass, asdict
from hashlib import sha256
from io import BytesIO
import json
import sqlite3
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject


def sample(first="B", unreadable=False, unsigned=False):
    if first not in ("A", "B"):
        raise ValueError("练习只更换第一份附件")
    labels = [
        "LIST A C",
        f"BODY {first}",
        "" if unreadable else f"OTHER {first}" if unsigned else f"SIGNED {first}",
        "BODY C",
        "SIGNED C",
    ]
    writer = PdfWriter()
    for label in labels:
        page = writer.add_blank_page(width=420, height=240)
        font = DictionaryObject(
            {
                NameObject("/Type"): NameObject("/Font"),
                NameObject("/Subtype"): NameObject("/Type1"),
                NameObject("/BaseFont"): NameObject("/Helvetica"),
            }
        )
        page[NameObject("/Resources")] = DictionaryObject(
            {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})}
        )
        data = DecodedStreamObject()
        data.set_data(f"BT /F1 20 Tf 36 140 Td ({label}) Tj ET".encode())
        page[NameObject("/Contents")] = data
    out = BytesIO()
    writer.write(out)
    return out.getvalue()


def read_report(data):
    pages = [p.extract_text().strip() for p in PdfReader(BytesIO(data)).pages]
    if len(pages) != 5 or pages[0] != "LIST A C":
        raise ValueError("不支持的教学格式")
    missing = tuple(i for i, text in enumerate(pages, 1) if not text)
    if any(
        line and line not in allowed
        for line, allowed in zip(
            pages[1:],
            [
                {"BODY A", "BODY B"},
                {"OTHER A", "OTHER B", "SIGNED A", "SIGNED B"},
                {"BODY C"},
                {"SIGNED C"},
            ],
        )
    ):
        raise ValueError("版式变化，请人工复核")
    # 只认成对出现的内容页和同编号签署页。C 不得给 A 作证。
    complete = {
        name
        for name in "AC"
        for i in (1, 3)
        if pages[i : i + 2] == [f"BODY {name}", f"SIGNED {name}"]
    }
    findings = []
    if not missing:
        if pages[1:3] == ["BODY B", "SIGNED B"]:
            findings.extend(["H1-a 缺 A", "H1-b 错附 B"])
        elif pages[1] != "BODY A" or pages[2] not in {"SIGNED A", "OTHER A"}:
            findings.append("编号错配，交人工核对")
        elif "A" not in complete:
            findings.append("A 缺签署页")
    return {
        "pages": pages,
        "unread": missing,
        "points": len(complete) * 2,
        "findings": findings,
    }


@dataclass(frozen=True)
class Plan:
    digest: str
    assignee: str
    findings: tuple[str, ...]
    scope: str = "甲/构造合同/1/H-R1"
    action: str = "保留 A、C，补 A 去 B"


def propose(data, assignee="商务01"):
    """固定的只读工具循环。换成模型时仍由程序根据报告判定能否发起审批。"""
    report = read_report(data)
    if report["unread"] or len(report["findings"]) != 2:
        return None
    return Plan(sha256(data).hexdigest(), assignee, tuple(report["findings"]))


def canonical(plan):
    return json.dumps(asdict(plan), ensure_ascii=False, sort_keys=True)


def open_log(path):
    db = sqlite3.connect(path)
    db.execute(
        "CREATE TABLE IF NOT EXISTS approval(id TEXT PRIMARY KEY, plan TEXT, reviewer TEXT, active INTEGER)"
    )
    db.execute(
        "CREATE TABLE IF NOT EXISTS ticket(id TEXT PRIMARY KEY, plan TEXT NOT NULL)"
    )
    db.execute(
        "CREATE TABLE IF NOT EXISTS opinion(task TEXT, draft TEXT, finding TEXT, PRIMARY KEY(task,finding))"
    )
    return db


def approve(db, key, plan, reviewer):
    if reviewer != "审04" or plan is None:
        raise PermissionError("未取得指定审标人的确认")
    with db:
        db.execute(
            "INSERT INTO approval VALUES(?,?,?,1)", (key, canonical(plan), reviewer)
        )


def execute(db, key, source, eligible, *, disconnect=False):
    """由执行端重读审批和稿件，不接受模型提供的审批结果。eligible 为本次在岗名单。"""
    with db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute(
            "SELECT plan,active FROM approval WHERE id=?", (key,)
        ).fetchone()
        if not row or not row[1]:
            raise PermissionError("无有效审批")
        plan = json.loads(row[0])
        person = plan["assignee"]
        expected = propose(source, person)
        if person not in eligible or expected is None or canonical(expected) != row[0]:
            raise PermissionError("资格或报告变化，请重新审查")
        db.execute(
            "INSERT INTO ticket VALUES(?,?) ON CONFLICT(id) DO NOTHING", (key, row[0])
        )
        receipt = db.execute("SELECT id,plan FROM ticket WHERE id=?", (key,)).fetchone()
    if disconnect:
        raise ConnectionError("提交后回包丢失")
    return receipt


def recover(db, task, draft, *, allowed):
    if not allowed:
        raise PermissionError("当前不可接手")
    if (task, draft) not in {("T1", "S1"), ("T2", "S2")}:
        raise ValueError("任务和稿次不匹配")
    with db:
        db.execute("BEGIN IMMEDIATE")
        rows = db.execute(
            "SELECT finding FROM opinion WHERE task=? AND draft=? ORDER BY finding",
            (task, draft),
        ).fetchall()
        if rows:
            return [r[0] for r in rows]
        findings = ["附件待核"]
        if draft == "S1":
            findings.append("第 6 页正文冲突")
        db.executemany(
            "INSERT INTO opinion VALUES(?,?,?)", [(task, draft, f) for f in findings]
        )
        return sorted(findings)


if __name__ == "__main__":
    for data in (
        sample(),
        sample("A"),
        sample("A", unsigned=True),
        sample("A", unreadable=True),
    ):
        print(read_report(data))
    with closing(open_log(":memory:")) as db:
        print("审批前只生成提案", propose(sample()))
        print("T1 首查", recover(db, "T1", "S1", allowed=True))
        print("T1 再查", recover(db, "T1", "S1", allowed=True))
