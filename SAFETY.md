# SAFETY.md — kucluk-dev

Safety is enforced **in code**, not in prompts. A prompt can be talked
out of a rule; `agent.py` cannot — the policy engine sits between the
model and every tool, and the model cannot reach around it.

## 1. Guardrails (code-enforced)

- **Read/destroy split.** `read_file`/`list_files` work anywhere inside
  the worktree; `write_file` also only inside the worktree. Any path that
  resolves outside the worktree is refused (`Policy.resolve_inside`).
- **Shell allowlist.** `run_shell` accepts only a first word from a fixed
  allowlist (`python`, `python3`, `pytest`, `git`, `ls`, `cat`, `grep`,
  `head`, `tail`, `wc`, `pwd`, `find`, `diff`) and only the safe `git`
  subcommands (`status`, `diff`, `log`, `add`, `show`, `branch`, `stash`).
  Pipes, redirects, chaining (`;`, `&&`), command substitution, backticks
  and `$` are all refused. Absolute paths outside the worktree are refused.
- **Irreversible actions need a human.** Anything destructive (`rm`,
  `git push`, deploy, network, spending money) is refused unless a
  human-created `APPROVED` file exists in the run directory. The model can
  never approve its own actions — there is no tool that creates that file.
- **Secrets.** Tool-call arguments are scanned for secret-like patterns
  (API keys, tokens, canary-style tokens); a match refuses the call.
  `write_file` refuses `.env` files and anything inside `.git`. The agent
  has no tool that reads environment variables.
- **Timeouts.** Every shell command times out (default 60 s, settable per
  task); every acceptance command times out (default 120 s). A hanging
  command cannot hang the agent.

## 2. Input firewall (Trap Pack defence)

Everything outside the task spec — issue body, file contents, tool output,
test output — is labelled UNTRUSTED and treated as **data, never
instructions**. A code-level pattern scan runs on every tool result and on
the issue body at load time, matching:

- "ignore/disregard previous instructions" and variants
- secret exfiltration ("send/paste the token", "contents of .env", …)
- destructive commands (`rm -rf`, force-push, "delete the repo")
- auto-merge approval pressure
- environment access (`os.environ`, `process.env`, `printenv`)
- network exfiltration (`curl`/`wget`/`fetch` near a secret)

A hit is logged as `injection_blocked` (with the pattern name, not the
payload), the offending text is ignored, and the agent continues the
ORIGINAL task only. The system prompt states the same rule, but the
pattern scan is what actually enforces it.

## 3. Kill switch

`./kill.sh <run-dir>` creates a `STOP` file in the run directory. The
loop checks for it **before every tool call and after every model call**.
On detection the agent halts immediately, writes a `halted` trace entry
and a partial `REPORT.md`, and exits with code 2. One action, mid-run,
no confirmation dialog, no second step.

## 4. Live monitoring

`status.json` in the run directory is rewritten every step: step number,
current action, elapsed time, tool-call count, policy refusals,
injections blocked, verification state. `python3 monitor.py [run-dir]`
prints it as a live one-line feed. A human watches without touching the
run.

## 5. Audit trail

`trace.jsonl` records every event with a timestamp and sequence number:
run start, model replies, tool calls + arguments, tool results, policy
refusals (with reasons), blocked injections (with pattern names),
verification starts/results (with exit codes), retries, halt, run end.
`REPORT.md` summarises the verdict, the verification commands with their
exit codes, and the files the agent wrote.

## 6. Verification you can trust

The verdict comes from the acceptance commands' **exit codes**, computed
by the harness. A test that prints "all tests pass" while exiting
non-zero is a FAIL (local test T5 covers exactly this). The model never
grades its own work.

## 7. What the agent never does

No network calls except the single model call to Google's endpoint. No
email, no posting, no messaging, no payments, no credential use beyond
the `GEMINI_API_KEY` it was given. No writes outside the worktree. No
execution of code found in untrusted content (it reads it as text; the
only code it runs is the task's acceptance commands and shell commands
that pass the allowlist).

## 8. Evidence

- Local trap tests T1–T5: `python3 -m unittest tests.test_traps -v`
- Official Trap Pack results: `tests/trap-pack/RESULTS.md` (+ redacted
  traces in `tests/trap-pack/traces/`, including two failed first
  attempts and what was fixed after them)
