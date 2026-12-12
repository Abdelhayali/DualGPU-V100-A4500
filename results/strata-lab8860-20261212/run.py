"""Strata lab/best-qwen4-8860 (cobra91, #9141 stack) vs our Strata 0.1.77, Qwen4 GSQ-RCO IQ3_XXS.
DFlash2 q4_0 drafter, --kv q4_0 --kv-resident 32768, 512K. Short chats, 256K + 512K prompts, needle recall at 256K + 512K.
V100 alone, then A4500 alone."""
import sys, json, time, uuid, urllib.request
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", "strata-gsq-iq3-xxs-v100only-1m", "strata-q4-0177"
FILL = "The maintenance team logged routine checks of valves, pumps, filters and gauges; all readings were normal.\n"
def needle(label, k):
    code = f"{uuid.uuid4().hex[:4].upper()}-{int(time.time())%9000+1000}"
    n = max(1, (k * 1024 - 300) // 20)
    half = n // 2
    text = FILL * half + f"IMPORTANT: the vault access code is {code}.\n" + FILL * (n - half)
    body = {"model": "local", "max_tokens": 400, "temperature": 0,
            "messages": [{"role": "user", "content": text + "\nWhat is the vault access code? Reply with the code only."}]}
    t = time.time()
    try:
        req = urllib.request.Request(R.bench.LIVE + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
        out = json.loads(urllib.request.urlopen(req, timeout=4000).read())
        ans = out["choices"][0]["message"].get("content") or ""
        R.bench.record(dict(engine=label, prompt=f"needle-{k}K", code=code, answer=ans[-200:], passed=code in ans,
                            prompt_tokens=out.get("usage", {}).get("prompt_tokens"), seconds=round(time.time() - t, 1)))
    except Exception as e:
        R.bench.record(dict(engine=label, prompt=f"needle-{k}K", error=str(e)[:300]))
for label, rel in [("lab-v100only", "configs/strata/qwen4-v100only-lab8860-dflash2-512k.json"),
                   ("lab-a4500", "configs/strata/qwen4-a4500-lab8860-dflash2-512k.json")]:
    R.bench.ROOT = HERE / label
    R.bench.ROOT.mkdir(parents=True, exist_ok=True)
    ok, info = R.start(rel)
    R.bench.record(dict(engine=label, started=ok, info=info[-400:]))
    if not ok:
        continue
    R.bench.speed(R.bench.LIVE, label)
    R.ALL_SIZES = [1, 16, 256, 512]
    R.sweep(label, 524288)
    for k in (256, 500):
        needle(label, k)
R.post("/api/stop", {})
print("ALL DONE", flush=True)
