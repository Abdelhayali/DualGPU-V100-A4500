Mistral Vibe on this PC
=======================

What it is
  Mistral's own coding agent for the terminal (the "harness" behind their Artificial Analysis coding-agent scores).
  Open source, Apache-2.0: https://github.com/mistralai/mistral-vibe
  Installed here: version 3.2.9 (2026-12-25), with the official command
      uv tool install --python 3.14 mistral-vibe
  Everything is inside this folder (D:\Vibe): the program (tools\, bin\), its own Python 3.14 (python\), its settings
  and logs (home\). Nothing was added to PATH and nothing was put on C:.

How it is set up
  It talks to the model that is loaded in the Launcher (http://127.0.0.1:8900), not to Mistral's cloud.
  No Mistral account or key is needed. Telemetry, update checks and the web-search tool (which would call Mistral's
  service) are switched off in home\config.toml.

Start it
  1. Load a model in the Launcher (NemoChonk is the Mistral model this harness was tuned for).
  2. Open a terminal in the project folder you want it to work on and run:
         D:\Vibe\vibe.cmd
     One task without the chat screen:
         D:\Vibe\vibe.cmd -p "your task" --trust

Which model
  The Launcher answers with whatever model is loaded. The three names in home\config.toml only tell Vibe how long a
  conversation may get before it shortens it:
      nemochonk  (512K, the default)      muse  (300K)      local  (262K, safe for any model)
  Pick one with   D:\Vibe\vibe.cmd --model muse   or with /model inside Vibe.

Safety
  Vibe asks before it runs a shell command (file edits are accepted without asking). --auto-approve switches the
  questions off; use that only in a folder where nothing can be harmed.

Update
  Close Vibe, then in a terminal:
      set UV_TOOL_DIR=D:\Vibe\tools& set UV_TOOL_BIN_DIR=D:\Vibe\bin& set UV_PYTHON_INSTALL_DIR=D:\Vibe\python& uv tool install --force --python 3.14 mistral-vibe

Remove
  Delete the folder D:\Vibe.
