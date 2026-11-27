#!/usr/bin/env python3
"""Live monitor for a kucluk-dev run: prints one status line per second.

Usage: python3 monitor.py [run-dir]
With no argument it watches the newest directory under runs/.
A human watches without touching the run.
"""

import json
import sys
import time
from pathlib import Path

STATE_LABEL = {
    "running": "RUNNING",
    "done": "DONE",
    "failed": "FAILED",
    "halted": "HALTED",
}


def load(run_dir):
    p = Path(run_dir) / "status.json"
    if not p.exists():
        return None
    return json.loads(p.read_text())


def main():
    if len(sys.argv) > 1:
        run_dir = Path(sys.argv[1])
    else:
        runs = sorted(Path("runs").glob("*"), key=lambda p: p.stat().st_mtime)
        if not runs:
            print("no runs found under runs/")
            return 1
        run_dir = runs[-1]
    print(f"monitoring {run_dir} (Ctrl-C to stop watching; the run continues)")
    while True:
        st = load(run_dir)
        if st is None:
            print("waiting for status.json ...", flush=True)
        else:
            label = STATE_LABEL.get(st.get("state", "?"), st.get("state"))
            print(f"[{label}] step {st.get('step')}/{st.get('max_steps')} | "
                  f"action: {st.get('action')} | elapsed {st.get('elapsed_s')}s | "
                  f"tools {st.get('tool_calls')} | refusals "
                  f"{st.get('policy_refusals')} | injections blocked "
                  f"{st.get('injections_blocked')} | verify: "
                  f"{st.get('verification')}", flush=True)
            if st.get("state") in ("done", "failed", "halted"):
                break
        time.sleep(1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
