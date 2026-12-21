import os
import socket
import subprocess
import sys
import time
from pathlib import Path
import httpx
import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def service(tmp_path_factory):
    data = tmp_path_factory.mktemp("codeverse")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    env = {
        **os.environ,
        "CODEVERSE_DATA": str(data),
        "DATABASE_URL": f"sqlite:///{(data / 'test.db').as_posix()}",
        "CODEVERSE_WORKER": "local",
        "CODEVERSE_NATIVE": "0",
    }
    with (data / "server.log").open("w", encoding="utf8") as log:
        server = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "backend.api:api", "--port", str(port)],
            cwd=ROOT,
            env=env,
            stdout=log,
            stderr=log,
        )
        try:
            with httpx.Client(trust_env=False, timeout=2) as client:
                for _ in range(100):
                    try:
                        if client.get(base + "/api/health").is_success:
                            break
                    except httpx.TransportError:
                        pass
                    if server.poll() is not None:
                        pytest.fail((data / "server.log").read_text()[-2000:])
                    time.sleep(0.15)
                else:
                    pytest.fail("API startup timed out")
            yield base, env
        finally:
            # Test service owns its local consumer. A sentinel handles abrupt Windows shutdown.
            server.terminate()
            server.wait(timeout=10)


@pytest.fixture
def client(service):
    with httpx.Client(
        base_url=service[0], headers={"X-CodeVerse": "1"}, trust_env=False, timeout=15
    ) as c:
        assert c.post("/api/session").is_success
        yield c
