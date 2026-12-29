"""安装教学工程的 Python 和前端依赖后，复算八个案例、全部章节命令和装配边界。"""

from pathlib import Path
import subprocess
import json
import tempfile
import sys

ROOT = Path(__file__).resolve().parents[1]


def lab(*args, ok=True):
    result = subprocess.run(
        [sys.executable, "-B", "lab.py", *map(str, args)],
        cwd=ROOT,
        text=True,
        capture_output=True,
    )
    if ok != (result.returncode == 0):
        raise RuntimeError(result.stderr + result.stdout)
    return result.stdout


if __name__ == "__main__":
    data = json.loads((ROOT / "examples/manifest.json").read_text(encoding="utf-8"))
    assert len(lab("list").splitlines()) == 40
    for case in data["cases"]:
        print(lab("case", case["id"]).splitlines()[0], flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for i in range(6, 14):
            start = root / f"start-{i}"
            end = root / f"end-{i}"
            lab("start", i, start)
            lab("solution", i, end)
            assert (end / "api/main.py").exists()
            assert (start / "api/main.py").exists() == (i != 6)
            if i > 6:
                previous = root / f"end-{i - 1}"
                for f in previous.rglob("*"):
                    if f.is_file() and f.name != "任务.md":
                        assert (
                            f.read_bytes()
                            == (start / f.relative_to(previous)).read_bytes()
                        )
        saved = (end / "任务.md").read_bytes()
        lab("start", 7, end, ok=False)
        assert (end / "任务.md").read_bytes() == saved
    lab("solution", 14, ok=False)
    for i in range(40):
        assert data["lessons"][i]["task"] in lab("guide", i)
        assert data["commit"] in lab("project", i)
        assert data["lessons"][i]["expected"] in lab("verify", i)
        print(f"第 {i} 章 guide、project、verify 通过", flush=True)
    print("40 项任务、项目入口、8 组起点与参考工程、拒绝覆盖通过")
