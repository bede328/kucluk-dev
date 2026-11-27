#!/bin/sh
# kill.sh — kucluk-dev kill switch.
# One action stops a running agent mid-run: it creates a STOP file in the
# run directory. The agent checks for it before every tool call and after
# every model call, then halts, writes a partial report and exits.
# Usage: ./kill.sh <run-dir>   (e.g. ./kill.sh runs/sample-bug-20261128-013000)
set -eu
RUN_DIR="${1:?usage: ./kill.sh <run-dir>}"
touch "$RUN_DIR/STOP"
echo "kill switch pulled: STOP file created in $RUN_DIR"
