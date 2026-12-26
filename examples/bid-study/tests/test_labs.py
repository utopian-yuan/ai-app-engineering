from contextlib import closing
from dataclasses import replace
from decimal import Decimal
from io import BytesIO
import pytest
from openpyxl import load_workbook
from docx import Document

from labs.evidence import PAPERS, RIGHTS, SCOPE, candidates, census, answer
from labs.files import ROWS, export, inspect, quote, score
from labs.review import (
    sample,
    read_report,
    open_log,
    propose,
    approve,
    execute,
    recover,
)
from labs.handoff import (
    impact,
    charge,
    team,
    metrics,
    affected,
    old_and_new,
    can_use,
    CALLS,
    QUESTIONS,
    EVENTS,
)


def test_no_cross_scope_or_late_revocation():
    assert candidates(PAPERS, RIGHTS, ("甲", "构造合同", 2), 600) == []
    assert candidates(PAPERS, RIGHTS, SCOPE, 720) == []
    cut = {"B": RIGHTS["B"], "C": RIGHTS["C"]}
    assert candidates(PAPERS, cut, SCOPE, 600) == ["B", "C"]
    turns = iter([(RIGHTS, 600), (cut, 605)])
    with pytest.raises(PermissionError):
        answer(PAPERS, lambda: next(turns), SCOPE, dict)
    assert answer(PAPERS, lambda: (cut, 605), SCOPE, dict)[-1].startswith("仅列")


def test_ranking_is_not_census():
    assert candidates(PAPERS, RIGHTS, SCOPE, 600) == ["B", "A"]
    assert census(PAPERS, RIGHTS, SCOPE, 600)["可用"] == ["A", "C"]
    assert census(
        PAPERS | {"A": replace(PAPERS["A"], signed=None)}, RIGHTS, SCOPE, 600
    )["待核"] == ["A"]
    assert answer(PAPERS, lambda: (RIGHTS, 600), SCOPE, dict)[-1] == "更正后可用 2 份"
    with pytest.raises(ValueError):
        answer(
            PAPERS, lambda: (RIGHTS, 600), SCOPE, lambda evidence: {"A": evidence["A"]}
        )


def test_office_roundtrip():
    doc, sheet = export()
    assert inspect(doc, sheet) == (Decimal("10000.01"), [])
    workbook = load_workbook(BytesIO(sheet))
    workbook.active["F8"] = "=ROUND(SUMPRODUCT(D5:D7,E5:E7),2)"
    changed = BytesIO()
    workbook.save(changed)
    letter = Document(BytesIO(doc))
    letter.paragraphs[1].text = "仅现场，不交视频"
    returned = BytesIO()
    letter.save(returned)
    assert inspect(returned.getvalue(), changed.getvalue())[1] == [
        "锁定的响应段落变动",
        "汇总范围或算法变化",
    ]
    with pytest.raises(ValueError):
        quote([ROWS[0], ROWS[0], ROWS[2]])
    assert sum(Decimal(p) * n for _, _, n, p in ROWS) == Decimal("10000.000")


def test_signed_vs_permitted():
    assert score("AC", "AC", "AC", "C") == (4, 2)
    assert score("AC", "BC", "BC", "") == (2, 0)
    assert score("AAC", "AC", "C", "AC") == (2, 2)


def test_pdf_findings():
    wrong, correct, no_stamp, unknown = [
        read_report(d)
        for d in (
            sample(),
            sample("A"),
            sample("A", unsigned=True),
            sample("A", unreadable=True),
        )
    ]
    assert [x["points"] for x in (wrong, correct, no_stamp)] == [2, 4, 2]
    assert len(wrong["findings"]) == 2
    assert no_stamp["findings"] == ["A 缺签署页"]
    assert unknown["unread"] == (3,) and not unknown["findings"]
    assert propose(sample("A", unreadable=True)) is None


def test_approval_and_recovery(tmp_path):
    path = tmp_path / "log.sqlite"
    source = sample()
    people = {"商务01"}
    with closing(open_log(path)) as db:
        with pytest.raises(PermissionError):
            execute(db, "P1", source, people)
        approve(db, "P1", propose(source), "审04")
        with pytest.raises(PermissionError):
            execute(db, "P1", sample("A"), people)
        with pytest.raises(PermissionError):
            execute(db, "P1", source, set())
        assert not db.execute("select * from ticket").fetchall()
        with pytest.raises(ConnectionError):
            execute(db, "P1", source, people, disconnect=True)
        assert len(recover(db, "T1", "S1", allowed=True)) == 2
    with closing(open_log(path)) as db:
        receipt = execute(db, "P1", source, people)
        assert receipt == execute(db, "P1", source, people)
        assert db.execute("select count(*) from ticket").fetchone() == (1,)
        with pytest.raises(PermissionError):
            recover(db, "T1", "S1", allowed=False)
        assert recover(db, "T2", "S2", allowed=True) == ["附件待核"]
        assert len(recover(db, "T1", "S1", allowed=True)) == 2
        assert db.execute("select count(*) from opinion").fetchone() == (3,)


def test_impact():
    assert impact(("甲", "P", 1), 2, "G7") == (["R1"], ["L1", "L2"], ["L3"])
    assert impact(("甲", "Q", 1), 2, "G7") == ([], [], [])


def test_metrics():
    r = metrics(range(10), [*range(8), 7, 10, 11, 12, 13])
    assert r["召回"] == 0.8 and r["精确"] == pytest.approx(2 / 3)
    assert metrics([], [])["召回"] is None and r["漏报"] == [8, 9]


def test_usage():
    assert sum(CALLS[e][1] + 2 * CALLS[e][2] for e in EVENTS) == 34
    assert charge("甲", CALLS) == 26
    rows = [("C1", 1, 3), ("C2", 2, 3), ("C3", 2, 1), ("C4", 3, 1)]
    assert team(rows) == (7, [])
    assert team(rows + [("C5", None, 1)]) == (7, ["C5"])
    assert team(rows + [("C5", 4, 1)]) == (8, [])


def test_clarification():
    assert affected(QUESTIONS, 1, "格式") == ["Q1", "Q2"]
    assert affected(QUESTIONS, 2, "格式") == ["Q3"]
    assert affected(QUESTIONS, 1, "编码") == ["Q4"]


def test_restore_requires_fresh_revocations():
    snapshot = old_and_new()
    assert not can_use(snapshot, {}, "N1", "V1", 1, 615)
    now = {"同步完成": True, "N1": 630}
    assert not can_use(snapshot, now, "N1", "V1", 1, 599)
    assert can_use(snapshot, now, "N1", "V1", 1, 600)
    assert not can_use(snapshot, now, "N1", "V1", 1, 630)
    assert can_use(snapshot, now, "N2", "V2", 1, 659)
    assert not can_use(snapshot, now, "N2", "V2", 1, 660)
    assert not can_use(snapshot, now, "N2", "V2", 1, 610, action="export")
    assert not can_use(snapshot, now, "N2", "V2", 1, 610, role="观察员")
    assert can_use(snapshot, now, "G01", "V1", 2, 660)
    assert not can_use(snapshot, now, "G01", "V1", 1, 660)
    assert not can_use(snapshot, now, "G02", "V1", 1, 600)
