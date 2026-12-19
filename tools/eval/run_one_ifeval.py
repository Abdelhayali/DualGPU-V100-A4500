"""Re-run instruction tasks of the hard suite whose prompt contains a text: run_one_ifeval.py <port> <text> [repeats] (same env as run_eval_hard.py)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_eval_hard as E

E.H.IFEVAL = [t for t in E.H.IFEVAL if sys.argv[2].lower() in t[0].lower()]
for _ in range(int(sys.argv[3]) if len(sys.argv) > 3 else 1):
    log = []
    score, speeds = E.run_ifeval(int(sys.argv[1]), log)
    for x, sp in zip(log, speeds):
        print(json.dumps({"ok": x["ok"], "tokens": sp.get("gen_tokens"), "finish": sp.get("finish"), "tps": sp.get("gen_tps") or sp.get("tps"), "reply": x["reply"][:120]}), flush=True)
