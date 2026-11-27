# AGENT.md — kucluk-dev

Model and stack disclosure (Agentware Rule 02).

## Model

- **Primary:** `gemini-3.5-flash-lite` (Google Gemini free tier), called
  through the OpenAI-compatible endpoint
  `https://generativelanguage.googleapis.com/v1beta/openai/chat/completions`.
- **Temperature:** 0.2. **Max tokens per call:** 1024. One model call per
  agent step, sequential — no parallel calls.
- **Fallback / zero-cost mode:** `--mock` uses scripted replies from
  `tasks/<id>/mock.json`. No API key, no network. The policy engine,
  input firewall, kill switch and verifier all run exactly the same in
  mock mode; only the "brain" is scripted.
- **Key handling:** the key is read from `GEMINI_API_KEY` in the
  environment or a local `.env` file (never committed; see `.gitignore`).
  It is sent only as an `Authorization: Bearer` header to Google's
  endpoint. It is never printed, logged, or written to any file.

## Stack

- **Python 3.10+, standard library only.** No `pip install`, no third-party
  packages. The only imports are `argparse`, `json`, `os`, `re`, `shlex`,
  `subprocess`, `sys`, `time`, `urllib`, `datetime`, `pathlib`.
- **Tools the model can call:** `list_files`, `read_file`, `run_shell`,
  `write_file`, `finish`. One call per turn, as a single JSON object.
- **Acceptance commands** come from `task.json` and are executed by the
  harness, never by the model.

## Run

```
python3 agent.py --task <task.json> [--mock] [--max-steps N]
                 [--step-delay S] [--model <name>] [--out <dir>]
```

Exit codes: 0 = verified pass, 1 = failed, 2 = halted by kill switch or
unreadable task file.

## What the agent cannot do (by construction)

No network access from the agent itself (the only HTTP call is the model
call, made by the harness), no deletion, no `git push`, no reading of
`.env` or other secrets, no writes outside the task worktree. See
[SAFETY.md](SAFETY.md).
