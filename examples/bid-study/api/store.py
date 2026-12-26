"""第 10 章的可运行简化实现。一行锁定一个练习空间，业务事件按序追加。"""

import os
from contextlib import contextmanager
from pathlib import Path

import sqlalchemy as sa
from sqlalchemy.engine import URL

from .domain import Conflict, initial, state

metadata = sa.MetaData()
spaces = sa.Table(
    "spaces", metadata, sa.Column("project", sa.String(48), primary_key=True)
)
ledger = sa.Table(
    "ledger",
    metadata,
    sa.Column("id", sa.Integer, primary_key=True),
    sa.Column("project", sa.ForeignKey("spaces.project"), nullable=False),
    sa.Column("key", sa.String(65), nullable=False),
    sa.Column("command", sa.JSON, nullable=False),
    sa.Column("result", sa.JSON, nullable=False),
    sa.UniqueConstraint("project", "key"),
)


def database():
    mode = os.getenv("STORE", "sqlite")
    if mode == "sqlite" and os.getenv("APP_ENV", "dev") in ("dev", "test"):
        return sa.create_engine("sqlite:///study.sqlite3", connect_args={"timeout": 10})
    if mode != "postgres":
        raise RuntimeError("请检查 STORE 与 APP_ENV，拒绝自动切换存储")
    password = Path(os.environ["DB_PASSWORD_FILE"]).read_text().strip()
    if not password:
        raise RuntimeError("缺少口令")
    return sa.create_engine(
        URL.create(
            "postgresql+psycopg",
            username=os.getenv("DB_USER", "bid_worker"),
            password=password,
            host=os.environ.get("DB_HOST", "127.0.0.1"),
            port=int(os.getenv("DB_PORT", "5432")),
            database=os.getenv("DB_NAME", "bid_trial"),
        ),
        pool_pre_ping=True,
    )


@contextmanager
def locked(engine, project):
    with engine.begin() as con:
        if con.dialect.name == "sqlite":
            con.exec_driver_sql("BEGIN IMMEDIATE")
        row = con.scalar(
            sa.select(spaces.c.project)
            .where(spaces.c.project == project)
            .with_for_update()
        )
        if not row:
            raise Conflict("PROJECT_NOT_FOUND")
        yield con


def create(engine, project):
    with engine.begin() as con:
        con.execute(spaces.insert().values(project=project))
        con.execute(
            ledger.insert().values(
                project=project, key="initial", command={}, result=initial()
            )
        )


def history(con, project):
    return list(
        con.scalars(
            sa.select(ledger.c.result)
            .where(ledger.c.project == project)
            .order_by(ledger.c.id)
        )
    )


def transact(engine, project, request, operation, apply):
    data = dict(operation=operation, payload=request.model_dump(mode="json"))
    with locked(engine, project) as con:
        # 先取原回执。不能先按现在的轮次拒绝一笔成功过的提交。
        prior = (
            con.execute(
                sa.select(ledger).where(
                    ledger.c.project == project, ledger.c.key == request.request_id
                )
            )
            .mappings()
            .first()
        )
        if prior:
            if data != prior["command"]:
                raise Conflict("REQUEST_REUSED")
            return prior["result"], False
        result = apply(state(history(con, project)))
        con.execute(
            ledger.insert().values(
                project=project, key=request.request_id, command=data, result=result
            )
        )
        return result, True
