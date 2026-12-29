"""在完整解压的原包中核对文件清单，不安装依赖。"""

from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent


def verify(root):
    record = json.loads((root / "manifest-offline.json").read_text(encoding="utf-8"))
    seen = set()
    for name, digest in record["files"].items():
        path = root / name
        if (
            not path.resolve().is_relative_to(root)
            or not path.is_file()
            or path.is_symlink()
        ):
            raise ValueError("文件缺失或路径不合法 " + name)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("文件内容有差异 " + name)
        seen.add(name)
    if (
        not {
            "lab.py",
            "site/index.html",
            "books/ai-app-engineering.pdf",
            "book/manifest.json",
        }
        <= seen
    ):
        raise ValueError("离线包缺少核心入口")
    print(record["edition"], len(seen), "项内容与随包清单一致。新增文件不计入核对。")


if __name__ == "__main__":
    if not (ROOT / "manifest-offline.json").is_file():
        raise SystemExit(
            "请在完整解压的学习包内运行。源码副本请用 python scripts/check_publication.py"
        )
    verify(ROOT)
