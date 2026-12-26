"""第 14 章单机回环试装。只针对刚建的空练习库，不覆盖现有密钥或角色。"""

import argparse
import os
from pathlib import Path
import re
import secrets
import subprocess


def configure():
    folder = Path(os.environ["TRIAL_SECRETS_DIR"])
    if not folder.is_absolute():
        raise SystemExit("请使用位于仓库之外或 .local 下的绝对路径")
    if folder.is_relative_to(Path.cwd()) and not folder.is_relative_to(
        Path.cwd() / ".local"
    ):
        raise SystemExit("仓库内只允许 .local 下的试用目录")
    return folder


def prepare(folder):
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    for name in ("admin_password", "worker_password"):
        path = folder / name
        with path.open("x") as output:
            output.write(secrets.token_hex(32) + "\n")
        # 两个不同容器使用各自挂载的单文件。宿主机由 0700 的父目录保护。
        path.chmod(0o644)
    print("练习凭据已创建。请保留当前目录与环境配置。")


def initialize(folder):
    project = os.environ["COMPOSE_PROJECT_NAME"]
    if not re.fullmatch(r"bid-study-[a-z0-9-]+", project):
        raise SystemExit("练习 Compose 项目名应以 bid-study- 开头")
    worker = (folder / "worker_password").read_text().strip()
    if not re.fullmatch(r"[a-f0-9]{64}", worker):
        raise SystemExit("请使用 prepare 为本次练习生成的凭据")
    cmd = [
        "docker",
        "compose",
        "-p",
        project,
        "exec",
        "-T",
        "db",
        "psql",
        "-X",
        "-v",
        "ON_ERROR_STOP=1",
        "-U",
        "postgres",
        "-d",
        "bid_trial",
    ]
    # \password 通过标准输入读两次，不在命令参数或 SQL 文本里放口令。
    sql = (
        "BEGIN;\n"
        "CREATE ROLE bid_worker LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;\n"
        "\\password bid_worker\n" + worker + "\n" + worker + "\n"
        "GRANT CONNECT ON DATABASE bid_trial TO bid_worker;\n"
        "GRANT USAGE, CREATE ON SCHEMA public TO bid_worker;\nCOMMIT;\n"
    )
    res = subprocess.run(cmd, input=sql, text=True, capture_output=True)
    if res.returncode or "COMMIT" not in res.stdout:
        raise SystemExit(
            "未初始化角色。检查数据库是否就绪，是否为本次空库，角色是否已存在。"
        )
    print("练习角色已创建，迁移和运行共用同一普通账号。")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=["prepare", "init-role"])
    args = cli.parse_args()
    (prepare if args.action == "prepare" else initialize)(configure())
