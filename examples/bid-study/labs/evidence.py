"""第 15～21 章。只传入可信端解析的身份，以三份已标注的合同演示权限、召回和清点。"""

from dataclasses import dataclass
from math import hypot
from typing import Callable


@dataclass(frozen=True)
class Grant:
    company: str
    project: str
    lot: int
    actions: frozenset[str]
    start: int
    end: int
    revoked: int | None = None

    def allows(self, scope, action, minute):
        return (
            (self.company, self.project, self.lot) == scope
            and action in self.actions
            and self.start <= minute < self.end
            and (self.revoked is None or minute < self.revoked)
        )


@dataclass(frozen=True)
class Contract:
    year: int
    service: str
    verified_category: str  # 人复核的事实。不要用“包含某关键词”推断服务。
    signed: bool | None = True


SCOPE = ("甲", "构造合同", 1)
PAPERS = {
    "A": Contract(2023, "包含教学数字资源制作", "资源制作"),
    "B": Contract(
        2024, "仅开发教学平台，明确不含数字资源制作及 AI 技术支持", "平台开发"
    ),
    "C": Contract(2025, "AI 赋能技术支持服务", "技术支持"),
}
RIGHTS = {
    name: Grant(*SCOPE, frozenset({"read", "search", "select"}), 540, 720)
    for name in PAPERS
}


def candidates(contracts, grants, scope, minute, *, k=2):
    """手工三维向量。排名只解决阅读顺序，权限过滤发生在生成上下文之前。"""
    if k < 1:
        raise ValueError("候选数必须为正")

    def score(name):
        text = contracts[name].service
        x, y, z = (int(t in text) for t in ("数字资源制作", "技术支持", "教学平台"))
        return (x + y) / (hypot(x, y, z) * hypot(1, 1)) if x + y else 0

    visible = [
        n
        for n in contracts
        if n in grants
        and all(grants[n].allows(scope, a, minute) for a in ("read", "search"))
    ]
    return sorted(visible, key=lambda n: (-score(n), n))[:k]


def census(contracts, grants, scope, minute):
    """遍历指定台账。没有权限的合同内容、编号都不进入回答材料。"""
    result = {"可用": [], "排除": [], "待核": [], "范围完整": True}
    for name in sorted(contracts):
        grant = grants.get(name)
        if not grant or not all(
            grant.allows(scope, a, minute) for a in ("read", "search", "select")
        ):
            result["范围完整"] = False
            continue
        row = contracts[name]
        if row.year < 2022 or row.verified_category not in ("资源制作", "技术支持"):
            group = "排除"
        elif row.signed is not True:
            group = "待核"
        else:
            group = "可用"
        result[group].append(name)
    return result


def answer(contracts, rights_now: Callable, scope, generate: Callable):
    """示范约束生成。服务只可提出带引用的编号，事实集合与原句由本地重新校验。"""
    grants, minute = rights_now()
    table = census(contracts, grants, scope, minute)
    context = {n: contracts[n].service for n in table["可用"]}
    proposed = generate(dict(context))
    latest, minute = rights_now()
    if table != census(contracts, latest, scope, minute):
        raise PermissionError("复核期间资格变化，重新计算")
    if not isinstance(proposed, dict) or proposed != context:
        raise ValueError("引文错配或清单不全")
    lines = [
        f"{name} 第 1 页「{quote}」，第 2 页已核签署，许可 G-{name}"
        for name, quote in context.items()
    ]
    if not table["范围完整"] or table["待核"]:
        lines.append("仅列已核项目，不能断言总数")
    else:
        lines.append(f"更正后可用 {len(context)} 份")
    return lines


if __name__ == "__main__":
    print("先读", candidates(PAPERS, RIGHTS, SCOPE, 600))
    print("全查", census(PAPERS, RIGHTS, SCOPE, 600))
    print(*answer(PAPERS, lambda: (RIGHTS, 600), SCOPE, dict), sep="\n")
