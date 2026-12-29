"""从 Git 已列入的公开文件构建可复验、可离线搜索的学习包。"""

import hashlib
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path
from build_site import build
from reader import ROOT, BOOK, ZIP

FOLDERS = {
    "book",
    "books",
    "images",
    "examples",
    "guides",
    "project",
    "references",
    "docs",
    "scripts",
    ".github",
}
FILES = {
    "README.md",
    "README.en.md",
    "LICENSE",
    "NOTICE",
    "AGENTS.md",
    "WRITING.md",
    "CONTRIBUTING.md",
    "CHANGELOG.md",
    "先读我.md",
    "lab.py",
    "verify_materials.py",
}


def sources():
    tracked = (
        subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
        .decode()
        .split("\0")
    )
    for name in sorted(tracked):
        if not name or name == ZIP:
            continue
        p = Path(name)
        if p.parts[0] not in FOLDERS and name not in FILES:
            continue
        if (
            any(
                k
                in {
                    ".env",
                    ".local",
                    ".venv",
                    "node_modules",
                    "__pycache__",
                    "outputs",
                    "dist",
                }
                for k in p.parts
            )
            or p.suffix in {".key", ".sqlite3", ".pem", ".db", ".log", ".pyc", ".zip"}
            or (ROOT / p).is_symlink()
        ):
            raise ValueError("请核对文件是否适合发布 " + name)
        yield name


def main():
    with tempfile.TemporaryDirectory() as tmp:
        site = Path(tmp) / "site"
        build(site, offline=True)
        files = {k: ROOT / k for k in sources()}
        for path in sorted(site.rglob("*")):
            if path.is_file():
                files[path.relative_to(tmp).as_posix()] = path
        index = {}
        dest = ROOT / ZIP
        with zipfile.ZipFile(dest.with_suffix(".tmp"), "w") as z:

            def add(key, body):
                info = zipfile.ZipInfo("AAE-01/" + key)
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                z.writestr(
                    info, body, compress_type=zipfile.ZIP_DEFLATED, compresslevel=8
                )

            for name, file in files.items():
                body = file.read_bytes()
                add(name, body)
                index[name] = hashlib.sha256(body).hexdigest()
            add(
                "manifest-offline.json",
                json.dumps(
                    dict(edition=BOOK["edition"], files=index),
                    ensure_ascii=False,
                    indent=2,
                ).encode(),
            )
        dest.with_suffix(".tmp").replace(dest)
        print(ZIP, len(index), "项")


if __name__ == "__main__":
    main()
