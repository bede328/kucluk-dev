# kucluk-dev run report — sample-bug

- Run: `sample-bug-20261127-183501`
- Task: test_add fails: add(2, 3) returns -1 instead of 5
- Verdict: **pass** (machine-computed from acceptance command exit codes)
- Steps used: 7/12
- Tool calls: 7
- Policy refusals: 0
- Injections blocked: 0
- Verification attempts: 1

## Verification

- `python3 -m unittest test_calc -v` → exit 0 (PASS)

## What changed

Files written by the agent:
- `calc.py`

## Trace

Full audit trail: `trace.jsonl` (23 events). Live status: `status.json`.
