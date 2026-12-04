"""실제 PostgreSQL에 붙어 API를 검증한다.

DATABASE_URL이 없으면 건너뛴다(그 경우 결과에 skipped로 표시된다).
주의: 같은 DB에 테스트가 만든 행만 지운다. 실제 데이터가 든 DB에서는 돌리지 말 것.
"""
import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

pytestmark = pytest.mark.skipif(
    not os.environ.get("DATABASE_URL"),
    reason="DATABASE_URL이 없어 실DB 테스트를 건너뜀",
)


@pytest.fixture()
def client():
    from app.main import app

    # with 블록이어야 lifespan(테이블 생성)이 실행된다.
    # raise_server_exceptions=False: 서버 오류를 예외 대신 500으로 받는다.
    with TestClient(app, raise_server_exceptions=False) as c:
        created = []
        c.created = created  # 테스트가 만든 id를 기록해 뒀다가 지운다
        yield c
        for task_id in created:
            c.delete(f"/tasks/{task_id}")


def create(client, **payload):
    r = client.post("/tasks", json=payload)
    if r.status_code == 201:
        client.created.append(r.json()["id"])
    return r


def test_crud_flow(client):
    r = create(client, title="첫 태스크", description="설명")
    assert r.status_code == 201
    task_id = r.json()["id"]
    listed = client.get("/tasks").json()
    assert any(t["id"] == task_id for t in listed)
    assert client.get(f"/tasks/{task_id}").json()["status"] == "open"
    r = client.patch(f"/tasks/{task_id}", json={"status": "done"})
    assert r.json()["status"] == "done"
    assert client.delete(f"/tasks/{task_id}").status_code == 204
    assert client.get(f"/tasks/{task_id}").status_code == 404


def test_validation(client):
    assert create(client, title="").status_code == 422
    assert create(client, title="x" * 201).status_code == 422
    r = create(client, title="상태 검증")
    task_id = r.json()["id"]
    r = client.patch(f"/tasks/{task_id}", json={"status": "banana"})
    assert r.status_code == 422


def test_commit_failure_is_not_reported_as_success(
    client, monkeypatch
):
    """commit이 실패하면 클라이언트도 실패(500)를 받아야 한다."""

    def boom(self):
        raise RuntimeError("commit failed")

    monkeypatch.setattr(Session, "commit", boom)
    r = client.post("/tasks", json={"title": "저장 안 됨"})
    assert r.status_code == 500
    monkeypatch.undo()
    titles = [t["title"] for t in client.get("/tasks").json()]
    assert "저장 안 됨" not in titles
