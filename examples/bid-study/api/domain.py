"""从第 2 章的验收卡推导出可单独测试的状态转换。"""

from typing import Literal
from datetime import datetime, timezone

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

PAGES = {
    "A1": "采购包 1 须现场演示课程查询功能。递交截止时间为 6 月 12 日 17 时。",
    "A2": "响应文件首页须写明采购包编号。",
    "B1": "本次仅更正采购包 1 的演示方式和递交时间。现场演示改为提交课程查询功能的演示视频。新截止时间见第 2 页。",
    "B2": "采购包 1 递交截止时间改为 6 月 18 日 17 时。",
}
SNAPSHOTS = {
    "M0": ("A1", "A2"),
    "M1": ("A1", "A2", "B1"),
    "M2": ("A1", "A2", "B1", "B2"),
}
INITIAL = "2026-06-12T17:00:00+08:00"
FINAL = "2026-06-18T17:00:00+08:00"


class Conflict(Exception):
    pass


class Request(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    request_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")


class Page(Request):
    page: Literal["B1", "B2"]
    body: str = Field(min_length=1, max_length=512)


class Command(Request):
    source_project: str = Field(min_length=1, max_length=48)
    material: Literal["M0", "M1", "M2"]
    base_revision: int = Field(strict=True, ge=1)
    action: Literal["pause", "adopt", "accept", "keep"]
    source: Literal["A1", "A2", "B1", "B2"]
    reason: str = Field(min_length=1, max_length=200)
    deadline: AwareDatetime | None = None


def visible(snapshot):
    return {k: PAGES[k] for k in SNAPSHOTS[snapshot]}


def event(kind, key, **data):
    return dict(
        kind=kind, request_id=key, at=datetime.now(timezone.utc).isoformat(), **data
    )


def initial():
    return event(
        "decision",
        "initial",
        item="R2",
        material="M0",
        action="adopt",
        source="A1",
        revision=1,
        deadline=INITIAL,
        reason="已核原公告 A1",
        actor="个人试用",
    )


def state(events):
    # 提醒是最近一次人工决定的投影，补页和建议均无权改它。
    material = "M0"
    decisions = {}
    for row in events:
        if row["kind"] == "page":
            material = row["material"]
        if row["kind"] == "decision":
            decisions[row["item"]] = row
    current = decisions["R2"]
    return dict(
        material=material,
        pages=visible(material),
        decisions=decisions,
        revision=current["revision"],
        deadline=current["deadline"],
        history=events,
    )


def attach(view, cmd):
    if cmd.body != PAGES[cmd.page]:
        raise Conflict("CONTENT_MISMATCH")
    if cmd.page in view["pages"]:
        raise Conflict("ALREADY_IMPORTED")
    if cmd.page == "B2" and "B1" not in view["pages"]:
        raise Conflict("MISSING_B1")
    return event(
        "page",
        cmd.request_id,
        source=cmd.page,
        material="M1" if cmd.page == "B1" else "M2",
    )


def decide(view, item, cmd):
    if cmd.material != view["material"]:
        raise Conflict("STALE_MATERIAL")
    current = view["decisions"].get(item)
    rev = current["revision"] if current else 1
    if cmd.base_revision != rev:
        raise Conflict("STALE_REVISION")
    if "B1" not in view["pages"]:
        raise Conflict("MISSING_B1")
    if item == "R1":
        valid = cmd.action == "accept" and cmd.source == "B1" and cmd.deadline is None
    elif item == "R3":
        valid = cmd.action == "keep" and cmd.source == "A2" and cmd.deadline is None
    elif item == "R2" and cmd.material == "M1":
        if cmd.action != "pause" or cmd.source != "B1" or cmd.deadline is not None:
            raise Conflict("MISSING_B2")
        valid = True
    elif item == "R2":
        valid = (
            cmd.action == "adopt"
            and cmd.source == "B2"
            and cmd.deadline == datetime.fromisoformat(FINAL)
        )
    else:
        raise Conflict("ITEM_NOT_FOUND")
    if not valid:
        raise Conflict("CHECK_SOURCE")
    if current and current["source"] == cmd.source:
        raise Conflict("ALREADY_DECIDED")
    return event(
        "decision",
        cmd.request_id,
        item=item,
        revision=rev + 1,
        actor="个人试用",
        source=cmd.source,
        reason=cmd.reason,
        material=cmd.material,
        action=cmd.action,
        deadline=FINAL if cmd.action == "adopt" else None,
    )
