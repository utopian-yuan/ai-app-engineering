"""第 11～13 章。只分析一项，不给模型任何写决定的接口。"""

from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from .domain import Conflict, FINAL, Request, event, visible


class Analysis(Request):
    project: str = "school"
    lot: str = "1"
    snapshot: Literal["M1", "M2"]
    example: Literal["wrong", "missing"] = "wrong"
    mode: Literal["replay"] = "replay"
    # 提交时冻结输入。测试可以让响应在人工操作之后才到。
    defer: bool = False


class Candidate(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    item: Literal["R2"]
    page: Literal["A1", "B1", "B2"]
    quote: str = Field(min_length=1, max_length=150)
    new: str | None = Field(max_length=64)


def check(raw, snapshot):
    pages = visible(snapshot)
    try:
        answer = Candidate.model_validate_json(raw)
    except ValidationError:
        return {"verdict": "结构不符合约定", "proposal": None}
    if answer.page not in pages or answer.quote not in pages[answer.page]:
        return {"verdict": "引文不在本轮原页", "proposal": None}
    if (
        answer.new is None
        and answer.page == "B1"
        and "新截止时间见第 2 页" in answer.quote
        and "B2" not in pages
    ):
        verdict = "已改期，需补第 2 页"
    elif answer.page == "B2" and answer.quote == pages["B2"] and answer.new == FINAL:
        verdict = "原文支持，仍需人工确认"
    else:
        verdict = "依据不足，请勿采用"
    return {"verdict": verdict, "proposal": answer.model_dump()}


def replay(snapshot, example="wrong"):
    pages = visible(snapshot)
    if snapshot == "M1":
        return Candidate(
            item="R2",
            page="B1",
            quote="新截止时间见第 2 页。",
            new=None if example == "missing" else "2026-06-19T17:00:00+08:00",
        ).model_dump_json()
    return Candidate(
        item="R2", page="B2", quote=pages["B2"], new=FINAL
    ).model_dump_json()


def start(view, cmd):
    if cmd.snapshot != view["material"]:
        raise Conflict("STALE_MATERIAL")
    if cmd.example == "missing" and cmd.snapshot != "M1":
        raise Conflict("INVALID_EXAMPLE")
    return event(
        "analysis",
        cmd.request_id,
        example=cmd.example,
        material=cmd.snapshot,
        mode=cmd.mode,
        revision=view["revision"],
        sources=list(view["pages"]),
    )


def complete(view, request_id):
    row = next(
        (
            r
            for r in view["history"]
            if r["kind"] == "analysis" and r["request_id"] == request_id
        ),
        None,
    )
    if not row:
        raise Conflict("ANALYSIS_NOT_FOUND")
    snapshot = row["material"]
    return event(
        "suggestion",
        request_id,
        material=snapshot,
        revision=row["revision"],
        late=(snapshot, row["revision"]) != (view["material"], view["revision"]),
        **check(replay(snapshot, row.get("example", "wrong")), snapshot),
    )
