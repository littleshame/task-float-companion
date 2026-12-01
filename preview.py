"""Run the floating window on its own, with demo tasks.

    python preview.py            # demo tasks; Ctrl+C ends it
    python preview.py 5          # close after 5 seconds

Normally the window is driven by the task-float plugin over stdin. This script
spawns `companion.py`, feeds it one demo snapshot, then keeps the pipe open so
the window does not see EOF and close immediately.
"""

import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def demo_state():
    now = int(time.time() * 1000)
    return {
        "type": "state",
        "tasks": [
            {
                "id": "demo-done",
                "title": "刚刚完成的任务（排在最前）",
                "status": "done",
                "startedAt": now - 132000,
                "completedAt": now - 3000,
                "workspace": "demo",
            },
            {
                "id": "demo-waiting",
                "title": "等待你确认的任务",
                "status": "waiting",
                "startedAt": now - 88000,
                "completedAt": None,
                "workspace": "demo",
            },
            {
                "id": "demo-running",
                "title": "仍在运行的任务",
                "status": "running",
                "startedAt": now - 45000,
                "completedAt": None,
                "workspace": "demo",
            },
        ],
    }


def pump(stream):
    """Print the window's protocol messages as they arrive."""
    for raw in iter(stream.readline, b""):
        line = raw.decode("utf-8", "replace").strip()
        if line:
            print("companion:", line)


def main():
    limit = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    proc = subprocess.Popen(
        [sys.executable, str(HERE / "companion.py")],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        cwd=str(HERE),
        env=env,
    )
    threading.Thread(target=pump, args=(proc.stdout,), daemon=True).start()
    proc.stdin.write((json.dumps(demo_state(), ensure_ascii=False) + "\n").encode("utf-8"))
    proc.stdin.flush()
    started = time.monotonic()
    try:
        while proc.poll() is None:
            if limit and time.monotonic() - started >= limit:
                break
            time.sleep(0.1)
    except KeyboardInterrupt:
        pass
    finally:
        if proc.poll() is None:
            try:
                proc.stdin.close()
            except OSError:
                pass
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
