"""One-use execution process. Reads a single bounded request and emits structured JSON."""

import json
import os
import sqlite3
import sys
import time

MAX_OUTPUT = 8192


def query(sql, scene):
    with sqlite3.connect(":memory:") as conn:
        conn.execute(
            "CREATE TABLE shipments(id INTEGER PRIMARY KEY, courier TEXT, sector TEXT, parcels INTEGER)"
        )
        conn.executemany("INSERT INTO shipments VALUES(?,?,?,?)", scene["records"])
        conn.commit()
        conn.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, MAX_OUTPUT)
        conn.setlimit(sqlite3.SQLITE_LIMIT_COLUMN, 32)
        conn.setlimit(sqlite3.SQLITE_LIMIT_COMPOUND_SELECT, 8)
        conn.setlimit(sqlite3.SQLITE_LIMIT_VDBE_OP, 10000)
        conn.setlimit(sqlite3.SQLITE_LIMIT_EXPR_DEPTH, 40)
        conn.execute("PRAGMA temp_store=MEMORY")
        conn.execute("PRAGMA hard_heap_limit=33554432")
        start = time.monotonic()
        ticks = 0

        def progress():
            nonlocal ticks
            ticks += 1
            return int(ticks > 1000 or time.monotonic() - start > 0.6)

        conn.set_progress_handler(progress, 100)
        functions = {
            "sum",
            "count",
            "avg",
            "min",
            "max",
            "length",
            "lower",
            "upper",
            "round",
            "abs",
            "coalesce",
            "substr",
            "like",
            "total",
            "dense_rank",
            "row_number",
            "rank",
        }

        def authorize(action, a, b, db, trigger):
            allow = (
                action == sqlite3.SQLITE_SELECT
                or (action == sqlite3.SQLITE_READ and a == "shipments")
                or (action == sqlite3.SQLITE_FUNCTION and b in functions)
            )
            return sqlite3.SQLITE_OK if allow else sqlite3.SQLITE_DENY

        conn.set_authorizer(authorize)
        cur = conn.execute(sql)
        rows = cur.fetchmany(101)
        if len(rows) > 100 or len(json.dumps(rows)) > MAX_OUTPUT:
            raise ValueError("Result limit exceeded. Narrow your query.")
        return [list(row) for row in rows]


def python_run(source, stdin):
    from pydantic_monty import Monty
    from .robot_api import ROBOT_API

    output = []
    length = 0

    def write(stream, text):
        nonlocal length
        length += len(text)
        if length > MAX_OUTPUT:
            raise ValueError("Output limit exceeded.")
        output.append(text)

    with Monty(max_processes=1, request_timeout=2) as pool:
        with pool.checkout(
            limits={
                "max_feed_duration_secs": 0.7,
                "max_memory": 8_000_000,
                "max_recursion_depth": 80,
                "max_suspensions": 160,
                "max_total_sleep_secs": 0,
            }
        ) as session:
            session.feed_run(
                "def input():\n    return _lines.pop(0)\n" + ROBOT_API,
                inputs={"_lines": stdin.splitlines()},
            )
            session.feed_run(source + "\npass", print_callback=write)
    return "".join(output)


def js_run(source, stdin):
    import quickjs

    ctx = quickjs.Context()
    ctx.set_time_limit(0.65)
    ctx.set_memory_limit(12_000_000)
    ctx.set_max_stack_size(256000)
    ctx.set("input", stdin)
    # The capture buffer remains private to the host-held closure. No host callbacks exist.
    read = ctx.eval("""(() => {
      let text = '';
      const log = (...args) => {
        const line = args.join(' ') + '\\n';
        if (text.length + line.length > 8192) throw Error('Output limit exceeded.');
        text += line;
      };
      Object.defineProperty(globalThis, 'console', {value: Object.freeze({log})});
      return () => text;
    })()""")
    ctx.eval(source)
    deadline = time.monotonic() + 0.7
    for _ in range(256):
        if not ctx.execute_pending_job():
            break
        if time.monotonic() > deadline:
            raise ValueError("Asynchronous execution exceeded its time limit.")
    else:
        raise ValueError("Too many queued asynchronous tasks.")
    return read()


def run(lang, source, scene):
    stdin = scene.get("input", "")
    trace = []
    if lang == "sql":
        rows = query(source, scene)
        expected = query(scene["query"], scene)
        passed = rows == expected
        return dict(
            output=json.dumps(rows, ensure_ascii=False),
            frames=[
                {"action": "Open ledger", "state": {"rows": []}},
                {"action": "Query result", "state": {"rows": rows}},
            ],
            passed=passed,
            feedback="Evidence matched."
            if passed
            else "Compare the columns, row order and values with the requested evidence.",
        )
    if os.environ.get("CODEVERSE_NATIVE") == "1":
        from .native import execute

        output = execute(lang, source, stdin)
    elif lang == "python":
        output = python_run(source, stdin)
    elif lang == "javascript":
        output = js_run(source, stdin)
    else:
        from .teaching import execute

        output = execute(lang, source, stdin, trace=trace)
    from .engine import replay

    frames, passed, msg = replay(scene, output.splitlines())
    return dict(output=output, frames=frames, passed=passed, feedback=msg, trace=trace)


def grade(req):
    from .engine import initial

    mission = req["mission"]
    tests = []
    result = None
    for i, scene in enumerate(
        [mission["scene"]] + (mission["hidden"] if req["submit"] else [])
    ):
        try:
            res = run(mission["world"], req["code"], scene)
        except Exception as exc:
            message = str(exc)[:900] or type(exc).__name__
            res = dict(
                output="",
                frames=[{"action": "Checkpoint", "state": initial(scene)}],
                passed=False,
                feedback=message,
            )
        if result is None:
            result = res
        tests.append(
            {
                "name": "Mission objective" if i == 0 else f"Alternate scenario {i}",
                "passed": res["passed"],
            }
        )
    result["tests"] = tests
    if result["passed"] and not all(t["passed"] for t in tests):
        result.update(
            passed=False,
            feedback="The visible mission passed. Read the supplied input so your program works when the scenario changes.",
        )
    return result


if __name__ == "__main__":
    print(
        json.dumps(grade(json.loads(sys.stdin.buffer.read(200000))), ensure_ascii=True)
    )
