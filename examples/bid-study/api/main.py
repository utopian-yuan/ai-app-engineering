"""仅供本机单人学习，固定项目资料。实际对外服务前需落实第 15、16、33 章。"""

from pathlib import Path
from uuid import uuid4

import sqlalchemy as sa
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from . import analysis, domain, store
from .domain import Command, Conflict, Page

ROOT = "/api/projects/{project}/lots/{lot}"
ITEM = ROOT + "/requirements/{item}"


def scope(project, lot, item="R2"):
    if lot != "1" or item not in {"R1", "R2", "R3"}:
        raise Conflict("ITEM_NOT_FOUND")


def create_app(engine):
    app = FastAPI(title="投标复核实训")

    @app.exception_handler(Conflict)
    async def conflict(request, exc):
        code = str(exc)
        return JSONResponse(
            status_code=404 if code.endswith("_NOT_FOUND") else 409,
            content={"detail": {"code": code}},
        )

    @app.middleware("http")
    async def trace(request: Request, call_next):
        result = await call_next(request)
        if request.url.path.startswith("/api/"):
            result.headers["X-Trace-Id"] = uuid4().hex
            result.headers["Cache-Control"] = "no-store"
        return result

    @app.get("/api/health")
    def health():
        return {"status": "ok", "mode": "replay"}

    @app.get("/api/ready")
    def ready():
        try:
            with engine.connect() as conn:
                revision = conn.scalar(
                    sa.text("select version_num from alembic_version")
                )
                seeded = bool(store.history(conn, "school"))
            if revision == "001_school" and seeded and analysis.replay("M1"):
                return {"status": "ready"}
        except sa.exc.SQLAlchemyError:
            pass
        return JSONResponse(status_code=503, content={"status": "check_database"})

    @app.post("/api/projects", status_code=201)
    def new_project():
        project = "school-" + uuid4().hex[:12]
        store.create(engine, project)
        return {"project": project, "lot": "1"}

    @app.get(ROOT)
    def progress(project: str, lot: str):
        scope(project, lot)
        with engine.connect() as con:
            events = store.history(con, project)
        if not events:
            raise Conflict("PROJECT_NOT_FOUND")
        return domain.state(events)

    @app.get(ROOT + "/as-of/2026-06-04")
    def original(project: str, lot: str):
        # 固定题只有一个早于更正的观察日。初始事件是唯一当时可用的决定。
        return domain.state(progress(project, lot)["history"][:1])

    @app.get(ITEM)
    def read(project: str, lot: str, item: str):
        scope(project, lot, item)
        view = progress(project, lot)
        row = view["decisions"].get(item)
        return dict(
            item=item,
            decision=row,
            pages=list(view["pages"]),
            material=view["material"],
            revision=row["revision"] if row else 1,
        )

    @app.post(ROOT + "/pages")
    def upload(project: str, lot: str, cmd: Page, response: Response):
        scope(project, lot)
        result, created = store.transact(
            engine, project, cmd, "page", lambda view: domain.attach(view, cmd)
        )
        response.status_code = 201 if created else 200
        return result

    @app.post(ITEM + "/decisions")
    def post(project: str, lot: str, item: str, cmd: Command, response: Response):
        scope(project, lot, item)
        if cmd.source_project != project:
            raise Conflict("SOURCE_PROJECT_MISMATCH")
        result, created = store.transact(
            engine, project, cmd, item, lambda view: domain.decide(view, item, cmd)
        )
        response.status_code = 201 if created else 200
        return result

    @app.get(ITEM + "/decisions/by-request/{request_id}")
    def lookup(project: str, lot: str, item: str, request_id: str):
        scope(project, lot, item)
        for row in progress(project, lot)["history"]:
            if (
                row["kind"] == "decision"
                and row["item"] == item
                and row["request_id"] == request_id
            ):
                return row
        raise Conflict("RECEIPT_NOT_FOUND")

    @app.post("/api/analyses/{request_id}/complete")
    def finish(request_id: str, project: str = "school", lot: str = "1"):
        scope(project, lot)
        # 结果与启动使用不同的存储键。冒号不在用户请求号字符集中。
        with store.locked(engine, project) as con:
            key = ":" + request_id
            prior = con.scalar(
                sa.select(store.ledger.c.result).where(
                    store.ledger.c.project == project, store.ledger.c.key == key
                )
            )
            if prior:
                return prior
            result = analysis.complete(
                domain.state(store.history(con, project)), request_id
            )
            con.execute(
                store.ledger.insert().values(
                    project=project, key=key, command={}, result=result
                )
            )
            return result

    @app.post("/api/analyses")
    def analyse(cmd: analysis.Analysis, response: Response):
        scope(cmd.project, cmd.lot)
        start, created = store.transact(
            engine, cmd.project, cmd, "analyse", lambda view: analysis.start(view, cmd)
        )
        response.status_code = 201 if created else 200
        return start if cmd.defer else finish(cmd.request_id, cmd.project, cmd.lot)

    @app.get("/api/analyses/{request_id}")
    def lookup_analysis(request_id: str, project: str = "school", lot: str = "1"):
        for row in reversed(progress(project, lot)["history"]):
            if (
                row["kind"] in ("analysis", "suggestion")
                and row["request_id"] == request_id
            ):
                return row
        raise Conflict("ANALYSIS_NOT_FOUND")

    dist = Path(__file__).resolve().parents[1] / "web" / "dist"
    if dist.is_dir():
        app.mount("/", StaticFiles(directory=dist, html=True))
    return app


app = create_app(store.database())
