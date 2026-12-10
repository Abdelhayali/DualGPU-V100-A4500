"""Uncensored AD-IQ4_XS, launcher preset strata-iq4xs-a4500-512k (A4500, pictures on the V100, 512K): short-chat speed
(code / prose, 3 rounds), clean prompt sweep 1K..512K, then the hard suite reasoning on (5x tokens) and off."""
import json, sys, time, urllib.request
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
import hard as H
R.bench.ROOT = HERE
H.DEST = HERE / "hard"
H.DEST.mkdir(exist_ok=True)
def post(path, body):
    req = urllib.request.Request("http://127.0.0.1:7860" + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())
# already started by the first try: post("/api/start", {"id": "qwen4-35b-a3b-uncensored", "preset": "strata-iq4xs-a4500-512k", "kernel": "strata-q4", "params": {}})
t = time.time()
while time.time() - t < 1500:
    time.sleep(10)
    try:
        urllib.request.urlopen("http://127.0.0.1:8899/v1/models", timeout=5)
        break
    except Exception:
        pass
R.bench.record(dict(started=round(time.time() - t)))
R.bench.speed(R.bench.LIVE, "unc-iq4xs-a4500-512k")
R.ALL_SIZES = [1, 4, 16, 32, 64, 128, 256, 500]
R.sweep("unc-iq4xs-a4500-512k", 524288)
H.hard("unc-iq4xs-a4500-512k", True)
R.bench.record(dict(done=True))
