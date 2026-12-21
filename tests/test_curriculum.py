import pytest
from backend.curriculum import MISSIONS, public_mission
from backend.runtime import grade, run
from backend.engine import replay


@pytest.mark.parametrize("mission", MISSIONS.values(), ids=MISSIONS.keys())
def test_reference(mission):
    result = grade({"mission": mission, "code": mission["solution"], "submit": True})
    assert result["passed"], result
    assert "solution" not in public_mission(mission)
    assert "query" not in public_mission(mission)["scene"]


def test_python_alternative_and_collision():
    assert run(
        "python", 'direction="EA"+"ST"\nprint(direction)', MISSIONS["python-1"]["scene"]
    )["passed"]
    assert "wall" in replay(MISSIONS["python-1"]["scene"], ["WEST"])[2]


@pytest.mark.parametrize(
    ("lang", "code"),
    [
        ("python", "while True: pass"),
        ("javascript", "while(true){}"),
        ("c", "int main(){while(1){}}"),
        ("sql", "DELETE FROM shipments"),
    ],
)
def test_bounds(lang, code):
    item = grade({"mission": MISSIONS[f"{lang}-1"], "code": code, "submit": False})
    assert not item["passed"] and item["feedback"]


def test_alternate_scenario_grading():
    res = grade(
        {
            "mission": MISSIONS["c-3"],
            "code": '#include <stdio.h>\nint main(){puts("WRITE 1 6");}',
            "submit": True,
        }
    )
    assert [t["passed"] for t in res["tests"]] == [True, False]
