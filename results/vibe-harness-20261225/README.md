# Mistral Vibe (Mistral's coding-agent harness) with the local models (2026-12-25)

Mistral published better coding-agent scores for its models (Artificial Analysis Coding Agent Index: Nano 31 -> 42,
Flash 43 -> 47) "with a better harness for Vibe". The harness is **Mistral Vibe**, Mistral's open-source coding agent
for the terminal (Apache-2.0, https://github.com/mistralai/mistral-vibe). It is installed on this PC and set up to
drive the model that is loaded in the Launcher.

Which Vibe version carries the improvement is not stated in the release notes that were read (3.2.5 to 3.2.9); the
installed one is the latest, **3.2.9**, released 2026-12-23.

## Install

The official command, with every folder kept inside `D:\Vibe` (nothing on C:, nothing added to PATH):

```
set UV_TOOL_DIR=D:\Vibe\tools
set UV_TOOL_BIN_DIR=D:\Vibe\bin
set UV_PYTHON_INSTALL_DIR=D:\Vibe\python
uv tool install --python 3.14 mistral-vibe
```

About 360 MB: the program with its packages (276 MB) and its own Python 3.14 (64 MB).

## Setup (`config.toml`, `vibe.cmd`)

- `vibe.cmd` sets `VIBE_HOME=D:\Vibe\home` and starts `D:\Vibe\bin\vibe.exe`, so settings and logs stay in `D:\Vibe`.
- One provider: the Launcher's model port, `http://127.0.0.1:8900/v1`, OpenAI style, no key.
- The Launcher answers with whatever model is loaded and accepts any model name, so the three model entries differ
  only in the context length Vibe plans for: `nemochonk` (524,288, the default), `muse` (307,200), `local` (262,144).
- Telemetry and update checks off, the `web_search` tool (it calls Mistral's service) disabled. No Mistral account.

Checked on the Launcher's port before the install: no key needed, token counts arrive in streamed replies, tool calls
come back in the OpenAI form.

## Two runs without the chat screen (`vibe -p`)

| Model loaded in the Launcher | Task | Result | Time | Steps | Tokens in / out | Writes, tok/s |
|---|---|---|---|---|---|---|
| Muse INT4 (default option) | write `fib.py` | file correct | 43 s | 2 | 19,131 / 289 | 111 in the accuracy test |
| NemoChonk Q3 (GSQ-RCO IQ3_XXS) | find and fix two bugs in `task/calc.before.py`, run the test | both bugs fixed, it ran `python test_calc.py` itself, all tests pass (checked again by hand) | 120 s | 9 | 96,055 / 1,889 | 95 in the accuracy test |

The NemoChonk run used `--approval-policy smart-approve`, so Vibe could run the test command; the Muse run used the
default policy, which only lets it edit files. Records: `run-muse-fib.json`, `run-nemochonk-bugfix.json`.

This shows the harness works with the local models. It is not a benchmark: one small task each, no comparison with
another harness, and no run of the Artificial Analysis tasks.

## Files

`config.toml`, `vibe.cmd`, `README.txt` (the note left in `D:\Vibe`), `task/` (the bug-fixing task before and after),
`run-*.json`.
