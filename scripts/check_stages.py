"""在临时目录按书页装配并运行阶段代码。先给整合版安装 Python 和 Web 依赖。"""

from pathlib import Path
import os
import re
import subprocess
import sys
import tempfile
from stage import APP, BOOK, stage

# 仅运行指定的独立课堂片段。外部首期工程和命令行实操另行验收。
CASES = {
    18: [0],
    20: [0],
    21: [0],
    22: [0],
    23: [0],
    24: [0, 1],
    25: [0],
    28: [0],
    29: [1],
    30: [0, 1, 2],
    32: [0, 1],
    33: [0],
    35: [0],
}


def check(directory):
    def run(*command):
        result = subprocess.run(
            command,
            cwd=directory,
            env=environment,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        if result.returncode:
            raise SystemExit(f"{directory.name} · {command}\n{result.stdout}")
        return result.stdout

    environment = dict(os.environ)
    environment.update(APP_ENV="test", STORE="memory", PYTHONDONTWRITEBYTECODE="1")
    for key in (
        "DATABASE_URL",
        "DEEPSEEK_API_KEY",
        "BID_MODEL",
        "DB_PASSWORD_FILE",
        "PYTHONPATH",
    ):
        environment.pop(key, None)
    for n in range(6, 14):
        directory = directory.parent / f"chapter-{n:02d}"
        stage(n, directory)
        if n <= 9 or n == 13:
            (directory / "web/node_modules").symlink_to(
                APP / "web/node_modules", target_is_directory=True
            )
            run(sys.executable, "-m", "pytest", "-q", "tests")
            run("npm", "--prefix", "web", "test")
            run("npm", "--prefix", "web", "run", "build")
        if n == 10:
            for file in ("pause.py", "resume.py"):
                compile((directory / file).read_text(), file, "exec")
        if n == 11:
            assert "incomplete" in run(sys.executable, "call_demo.py")
        if n == 12:
            assert "格式不符" in run(sys.executable, "check_notice.py")
        if n == 13:
            assert "['D0', 'D1', 'D2']" in run(sys.executable, "trial.py")
        print("阶段通过", n, flush=True)
    for n, indices in CASES.items():
        text = next(BOOK.glob(f"part-*/{n:02d}.md")).read_text(encoding="utf-8")
        blocks = re.findall(r"^\x60{3}python\n(.*?)^\x60{3}$", text, re.S | re.M)
        name = f"case_{n}.py"
        source = "\n".join(blocks[i] for i in indices)
        assert "from bid." not in source
        (directory / name).write_text(source, encoding="utf-8")
        output = run(sys.executable, name)
        if n == 25:
            assert "10000.01 10000.00 0.01" in output
        if n == 32:
            assert "80.0% 66.7%" in output
        print("正文实验通过", n, flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        check(Path(folder) / "start")
