"""Opt-in integration suite for a configured Linux gVisor worker."""

import os
import pytest
from backend.curriculum import MISSIONS
from backend.runtime import grade


@pytest.mark.skipif(
    os.environ.get("VERIFY_NATIVE") != "1",
    reason="Requires a configured Docker host with runsc and the runner image",
)
@pytest.mark.parametrize("world", ["python", "javascript", "sql", "c", "cpp", "java"])
def test_native_world(world, monkeypatch):
    monkeypatch.setenv("CODEVERSE_NATIVE", "1")
    m = MISSIONS[world + "-3"]
    r = grade({"mission": m, "code": m["solution"], "submit": True})
    assert r["passed"], r["feedback"]
