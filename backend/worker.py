"""A trusted queue consumer launches a fresh restricted-language runtime per job."""

import json
import os
import subprocess
import sys
import time
import threading
from sqlalchemy import insert, select, update
from sqlalchemy.exc import IntegrityError
from . import store as db


def finish(job, result):
    with db.engine.begin() as c:
        changed = c.execute(
            update(db.jobs)
            .where(db.jobs.c.id == job["id"], db.jobs.c.state == "running")
            .values(state="done", result=result)
        )
        if not changed.rowcount or not result.get("passed") or not job["submit"]:
            return
        key = {"user_id": job["user_id"], "mission": job["mission"]}
        now = time.time()
        revision = c.scalar(
            select(db.revisions.c.data).filter_by(
                mission=job["mission"], version=job["version"]
            )
        )
        try:
            with c.begin_nested():
                c.execute(
                    insert(db.awards).values(
                        **key,
                        xp=revision["xp"],
                        created=now,
                        review_due=now + 86400 * 2,
                        reviews=0,
                    )
                )
        except IntegrityError:
            row = c.execute(select(db.awards).filter_by(**key)).mappings().one()
            # Multiple submissions in one practice session do not postpone a scheduled review.
            if row["review_due"] <= now:
                c.execute(
                    update(db.awards)
                    .filter_by(**key)
                    .values(
                        reviews=row["reviews"] + 1,
                        review_due=now + 86400 * min(30, 4 * (row["reviews"] + 1)),
                    )
                )


def once():
    now = time.time()
    with db.engine.begin() as c:
        c.execute(
            update(db.jobs)
            .where(db.jobs.c.state == "running", db.jobs.c.started < now - 180)
            .values(
                state="done",
                result={
                    "passed": False,
                    "feedback": "Worker interrupted. Please retry.",
                    "frames": [],
                    "tests": [],
                    "output": "",
                },
            )
        )
        job = (
            c.execute(
                select(db.jobs)
                .where(db.jobs.c.state == "queued")
                .order_by(db.jobs.c.created)
                .limit(1)
            )
            .mappings()
            .first()
        )
        if not job:
            return False
        changed = c.execute(
            update(db.jobs)
            .where(db.jobs.c.id == job["id"], db.jobs.c.state == "queued")
            .values(state="running", started=now)
        )
        if not changed.rowcount:
            return True
        m = c.scalar(
            select(db.revisions.c.data).filter_by(
                mission=job["mission"], version=job["version"]
            )
        )
    result = execute_payload(
        {"mission": m, "code": job["code"], "submit": job["submit"]}, db.jobs, job["id"]
    )
    if result is not None:
        finish(job, result)
    return True


def execute_payload(request, table, jid):
    env = {
        k: v
        for k, v in os.environ.items()
        if k.upper()
        in {
            "PATH",
            "SYSTEMROOT",
            "WINDIR",
            "TEMP",
            "TMP",
            "TMPDIR",
            "LANG",
            "CODEVERSE_NATIVE",
            "CODEVERSE_RUNNER_IMAGE",
            "PROGRAMDATA",
            "DOCKER_HOST",
            "HOME",
            "USERPROFILE",
            "LOCALAPPDATA",
        }
    }
    env["PYTHONIOENCODING"] = "utf-8"
    payload = json.dumps(request)
    proc = subprocess.Popen(
        [sys.executable, "-m", "backend.runtime"],
        cwd=db.ROOT,
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    deadline = time.monotonic() + (80 if env.get("CODEVERSE_NATIVE") == "1" else 16)
    try:
        while True:
            try:
                output, _ = proc.communicate(payload, timeout=0.3)
                break
            except subprocess.TimeoutExpired:
                payload = None
                with db.engine.connect() as c:
                    if (
                        c.scalar(select(table.c.state).where(table.c.id == jid))
                        != "running"
                    ):
                        return None
                if time.monotonic() > deadline:
                    raise TimeoutError()
        result = json.loads(output) if proc.returncode == 0 else {}
        if "passed" not in result:
            raise RuntimeError()
    except (ValueError, TimeoutError, RuntimeError):
        result = {
            "passed": False,
            "feedback": "The execution worker stopped or exceeded its time limit. Try a smaller program.",
            "output": "",
            "frames": [],
            "tests": [],
        }
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.communicate()
    return result


def preview_once():
    with db.engine.begin() as c:
        job = (
            c.execute(
                select(db.previews)
                .filter_by(state="queued")
                .order_by(db.previews.c.created)
                .limit(1)
            )
            .mappings()
            .first()
        )
        if not job:
            return False
        if not c.execute(
            update(db.previews)
            .filter_by(id=job["id"], state="queued")
            .values(state="running", started=time.time())
        ).rowcount:
            return True
    result = execute_payload(job["payload"], db.previews, job["id"])
    if result is not None:
        with db.engine.begin() as c:
            c.execute(
                update(db.previews)
                .filter_by(id=job["id"], state="running")
                .values(state="done", result=result)
            )
    return True


def main():
    stopped = threading.Event()
    if "--parent-pipe" in sys.argv:

        def watch_parent():
            sys.stdin.buffer.read(1)
            stopped.set()

        threading.Thread(target=watch_parent, daemon=True).start()
    while not stopped.is_set():
        if not preview_once() and not once():
            stopped.wait(0.18)


if __name__ == "__main__":
    main()
