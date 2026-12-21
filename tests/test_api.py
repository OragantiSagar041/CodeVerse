import subprocess
import sys
import time
import httpx
from backend.curriculum import MISSIONS


def submit(c, mid, code, assess=True):
    r = c.post("/api/jobs", json={"mission": mid, "code": code, "submit": assess})
    r.raise_for_status()
    jid = r.json()["id"]
    for _ in range(100):
        j = c.get("/api/jobs/" + jid).json()
        if j["state"] == "done":
            return jid, j["result"]
        time.sleep(0.15)
    raise AssertionError("Execution deadline")


def test_server_grading_and_resume(client, service):
    c = client
    assert (
        c.post(
            "/api/jobs", json={"mission": "python-2", "code": "", "submit": True}
        ).status_code
        == 409
    )
    first = MISSIONS["python-1"]
    assert not submit(c, first["id"], 'print("WEST")')[1]["passed"]
    assert submit(c, first["id"], first["solution"], False)[1]["passed"]
    assert c.get("/api/me").json()["xp"] == 0
    jid, r = submit(c, first["id"], first["solution"])
    assert r["passed"] and r["frames"][-1]["state"]["pos"] == [2, 1]
    assert submit(c, first["id"], 'print("EA" + "ST")')[1]["passed"]
    assert c.get("/api/me").json()["xp"] == first["xp"]
    assert c.get("/api/missions/python-1").json()["draft"] == 'print("EA" + "ST")'
    assert "solution" not in c.get("/api/missions/sql-1").json()
    assert c.get("/api/missions/python-1/history").json()
    with httpx.Client(
        base_url=service[0], headers={"X-CodeVerse": "1"}, trust_env=False
    ) as other:
        other.post("/api/session")
        assert other.get("/api/jobs/" + jid).status_code == 404
        assert other.get("/api/me").json()["xp"] == 0
    assert c.get("/api/admin/overview").status_code == 403


def test_account_lifecycle(client):
    c = client
    creds = {"handle": "field_test", "password": "a-test-password-123"}
    uid = c.get("/api/me").json()["id"]
    key = c.post("/api/register", json=creds).json()["recovery"]
    c.post("/api/logout")
    assert c.get("/api/me").status_code == 401
    assert c.post("/api/login", json=creds).json()["id"] == uid
    new = {**creds, "password": "new-test-password-123", "recovery": key}
    assert c.post("/api/reset", json=new).is_success
    assert c.post("/api/reset", json=new).status_code == 400
    assert c.post("/api/login", json=creds).status_code == 401
    assert c.post("/api/login", json=new).is_success
    assert c.delete("/api/me").is_success
    assert c.get("/api/me").status_code == 401


def test_hints_and_origin(client):
    c = client
    hint = lambda: c.post(
        "/api/tutor", json={"mission": "python-1", "kind": "hint"}
    ).json()["answer"]
    assert hint() != hint()
    assert (
        c.post(
            "/api/jobs", headers={"Origin": "https://unrelated.invalid"}, json={}
        ).status_code
        == 403
    )
    assert (
        c.post("/api/jobs", json={"mission": "c-1", "code": "x" * 12001}).status_code
        == 422
    )


def test_versioned_studio(client, service):
    c = client
    assert c.post(
        "/api/register",
        json={"handle": "studio_test", "password": "studio-test-password"},
    ).is_success
    subprocess.run(
        [sys.executable, "-m", "backend.admin", "studio_test"],
        env=service[1],
        check=True,
    )
    m = c.get("/api/admin/missions/python-1").json()
    m.update(id="python-workshop", version=0, published=False)
    assert c.put("/api/admin/missions", json=m).is_success
    assert c.get("/api/missions/python-workshop").status_code == 404
    m["version"] = 1
    m["published"] = True
    m["solution"] = 'print("WEST")'
    assert c.put("/api/admin/missions", json=m).status_code == 422
    m["solution"] = 'print("EAST")'
    assert c.put("/api/admin/missions", json=m).json()["version"] == 2
    assert c.put("/api/admin/missions", json=m).status_code == 409
    assert c.get("/api/missions/python-workshop").is_success
