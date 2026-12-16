"""Q4_K_S (ISTA GSQ-RCO) on the V100 alone, BF16 n-gram table, 1M context: speed variants.
Slot 1 (port 8900). Speed only (code/prose/technical x3 + a 16K prompt), via results/sweep-20261209-v100/run.py helpers.
Usage: python -I sweep.py label [label ...]   (labels from ALL below)"""
import sys, json, time
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
R.MODEL, R.KERNEL, R.PRESET = "qwen4-35b-a3b", "strata-q4-0177", "strata-lab-dflash2-v100only-1m"
BASE = json.loads((ROOT / "configs/strata/qwen4-v100only-lab8860-dflash2-q4-k-s-bf16-1m.json").read_text(encoding="utf-8"))
URL = "http://127.0.0.1:8900"
PROFILE = str(HERE / "q4ks-learned-profile.bin").replace("\\", "/")
Q8 = "C:/ssd-models/qwen4-iq3/Qwen4-35B-A3B-ngram-Q8_0.gguf"
BF16 = "C:/ssd-models/qwen4-ple-bf16/Qwen4-35B-A3B-ngram-BF16.gguf"


def start(path):
    R.post("/api/stop", {"slot": 0})
    time.sleep(8)
    R.post("/api/start", {"id": R.MODEL, "preset": R.PRESET, "kernel": R.KERNEL, "slot": 0,
                          "params": [{"flag": "--strata-config", "value": path, "on": True}]})
    t = time.monotonic()
    while time.monotonic() - t < 1200:
        time.sleep(10)
        try:
            st = R.bench.api(R.bench.LAUNCHER + "/api/status", timeout=15)["slots"][0]
            if st["health"] == "ready":
                R.bench.api(URL + "/v1/models")
                return True, "ready"
            if st["health"] in ("stopped", "exited", "error"):
                return False, st["health"]
        except Exception:
            pass
    return False, "timed out"


def setarg(a, flag, val=None):
    if flag in a:
        i = a.index(flag)
        if val is None:
            return
        a[i + 1] = str(val)
    else:
        a += [flag] + ([] if val is None else [str(val)])


def dropflag(a, flag, has_val=True):
    if flag in a:
        i = a.index(flag)
        del a[i:i + (2 if has_val else 1)]


def variant(spec=8, conf=0.35, vision=True, profile=None, save=None, kvres=None, ple=BF16, extra=()):
    c = json.loads(json.dumps(BASE))
    a = c["args"]
    setarg(a, "--spec", spec)
    setarg(a, "--draft-conf", conf)
    if not vision:
        c.pop("vision", None)
        dropflag(a, "--vision", False)
    if profile:
        setarg(a, "--expert-profile", profile)
    if save:
        a += ["--expert-profile-save", save, "--expert-profile-save-every", "1"]
    if kvres:
        setarg(a, "--kv-resident", kvres)
    a[a.index("--ple-gguf") + 1] = ple
    a += list(extra)
    c["user_args"] = ["--spec", str(spec), "--draft-conf", str(conf)] + list(extra)
    return c


def mtp(spec=4, minp=0.5, q4=True, vision=False, profile=PROFILE, kvres=None):
    c = variant(vision=vision, profile=profile, kvres=kvres)
    a = c["args"]
    c.pop("dflash2", None)
    c["drafting"] = "mtp"
    dropflag(a, "--draft-conf")
    dropflag(a, "--mtp-draft-vocab")
    setarg(a, "--spec", spec)
    a += ["--mtp", "D:/DualGPU/models/qwen4-35b-a3b/gsq-rco-q4-k-s/mtp-rt-blk40", "--spec-min-p", str(minp)]
    extra = ["--mtp-q4", "all"] if q4 else []
    a += extra
    c["user_args"] = ["--spec", str(spec), "--spec-min-p", str(minp)] + extra
    return c


