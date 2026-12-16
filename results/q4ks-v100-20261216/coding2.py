"""Coding (16 tasks, reasoning on, token scale 5) on Q4_K_S + BF16 table, V100 alone, 1M, pictures off, learned profile:
which engine option lowers coding. bf16kv: STRATA_DENSE_BF16_Q8=0 keeps the file's BF16 attn_k/attn_v (the engine made them Q8_0);
kvfp16: --kv fp16 instead of int8. Usage: python -I coding2.py label [label ...]"""
import json, os, subprocess, sys
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", "strata-lab-dflash2-v100only-1m", "strata-q4-0177"
R.bench.ROOT = HERE
EVAL = ROOT / "tools" / "eval" / "run_eval_hard.py"
env = os.environ.copy(); env.update(EVAL_THINKING="1", EVAL_TOKEN_SCALE="5")
SKIP = ["reasoning", "ifeval", "search", "agent", "vision", "longctx"]
BASE = json.loads((HERE / "cfg" / "prof.json").read_text(encoding="utf-8"))

def make(bf16kv=False, kv="int8", nodraft=False):
    c = json.loads(json.dumps(BASE))
    a = c["args"]
    a[a.index("--kv") + 1] = kv
    if nodraft:   # plain decode: no DFlash2 drafter, no speculative windows
        c.pop("dflash2", None); c["drafting"] = "none"
        for f, v in (("--spec", True), ("--draft-conf", True), ("--mtp-draft-vocab", True)):
            if f in a:
                i = a.index(f); del a[i:i + 2]
        a += ["--spec", "2"]
        c["user_args"] = ["--spec", "2"]
    if bf16kv:
        c.setdefault("env", {})["STRATA_DENSE_BF16_Q8"] = "0"
    return c

ALL = {"bf16kv": make(True), "kvfp16": make(kv="fp16"), "bf16kv-kvfp16": make(True, "fp16"), "nodraft": make(nodraft=True), "mtp-s4-q4": json.loads((HERE / "cfg" / "mtp-s4-q4.json").read_text(encoding="utf-8"))}
for label in sys.argv[1:]:
    p = HERE / "cfg" / f"code-{label}.json"
    p.write_text(json.dumps(ALL[label], indent=1), encoding="utf-8")
    ok, info = R.start(str(p).replace("\\", "/"))
    print(label, "started" if ok else "FAILED " + info[-300:], flush=True)
    if not ok:
        continue
    name = "coding-q4ks-" + label
    subprocess.run([sys.executable, "-I", str(EVAL), "--port", "8899", "--label", name, "--out-dir", str(HERE / "hard"),
                    "--skip", *SKIP], env=env, timeout=3 * 3600)
    res = json.loads((HERE / "hard" / (name + ".json")).read_text(encoding="utf-8-sig"))
    failed = [x.get("task", x.get("error")) for x in res["log"] if not x.get("ok") or x.get("ok") == "False"]
    R.bench.record(dict(test=name, scores=res["scores"], gen_tps=res["speed"]["gen_tps"], failed=failed))
    print("RESULT", name, res["scores"]["coding"], res["speed"]["gen_tps"], failed, flush=True)
R.post("/api/stop", {})
print("ALL DONE", flush=True)
