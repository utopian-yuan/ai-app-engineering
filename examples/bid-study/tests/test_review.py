"""第 2 章的七项验收，SQLite 单测与独立 PostgreSQL 复验共用。"""

import json
import os
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from api import analysis, domain, live, store
from api.main import create_app


@pytest.fixture
def room(tmp_path):
    if os.getenv("STORE") == "postgres":
        engine = store.database()
    else:
        engine = create_engine("sqlite:///" + str(tmp_path / "test.sqlite3"))
        store.metadata.create_all(engine)
    project = "school-" + uuid4().hex[:12]
    store.create(engine, project)
    with TestClient(create_app(engine)) as client:
        yield client, "/api/projects/" + project + "/lots/1", project
    engine.dispose()


def page(room, key):
    client, root, _ = room
    r = client.post(
        root + "/pages",
        json={"page": key, "body": domain.PAGES[key], "request_id": key},
    )
    assert r.status_code == 201, r.text


D1 = dict(
    request_id="pause-01",
    material="M1",
    base_revision=1,
    action="pause",
    source="B1",
    deadline=None,
    reason="已核实改期",
)
D2 = dict(
    request_id="adopt-02",
    material="M2",
    base_revision=2,
    action="adopt",
    source="B2",
    deadline=domain.FINAL,
    reason="核实 B2",
)


def save(room, cmd, item="R2"):
    client, root, _ = room
    return client.post(
        root + "/requirements/" + item + "/decisions",
        json=dict(source_project=room[2]) | cmd,
    )


def test_ac01_video_before_b2(room):
    client, root, _ = room
    page(room, "B1")
    assert (
        save(
            room, D1 | dict(action="accept", reason="核对脚本及附件"), "R1"
        ).status_code
        == 201
    )
    data = client.get(root).json()
    assert data["decisions"]["R1"]["source"] == "B1" and "B2" not in data["pages"]


def test_ac02_suggestion_cannot_commit(room):
    client, root, project = room
    page(room, "B1")
    cmd = dict(request_id="Q1", project=project, snapshot="M1")
    r = client.post("/api/analyses", json=cmd)
    assert r.json()["verdict"] == "依据不足，请勿采用"
    assert client.post("/api/analyses", json=cmd).json() == r.json()
    data = client.get(root).json()
    assert data["deadline"] == domain.INITIAL and data["revision"] == 1
    assert sum(x["kind"] == "suggestion" for x in data["history"]) == 1


def test_ac03_pause_and_read_back(room):
    c, root, _ = room
    page(room, "B1")
    original = save(room, D1)
    assert original.status_code == 201
    assert save(room, D1).status_code == 200
    assert save(room, D1 | dict(reason="换理由")).status_code == 409
    assert (
        c.get(root + "/requirements/R2/decisions/by-request/pause-01").json()
        == original.json()
    )
    data = c.get(root).json()
    assert data["deadline"] is None and data["revision"] == 2
    assert list(data["pages"]) == ["A1", "A2", "B1"]


def test_ac04_confirmation_and_replay(room):
    c, root, _ = room
    page(room, "B1")
    assert save(room, D1).status_code == 201
    page(room, "B2")
    assert c.get(root).json()["deadline"] is None
    assert (
        save(room, D2 | dict(deadline="2026-06-19T17:00:00+08:00")).status_code == 409
    )
    assert save(room, D2).status_code == 201
    assert save(room, D1).json()["revision"] == 2
    data = c.get(root).json()
    assert data["revision"] == 3 and data["deadline"] == domain.FINAL
    assert [e["source"] for e in data["history"] if e["kind"] == "decision"] == [
        "A1",
        "B1",
        "B2",
    ]


def test_ac05_original_and_history(room):
    c, root, _ = room
    before = c.get(root).json()
    page(room, "B1")
    assert save(room, D1 | dict(action="keep", source="A2"), "R3").status_code == 201
    after = c.get(root).json()
    assert after["decisions"]["R3"]["source"] == "A2"
    page(room, "B2")
    assert save(room, D2 | dict(base_revision=1)).status_code == 201
    assert c.get(root + "/as-of/2026-06-04").json() == before
    assert "B1" not in before["pages"]


def test_ac06_late_result(room):
    c, root, project = room
    page(room, "B1")
    cmd = dict(
        request_id="Q2", project=project, snapshot="M1", defer=True, example="missing"
    )
    assert c.post("/api/analyses", json=cmd).status_code == 201
    save(room, D1)
    page(room, "B2")
    save(room, D2)
    url = "/api/analyses/Q2"
    for _ in range(2):
        assert c.post(url + "/complete", params={"project": project}).json()["late"]
    result = c.get(url, params={"project": project}).json()
    assert (
        result["late"]
        and result["proposal"]["new"] is None
        and result["material"] == "M1"
    )
    now = c.get(root).json()
    assert now["deadline"] == domain.FINAL and now["revision"] == 3
    assert sum(e["kind"] == "suggestion" for e in now["history"]) == 1


def test_ac07_no_cross_lot(room):
    c, root, project = room
    page(room, "B1")
    assert (
        c.post(
            root[:-1] + "2/requirements/R2/decisions",
            json=D1 | dict(source_project=project),
        ).status_code
        == 404
    )
    assert (
        c.post(
            "/api/analyses",
            json=dict(request_id="Q", project=project, lot="2", snapshot="M1"),
        ).status_code
        == 404
    )
    assert c.get(root).json()["revision"] == 1
    second = c.post("/api/projects").json()["project"]
    other = root.replace(project, second)
    page((c, other, second), "B1")
    before = [c.get(path).json() for path in (root, other)]
    mismatch = save(room, D1 | dict(source_project=second))
    assert (
        mismatch.status_code == 409
        and mismatch.json()["detail"]["code"] == "SOURCE_PROJECT_MISMATCH"
    )
    assert [c.get(path).json() for path in (root, other)] == before


def test_competing_decisions(room):
    page(room, "B1")
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(
            pool.map(lambda key: save(room, D1 | dict(request_id=key)), ["one", "two"])
        )
    assert sorted(r.status_code for r in results) == [201, 409]


def test_wrong_page_and_stale_view(room):
    c, root, _ = room
    assert (
        c.post(
            root + "/pages", json=dict(page="B1", body="虚构另一包", request_id="x")
        ).status_code
        == 409
    )
    page(room, "B1")
    page(room, "B2")
    assert save(room, D1).json()["detail"]["code"] == "STALE_MATERIAL"
    assert save(room, D2 | dict(base_revision=1)).status_code == 201


def test_live_adapter_no_network():
    def respond(r):
        body = json.loads(r.content)
        assert "6 月 18 日" not in body["messages"][1]["content"]
        return httpx.Response(
            200,
            json=dict(
                model="test",
                choices=[
                    dict(
                        finish_reason="stop",
                        message=dict(content=analysis.replay("M1")),
                    )
                ],
            ),
        )

    with httpx.Client(transport=httpx.MockTransport(respond)) as fake:
        row = live.compare("M1", "fixture", "offline", fake)
        assert row["verdict"] == "依据不足，请勿采用" and row["usage"] is None
    assert analysis.check("{}", "M1")["proposal"] is None
    assert analysis.check(analysis.replay("M2"), "M1")["proposal"] is None
