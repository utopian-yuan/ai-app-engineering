"""第 30～39 章。用同一套合成输入核查影响、费用、澄清与撤权。"""

from .evidence import Grant

LINKS = (
    ("L1", "甲", "P", 1, 2, "R1", "G7"),
    ("L2", "甲", "P", 1, 2, "R1", "G7"),
    ("L3", "甲", "P", 1, 1, "R1", "G7"),
    ("L4", "甲", "Q", 1, 2, "R1", "G9"),
    ("L5", "乙", "P", 1, 2, "R1", "G5"),
    ("L6", "甲", "P", 1, 2, "R3", "G6"),
)
CALLS = {
    "M71": ("甲", 2, 1),
    "M81": ("甲", 3, 0),
    "M82": ("甲", 3, 1),
    "M91": ("甲", 12, 1),
    "M01": ("乙", 2, 1),
}
EVENTS = "M71 M71 M81 M82 M91 M01".split()


def impact(scope, version, grant, links=LINKS):
    locations, history, items = set(), set(), set()
    for key, company, project, lot, draft, item, used in links:
        if (company, project, lot) != scope or grant != used:
            continue
        if draft == version:
            locations.add(key)
            items.add(item)
        elif draft < version:
            history.add(key)
    return sorted(items), sorted(locations), sorted(history)


def charge(company, calls):
    return sum(i + 2 * o for owner, i, o in calls.values() if owner == company)


def metrics(expected, predicted):
    gold, found = set(expected), set(predicted)
    hits = len(gold & found)
    return {
        "召回": hits / len(gold) if gold else None,
        "精确": hits / len(found) if found else None,
        "漏报": sorted(gold - found),
        "误报": sorted(found - gold),
    }


def team(points):
    highest = {}
    pending = []
    for cert, person, value in points:
        if person is None:
            pending.append(cert)
        else:
            highest[person] = max(value, highest.get(person, 0))
    return sum(highest.values()), pending


# 经办人已核实的主题标签，不以分词相似度直接替人合并或答复。
QUESTIONS = {"Q1": (1, "格式"), "Q2": (1, "格式"), "Q3": (2, "格式"), "Q4": (1, "编码")}


def affected(questions, lot, topic):
    return sorted(key for key, value in questions.items() if value == (lot, topic))


def can_use(
    grants, revoked, grant_id, video, lot, minute, *, role="商务", action="select"
):
    if not revoked.get("同步完成") or grant_id not in grants or role != "商务":
        return False
    asset, rule = grants[grant_id]
    if revoked.get(grant_id, 1440) <= minute:
        return False
    return asset == video and rule.allows(("甲", "S", lot), action, minute)


def old_and_new():
    access = frozenset({"read", "select"})
    return {
        "G01": ("V1", Grant("甲", "S", 2, access, 540, 720)),
        "N1": ("V1", Grant("甲", "S", 1, access, 600, 660)),
        "N2": ("V2", Grant("甲", "S", 1, access, 600, 660)),
    }


if __name__ == "__main__":
    print("当前响应、当前引用、历史引用", impact(("甲", "P", 1), 2, "G7"))
    print(
        "错误的事件计费",
        sum(CALLS[e][1] + 2 * CALLS[e][2] for e in EVENTS),
        "甲的实际调用",
        charge("甲", CALLS),
    )
    print(
        "人员分、待核", team([("C1", 1, 3), ("C2", 2, 3), ("C3", 2, 1), ("C4", 3, 1)])
    )
