from backend.curriculum import MISSIONS


def test_private_practice_plan(client):
    p = client.get("/api/learning/practice").json()
    assert p["daily"] in MISSIONS
    assert len(p["recommendations"]) == 6
    assert all(MISSIONS[mid]["number"] == 1 for mid in p["recommendations"])
    for _ in range(2):
        assert client.post(
            "/api/tutor", json={"mission": "c-1", "kind": "hint"}
        ).is_success
    assert client.get("/api/learning/practice").json()["recommendations"][0] == "c-1"


def test_cancel_job_without_reward(client):
    r = client.post(
        "/api/jobs",
        json={
            "mission": "python-1",
            "code": 'for i in range(20000):\n    pass\nprint("EAST")',
            "submit": True,
        },
    )
    assert r.status_code == 202
    path = "/api/jobs/" + r.json()["id"]
    assert client.delete(path).json()["state"] == "cancelled"
    assert client.get(path).json()["result"] is None
    assert client.get("/api/me").json()["xp"] == 0


def test_preferences_and_registration_preserve_session(client):
    c = client
    data = {
        "nickname": "Pip",
        "theme": "light",
        "sound": True,
        "motion": False,
        "world": "sql",
    }
    assert c.put("/api/preferences", json=data).is_success
    assert c.put(
        "/api/missions/sql-1/draft", json={"code": "SELECT courier FROM shipments;"}
    ).is_success
    assert c.post(
        "/api/register",
        json={"handle": "registered_pip", "password": "long-enough-secret"},
    ).is_success
    assert c.get("/api/me").json()["preferences"]["theme"] == "light"
    assert (
        c.get("/api/missions/sql-1").json()["draft"] == "SELECT courier FROM shipments;"
    )
