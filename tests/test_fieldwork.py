import pytest
from backend.curriculum import MISSIONS
from backend.runtime import grade, run


@pytest.mark.parametrize(
    "m",
    [m for m in MISSIONS.values() if m["concept"].startswith("Debugging")],
    ids=lambda m: m["id"],
)
def test_repair_starts_with_reproducible_learning_error(m):
    assert not grade({"mission": m, "code": m["starter"], "submit": True})["passed"]


def test_pointer_debug_trace_maps_to_learner_source():
    m = MISSIONS["c-5"]
    res = run("c", m["solution"], m["scene"])
    assert res["passed"]
    write = next(
        s for s in res["trace"] if "printf" in m["solution"].splitlines()[s["line"] - 1]
    )
    assert write["variables"] == {"tag": 9, "probe": "&tag"}
    assert write["stack"] == ["main"]


def test_async_javascript():
    m = MISSIONS["javascript-1"]
    assert run(
        "javascript",
        'Promise.resolve().then(() => console.log("TOGGLE 0"))',
        m["scene"],
    )["passed"]


def test_crystal_inventory_and_robot_api():
    m = MISSIONS["python-6"]
    res = run("python", m["solution"], m["scene"])
    assert res["passed"]
    assert len(res["frames"][-1]["state"]["inventory"]) == 5


def test_replayed_commands_are_deterministic():
    m = MISSIONS["cpp-4"]
    assert run("cpp", m["solution"], m["scene"]) == run(
        "cpp", m["solution"], m["scene"]
    )