ALL = {
    "base": variant(),                                   # DFlash2 spec 8 conf .35, pictures on V100, uniform profile
    "novis": variant(vision=False),
    "learn": variant(vision=False, save=PROFILE),        # records the routing profile while the speed test runs
    "prof": variant(vision=False, profile=PROFILE),
    "prof-vis": variant(profile=PROFILE),
    "prof-kv20k": variant(vision=False, profile=PROFILE, kvres=20480),
    "prof-s12": variant(12, 0.25, vision=False, profile=PROFILE),
    "prof-s6": variant(6, 0.45, vision=False, profile=PROFILE),
    "prof-q8": variant(vision=False, profile=PROFILE, ple=Q8),
    "mtp-s3": mtp(3, 0.5, q4=False),
    "mtp-s4": mtp(4, 0.5, q4=False),
    "mtp-s3-q4": mtp(3, 0.5),
    "mtp-s4-q4": mtp(4, 0.5),
    "mtp-s5-q4": mtp(5, 0.4),
}

LEARN = [   # a mixed workload that is NOT the speed test's prompts, so the profile is not fitted to the test
    "Write a Rust function that parses a CSV line with quoted fields and escaped quotes, with unit tests.",
    "Explain how a B-tree insert splits nodes, step by step, with a small example.",
    "Write a short story (about 400 words) about a lighthouse keeper who finds a radio that talks back.",
    "Summarize the causes and effects of the 1929 stock market crash in plain language.",
    "Write a bash script that finds the 10 largest files under a folder and prints them sorted, human-readable sizes.",
    "Translate into Arabic and explain the grammar: 'The committee will announce its decision next week.'",
    "A train leaves at 08:40 at 72 km/h, another at 09:10 at 90 km/h on the same track. When does the second catch up? Show the work.",
    "Write a TypeScript React component for a sortable, filterable table with pagination.",
    "Compare TCP and QUIC: handshake, head-of-line blocking, congestion control, and when to use each.",
    "Write a Python asyncio web crawler with a concurrency limit, retries and a robots.txt check.",
    "Draft a polite email asking a supplier to move a delivery date by two weeks, with reasons.",
    "Explain the difference between L1 and L2 regularization with the math and an intuition.",
    "Write a SQL query for monthly active users with a 7-day rolling retention table, PostgreSQL.",
    "Design a simple PCB power stage: 12 V input to 3.3 V at 2 A. Pick a buck regulator topology and explain component choices.",
    "Write a C++ lock-free single-producer single-consumer ring buffer and explain the memory orderings.",
    "Plan a 5-day trip to Kyoto with a budget, day by day.",
]

def learn():
    import urllib.request
    for i, q in enumerate(LEARN):
        body = {"model": R.MODEL, "messages": [{"role": "user", "content": q}], "max_tokens": 700, "temperature": 0.7}
        req = urllib.request.Request(URL + "/v1/chat/completions", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
        t = time.monotonic()
        r = json.loads(urllib.request.urlopen(req, timeout=600).read())
        n = r.get("usage", {}).get("completion_tokens", 0)
        print("learn", i, n, "tokens", round(n / max(time.monotonic() - t, 1e-6), 1), "tok/s", flush=True)

for label in sys.argv[1:]:
    cfg = ALL[label]
    p = HERE / "cfg" / f"{label}.json"
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(cfg, indent=1), encoding="utf-8")
    R.bench.ROOT = HERE / label
    R.bench.ROOT.mkdir(parents=True, exist_ok=True)
    ok, info = start(str(p).replace("\\", "/"))
    R.bench.record(dict(engine=label, started=ok, info=info[-400:]))
    print(label, "started" if ok else "FAILED", info[-300:], flush=True)
    if ok and label == "learn":
        learn()
        time.sleep(150)   # the profile is written between requests every minute
        print("profile", Path(PROFILE).is_file() and Path(PROFILE).stat().st_size, flush=True)
    elif ok:
        s = R.bench.speed(URL, label)
        print("RESULT", label, json.dumps(s), flush=True)
print("ALL DONE", flush=True)
