"""随书实验室。只操作当前书仓和读者明确指定的新目录。"""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
APP = ROOT / "examples/bid-study"
BOOK = json.loads((ROOT / "book/manifest.json").read_text(encoding="utf-8"))
LAB = json.loads((ROOT / "examples/manifest.json").read_text(encoding="utf-8"))
CASES = {r["id"]: r for r in LAB["cases"]}


def lab_environment(store):
    env = dict(os.environ, STORE=store, APP_ENV="test", PYTHONDONTWRITEBYTECODE="1")
    for key in (
        "DATABASE_URL",
        "PYTHONPATH",
        "DEEPSEEK_API_KEY",
        "BID_MODEL",
        "DB_PASSWORD_FILE",
    ):
        env.pop(key, None)
    return env


def run(*args, cwd=APP, store="sqlite"):
    subprocess.run(args, cwd=cwd, env=lab_environment(store), check=True)


def scenario(name):
    case = CASES[name]
    print(case["name"], "· 只运行书仓合成规则样本，产品对照另做", flush=True)
    if name == "qualification":
        # 独立算例，按已核实的人员编号合并；别名未核的记录不能自动合并。
        def score(rows):
            staff = {}
            for person, points in rows:
                if person:
                    staff[person] = max(points, staff.get(person, 0))
            return sum(staff.values())

        rows = [("manager", 3), ("lin", 2), ("lin", 3), ("zhou", 1), (None, 1)]
        totals = score(rows), score(rows + [("chen", 1)])
        if totals != (7, 8):
            raise ValueError(totals)
        print("同人两证取高，身份未核单列。新增已核一人前后", totals)
        return
    run(
        sys.executable,
        "-B",
        "-m",
        "pytest",
        "-q",
        "-p",
        "no:cacheprovider",
        "tests/" + case["suite"] + ".py",
        "-k",
        case["pattern"],
    )


def verify(n):
    if 6 <= n <= 13:
        from scripts.stage import stage

        with tempfile.TemporaryDirectory() as work:
            tmp = Path(work) / "exercise"
            stage(n, tmp)
            if n == 10:
                for f in ("pause.py", "resume.py"):
                    compile((tmp / f).read_text(), f, "exec")
                print(
                    "第 10 章已装配并通过 Python 语法检查。PostgreSQL 写入、重启和回读另按 STAGES.md 实操。"
                )
            elif n in (11, 12, 13):
                script, keyword = {
                    11: ("call_demo.py", "incomplete"),
                    12: ("check_notice.py", "格式不符"),
                    13: ("trial.py", "D2"),
                }[n]
                result = subprocess.run(
                    [sys.executable, "-B", script],
                    cwd=tmp,
                    env=lab_environment("memory"),
                    check=True,
                    capture_output=True,
                    text=True,
                )
                print(result.stdout)
                if keyword not in result.stdout:
                    raise ValueError("未出现预期记录 " + keyword)
            else:
                run(
                    sys.executable,
                    "-B",
                    "-m",
                    "pytest",
                    "-q",
                    "tests",
                    cwd=tmp,
                    store="memory",
                )
                dest = APP / "web/node_modules"
                if not dest.is_dir():
                    raise SystemExit(
                        "请先安装教学工程前端依赖，见 examples/bid-study/README.md"
                    )
                (tmp / "web/node_modules").symlink_to(dest, target_is_directory=True)
                for args in (["test"], ["run", "build"]):
                    run("npm", "--prefix", "web", *args, cwd=tmp, store="memory")
        return
    if n == 14:
        run(sys.executable, "-B", str(ROOT / "scripts/check_book.py"), cwd=ROOT)
        print("本项核对配置。容器启动、备份、恢复需另走 DELIVERY.md。")
        return
    if n == 31:
        run(
            sys.executable,
            "-B",
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider",
            "tests",
        )
        return
    if n in (38, 39):
        run(
            sys.executable,
            "-B",
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider",
            "tests/test_labs.py",
            "-k",
            "clarification" if n == 38 else "restore_requires",
        )
        return
    scenario(LAB["lessons"][n]["topic"])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    subs = cli.add_subparsers(dest="action", required=True)
    subs.add_parser("list", help="按章找任务与案例")
    subs.add_parser("case", help="执行合成案例").add_argument("name", choices=CASES)
    for command, helptext in (
        ("guide", "只看任务"),
        ("project", "对读产品与另两本书"),
        ("verify", "复算随书基线"),
        ("start", "取起点，不含本章解答"),
        ("solution", "取本章完成工程"),
    ):
        p = subs.add_parser(command, help=helptext)
        p.add_argument(
            "chapter",
            type=int,
            choices=range(6, 14) if command in ("start", "solution") else range(40),
            metavar="章号",
        )
        if command in ("start", "solution"):
            p.add_argument("directory", nargs="?", type=Path)
    a = cli.parse_args()
    if a.action == "list":
        for c, r in zip(BOOK["chapters"], LAB["lessons"]):
            print(f"{c['id']:02}  {c['title']} · {r['topic']}")
        return
    if a.action == "case":
        return scenario(a.name)
    n = a.chapter
    c = BOOK["chapters"][n]
    lesson = LAB["lessons"][n]
    print(
        c["title"],
        c["path"],
        "\n任务",
        lesson["task"],
        "\n交付",
        lesson["deliverable"],
        flush=True,
    )
    if a.action == "guide":
        return
    if a.action == "project":
        case = CASES[lesson["topic"]]
        print(
            f"原理对读 · Agent 工程第 {lesson['ai']} 章，本体工程第 {lesson['ontology']} 章"
        )
        print("产品对读", case["note"], "· 非运行证明")
        for key in ("source", "check"):
            print(f"{LAB['product']}/blob/{LAB['commit']}/{case[key]}")
        return
    if a.action == "verify":
        verify(n)
        print(
            "自查",
            lesson["expected"],
            "\n复算范围仅含随书样本，读者实现与手动步骤另验。",
        )
        return
    from scripts.stage import stage

    dest = a.directory or Path(f"bid-{n:02}-{a.action}")
    if dest.exists() or dest.is_symlink():
        cli.error(f"{dest} 已存在，请选一个新目录")
    previous = n - 1 if a.action == "start" else n
    if previous == 5:
        dest.mkdir(parents=True)
        for path in ("api", "web/src", "tests"):
            (dest / path).mkdir(parents=True)
    else:
        stage(previous, dest)
    (dest / "任务.md").write_text(
        "# "
        + c["title"]
        + "\n\n"
        + lesson["task"]
        + "\n\n交付 "
        + lesson["deliverable"]
        + "\n",
        encoding="utf-8",
    )
    print("已写入", dest, "。运行方式见 examples/bid-study/STAGES.md")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        raise SystemExit(exc.returncode) from exc
