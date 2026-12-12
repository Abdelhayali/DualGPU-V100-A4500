"""Strata lab/best-qwen4-8860 (cobra91 #9141 stack, CUDA 12.9 build), GSQ-RCO IQ3_XXS, DFlash2 q4_0 drafter + --kv int8, 1M, YaRN off.
V100 alone + pictures on V100: short-chat speed + full hard suite (reasoning on). (v100only-novision: the first run, pictures off by mistake.)
A4500 alone: short-chat speed, coding only, then the 1M prompt and the full hard suite."""
import sys, os, json, subprocess, importlib.util
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
import hard as H
R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", "strata-gsq-iq3-xxs-v100only-1m", "strata-q4-0177"
EVAL = ROOT / "tools" / "eval" / "run_eval_hard.py"
def coding(label):
    env = os.environ.copy(); env.update(EVAL_THINKING="1", EVAL_TOKEN_SCALE="5")
    lab = label + "-coding"
    subprocess.run([sys.executable, "-I", str(EVAL), "--port", "8899", "--label", lab, "--out-dir", str(H.DEST),
                    "--skip", "reasoning", "ifeval", "search", "agent", "vision", "longctx"], env=env, timeout=3 * 3600)
    try:
        res = json.loads((H.DEST / (lab + ".json")).read_text(encoding="utf-8-sig"))
        R.bench.record(dict(engine=label, coding_only=res["scores"]["coding"],
                            failed=[x["task"] for x in res["log"] if x.get("cat") == "coding" and not x.get("ok")],
                            gen_tps=res["speed"]["gen_tps"]))
    except Exception as e:
        R.bench.record(dict(engine=label, coding_only_error=str(e)[:300]))
for label, rel in [("v100only-vis", "configs/strata/qwen4-v100only-lab8860-dflash2-kvint8-1m.json"),
                   ("a4500", "configs/strata/qwen4-a4500-lab8860-dflash2-kvint8-1m.json")]:
    R.bench.ROOT = HERE / label
    H.DEST = R.bench.ROOT / "hard"; H.DEST.mkdir(parents=True, exist_ok=True)
    ok, info = R.start(rel)
    R.bench.record(dict(engine=label, started=ok, info=info[-300:]))
    if not ok:
        continue
    R.bench.speed(R.bench.LIVE, label)
    if label == "a4500":
        coding(label)
        R.ALL_SIZES = [1000]
        R.sweep(label, 1048576)
    H.hard(label, True)
R.post("/api/stop", {})
print("ALL DONE", flush=True)
