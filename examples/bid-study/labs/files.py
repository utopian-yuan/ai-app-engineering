"""第 21～26 章。生成真正的练习文档，按批准副本做内容回读。"""

from decimal import Decimal, ROUND_HALF_UP
from io import BytesIO
from pathlib import Path
from docx import Document
from openpyxl import Workbook, load_workbook

ROWS = (
    ("001", "部署配置", 3, "1800.335"),
    ("002", "验收培训", 1, "2998.995"),
    ("003", "驻场支持", 2, "800.000"),
)
CENT = Decimal("0.01")


def quote(rows):
    rows = list(rows)
    if sorted(r[0] for r in rows) != ["001", "002", "003"]:
        raise ValueError("编码缺失或重复")
    lines = []
    for code, _, count, price in rows:
        if type(count) is not int or count <= 0:
            raise ValueError("不接受无效数量")
        amount = Decimal(str(price))
        if not amount.is_finite() or amount < 0 or amount.as_tuple().exponent < -3:
            raise ValueError("请核对单价精度和符号")
        lines.append((count * amount).quantize(CENT, rounding=ROUND_HALF_UP))
    return sum(lines, Decimal("0.00"))


def export():
    doc = Document()
    doc.add_heading("采购包 1 · 响应练习", 0)
    doc.add_paragraph("R1　我方提交课程查询功能的演示视频。")
    doc.add_paragraph("视频内容、使用许可及实际递交均待独立核对。")
    book = Workbook()
    tab = book.active
    tab.title = "报价"
    tab["B3"] = "练习报价日"
    tab.append(["编码", "服务", "单位", "数量", "单价", "行金额"])
    for i, (key, title, count, price) in enumerate(ROWS, 5):
        tab.append(
            [
                key,
                title,
                ("人日", "场", "人日")[i - 5],
                count,
                Decimal(price),
                f"=ROUND(D{i}*E{i},2)",
            ]
        )
        tab[f"E{i}"].number_format = "0.000"
    tab["F8"] = "=SUM(F5:F7)"
    data = BytesIO()
    doc.save(data)
    sheet = BytesIO()
    book.save(sheet)
    return data.getvalue(), sheet.getvalue()


def inspect(docx, xlsx):
    doc = Document(BytesIO(docx))
    tab = load_workbook(BytesIO(xlsx), data_only=False)["报价"]
    rows = []
    issues = []
    if [p.text for p in doc.paragraphs] != [
        "采购包 1 · 响应练习",
        "R1　我方提交课程查询功能的演示视频。",
        "视频内容、使用许可及实际递交均待独立核对。",
    ]:
        issues.append("锁定的响应段落变动")
    for i in range(5, 8):
        code, title, unit, count, price, formula = [c.value for c in tab[i][:6]]
        rows.append((code, title, count, str(price)))
        if formula != f"=ROUND(D{i}*E{i},2)" or unit != ("人日", "场", "人日")[i - 5]:
            issues.append(f"报价行 {i} 约定变更")
    if tab["F8"].value != "=SUM(F5:F7)" or tab.max_row != 8:
        issues.append("汇总范围或算法变化")
    if rows != list(ROWS):
        # Excel 数值回读可能丢失尾零，比较精确数值而非显示格式。
        for old, new in zip(ROWS, rows):
            if old[:3] != new[:3] or Decimal(old[3]) != Decimal(new[3]):
                issues.append(f"{old[0]} 报价变更，重新审批")
    return quote(rows), issues


def score(listed, attached, signed, permitted):
    proven = set(listed) & set(attached) & set(signed) & {"A", "C"}
    return 2 * len(proven), 2 * len(proven & set(permitted))


if __name__ == "__main__":
    directory = Path(".local") / "office"
    directory.mkdir(parents=True, exist_ok=True)
    if any(directory.iterdir()):
        raise SystemExit("已有练习文档。请另存该目录后再试，保留你的修改。")
    doc, sheet = export()
    (directory / "响应.docx").write_bytes(doc)
    (directory / "报价.xlsx").write_bytes(sheet)
    print(directory, inspect(doc, sheet))
