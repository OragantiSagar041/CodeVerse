"""Entrypoint inside a disposable gVisor sandbox. Source never leaves /work."""

import json
import os
import resource
import signal
import subprocess
import sys
from pathlib import Path


def limits():
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_FSIZE, (8 * 1024 * 1024, 8 * 1024 * 1024))
    resource.setrlimit(resource.RLIMIT_CPU, (8, 9))


def command(argv, stdin, seconds):
    with open("/work/output", "w+b") as out, open("/work/error", "w+b") as err:
        child = subprocess.Popen(
            argv,
            stdin=subprocess.PIPE,
            stdout=out,
            stderr=err,
            start_new_session=True,
            preexec_fn=limits,
            env={
                "PATH": "/usr/local/bin:/usr/bin:/bin",
                "HOME": "/work",
                "LANG": "C.UTF-8",
            },
        )
        try:
            child.communicate(stdin.encode(), timeout=seconds)
        except subprocess.TimeoutExpired:
            raise ValueError("Worker time limit reached. Check your loops.")
        finally:
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        out.seek(0)
        err.seek(0)
        output = out.read(8193)
        errors = err.read(8193)
        if len(output) > 8192 or len(errors) > 8192:
            raise ValueError("Output limit exceeded.")
        if child.returncode:
            raise ValueError(
                errors.decode(errors="replace")[:1800] or "Program ended with an error."
            )
        return output.decode(errors="replace")


def main():
    os.chdir("/work")
    req = json.loads(sys.stdin.buffer.read(60000))
    lang = req["language"]
    inputs = req["input"]
    java_opts = [
        "-XX:ActiveProcessorCount=1",
        "-XX:+UseSerialGC",
        "-Xms8m",
        "-Xmx80m",
        "-XX:MaxMetaspaceSize=80m",
        "-Xss512k",
    ]
    commands = {
        "c": ("main.c", ["gcc", "-std=c17", "main.c", "-o", "app"], ["./app"]),
        "cpp": ("main.cpp", ["g++", "-std=c++20", "main.cpp", "-o", "app"], ["./app"]),
        "java": (
            "Main.java",
            ["javac", "-J-XX:ActiveProcessorCount=1", "-J-Xmx96m", "Main.java"],
            ["java", *java_opts, "-cp", ".", "Main", *inputs.split()],
        ),
        "python": ("main.py", None, ["python3", "-I", "main.py"]),
        "javascript": ("main.js", None, ["node", "--max-old-space-size=64", "main.js"]),
    }
    fname, compiler, runtime = commands[lang]
    source = req["source"]
    if lang == "javascript":
        source = "const input = " + json.dumps(inputs) + ";\n" + source
    Path(fname).write_text(source, encoding="utf-8")
    if compiler:
        command(compiler, "", 9)
    return command(runtime, inputs + "\n", 3)


if __name__ == "__main__":
    try:
        print(json.dumps({"output": main()}))
    except Exception as e:
        print(json.dumps({"error": str(e)[:1800]}))
