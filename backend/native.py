"""A dedicated operator-managed worker needs Docker and gVisor. No ordinary-container fallback."""

import json
import os
import subprocess
import uuid
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout


def exchange(argv, request):
    """Bound the Docker client response before materializing it on the worker."""
    with subprocess.Popen(
        argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL
    ) as proc:

        def transfer():
            proc.stdin.write(json.dumps(request).encode("utf-8"))
            proc.stdin.close()
            response = proc.stdout.read(65537)
            if len(response) > 65536:
                raise ValueError("The native worker exceeded its response limit.")
            return response

        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(transfer)
            try:
                response = future.result(timeout=23)
                if proc.wait(timeout=2) != 0:
                    raise ValueError(
                        "Native worker is unavailable. Check the image and gVisor runtime."
                    )
                return json.loads(response)
            except (FutureTimeout, subprocess.TimeoutExpired):
                raise ValueError("Compilation or execution exceeded its deadline.")
            finally:
                if proc.poll() is None:
                    proc.kill()


def execute(lang, code, stdin):
    if lang not in {"python", "c", "cpp", "java", "javascript"}:
        raise ValueError("Unknown native runtime.")
    if lang == "python":
        from .robot_api import ROBOT_API

        code = ROBOT_API + "\n" + code
    name = "cv-job-" + uuid.uuid4().hex
    image = os.getenv("CODEVERSE_RUNNER_IMAGE", "codeverse-runner:local")
    argv = [
        "docker",
        "run",
        "--rm",
        "-i",
        "--name",
        name,
        "--pull=never",
        "--log-driver=none",
        "--runtime=runsc",
        "--network=none",
        "--read-only",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--pids-limit=80",
        "--memory=384m",
        "--memory-swap=384m",
        "--cpus=1",
        "--user=65534:65534",
        "--ulimit=nofile=128:128",
        "--tmpfs=/work:rw,exec,nosuid,nodev,size=48m,mode=1777",
        "--tmpfs=/tmp:rw,noexec,nosuid,nodev,size=16m,mode=1777",
        image,
    ]
    try:
        result = exchange(argv, {"language": lang, "source": code, "input": stdin})
        if result.get("error"):
            raise ValueError(result["error"])
        return result["output"]
    finally:
        # The in-container supervisor also owns an independent hard deadline.
        subprocess.run(
            ["docker", "rm", "-f", name],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=6,
        )
