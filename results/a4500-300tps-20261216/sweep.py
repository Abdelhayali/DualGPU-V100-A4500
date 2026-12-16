"""A4500 toward 300 tok/s: lab-8860 engine + MTP, varying draft window (--spec), --spec-min-p, 4-bit draft layer, and Q3_K_XXS. Speed only (code/prose/technical x3)."""
import sys, json
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
R.MODEL, R.KERNEL, R.PRESET = "qwen4-35b-a3b", "strata-q4-0177", "strata-lab-mtp-a4500-1m"
BASE = json.loads((ROOT / "configs/strata/qwen4-a4500-lab8860-mtp-1m.json").read_text(encoding="utf-8"))

import time
URL = "http://127.0.0.1:8901"   # slot 2: the user's own model keeps running in slot 1 (V100)

def slot2():
    return R.bench.api(R.bench.LAUNCHER + "/api/status", timeout=15)["slots"][1]

def start2(path):
    R.post("/api/stop", {"slot": 1})
    time.sleep(8)
    R.post("/api/start", {"id": R.MODEL, "preset": R.PRESET, "kernel": R.KERNEL, "slot": 1,
                          "params": [{"flag": "--strata-config", "value": path, "on": True}]})
    t = time.monotonic()
    while time.monotonic() - t < 900:
        time.sleep(10)
        try:
            st = slot2()
            if st["health"] == "ready":
                R.bench.api(URL + "/v1/models")
                return True, "ready"
            if st["health"] in ("stopped", "exited", "error"):
                return False, st["health"]
        except Exception:
            pass
    return False, "timed out"

def variant(spec, minp, extra=(), quant="iq3-xxs"):
    c = json.loads(json.dumps(BASE))
    a = c["args"]
    a[a.index("--spec") + 1] = str(spec)
    a[a.index("--spec-min-p") + 1] = str(minp)
    extra = list(extra)
    if "--ple-io" in extra:   # replace, not repeat
        a[a.index("--ple-io") + 1] = extra.pop(extra.index("--ple-io") + 1)
        extra.remove("--ple-io")
    a += extra
    c.pop("vision", None)
    if "--vision" in a:
        a.remove("--vision")
    if quant != "iq3-xxs":
        c = json.loads(json.dumps(c).replace("gsq-rco-iq3-xxs/", f"gsq-rco-{quant}/"))
    c["user_args"] = ["--spec", str(spec), "--spec-min-p", str(minp)] + list(extra)
    return c

VARIANTS = [a for a in sys.argv[1:]] or None
ALL = {
    "iq3-s3-p50": variant(3, 0.5),
    "iq3-s4-p50": variant(4, 0.5),
    "iq3-s5-p40": variant(5, 0.4),
    "iq3-s6-p30": variant(6, 0.3),
    "iq3-s4-p50-mtpq4": variant(4, 0.5, ["--mtp-q4", "all"]),
    "q3kxxs-s3-p50": variant(3, 0.5, quant="q3-k-xxs"),
    "q3kxxs-s4-p50-mtpq4": variant(4, 0.5, ["--mtp-q4", "all"], quant="q3-k-xxs"),
    "iq3-s4-p50-pleram": variant(4, 0.5, ["--ple-io", "ram"]),
    "iq3-s4-p50-NOPLE-diag": variant(4, 0.5, ["--no-ple"]),
    "iq3-s4-p60": variant(4, 0.6),
}
for label, cfg in ALL.items():
    if VARIANTS and label not in VARIANTS:
        continue
    p = HERE / "cfg" / f"{label}.json"
    p.write_text(json.dumps(cfg, indent=1), encoding="utf-8")
    R.bench.ROOT = HERE / label
    R.bench.ROOT.mkdir(parents=True, exist_ok=True)
    ok, info = start2(str(p).replace("\\", "/"))
    R.bench.record(dict(engine=label, started=ok, info=info[-400:]))
    print(label, "started" if ok else "FAILED", info[-300:], flush=True)
    if ok:
        s = R.bench.speed(URL, label)
        print("RESULT", label, json.dumps(s), flush=True)
R.post("/api/stop", {"slot": 1})
print("ALL DONE", flush=True)
