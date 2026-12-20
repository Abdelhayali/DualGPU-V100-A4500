"""Re-run single hard-suite questions by name (or by words of the question), several times each, with the suite's own checks.

  python rerun_tasks.py --port 8899 --reps 3 --label <name> --out <file.json> intervals "Tom is twice"
Prints one line per answer (right / wrong, tokens, tok/s) and writes every answer (reply + error) to --out.
"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_eval_hard as E
H = E.H
LISTS = {"coding": "CODING", "reasoning": "REASONING", "ifeval": "IFEVAL", "search": "SEARCH", "agent": "AGENT", "vision": "VISION", "longctx": "LONGCTX"}
def key(item):
    if isinstance(item, dict): return " ".join(str(v) for v in item.values() if isinstance(v, str))[:400]
    return str(item[0])
ap = argparse.ArgumentParser()
ap.add_argument("--port", type=int, default=8899)
ap.add_argument("--reps", type=int, default=3)
ap.add_argument("--label", default="rerun")
ap.add_argument("--out", required=True)
ap.add_argument("tasks", nargs="+")
a = ap.parse_args()
orig = {c: list(getattr(H, n)) for c, n in LISTS.items()}
log = E.ProgressLog()
for cat, name in LISTS.items():
    pick = [it for it in orig[cat] if any(t == key(it) or t in key(it) for t in a.tasks)]
    if not pick: continue
    setattr(H, name, pick)
    for r in range(a.reps):
        print(f"-- {cat}: {', '.join(key(p)[:40] for p in pick)} (run {r + 1} of {a.reps})", flush=True)
        E.CATS[cat](a.port, log)
    setattr(H, name, orig[cat])
right = sum(1 for x in log if x.get("ok")); n = sum(1 for x in log if "ok" in x)
print(f"  {a.label}: {right} of {n} right", flush=True)
Path(a.out).write_text(json.dumps({"label": a.label, "tasks": a.tasks, "reps": a.reps, "log": list(log)}, indent=1), encoding="utf-8")
