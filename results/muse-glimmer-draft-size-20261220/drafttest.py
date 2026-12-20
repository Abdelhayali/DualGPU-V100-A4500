import json, time, urllib.request, statistics, glob
API = "http://127.0.0.1:7860"
PRESET = "glimmer15-a4500-dflash-lenient3-guard-q8-300k"
def call(method, path, body=None, timeout=60):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json"}, method=method)
    return json.load(urllib.request.urlopen(req, timeout=timeout))
cat = call("GET", "/api/catalog")["catalog"]
model = next(m for m in cat["models"] if m["id"] == "muse-glimmer-1.5")
pre = next(p for p in model.get("strata_presets", []) + model.get("presets", []) if p.get("name") == PRESET or p.get("id") == PRESET)
kernel = pre.get("kernel", "dualgpu-glimmer")
base = [{"flag": x[0], "value": x[1], "on": True} for x in pre["params"]]
# ~13K tokens of plain instructions, like OpenCode's system prompt
docs = "".join(open(f, encoding="utf-8", errors="ignore").read() for f in sorted(glob.glob("D:/DualGPU/*.md"))[:6])[:52000]
STORY = "hi, write a story"
CODE = "Write a Python function that parses a CSV file and returns the average of each numeric column. Explain briefly."
def gen(msgs, n=900):
    body = {"model": "loaded", "max_tokens": n, "messages": msgs}
    r = json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8900/v1/chat/completions",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}), timeout=1200))
    t = r["timings"]
    return t["predicted_per_second"], (t.get("draft_n_accepted") or 0) / max(1, t.get("draft_n") or 1)
def measure(label):
    st = [gen([{"role": "user", "content": STORY}]) for _ in range(3)]
    lg = [gen([{"role": "system", "content": "Follow these project notes.\n" + docs}, {"role": "user", "content": STORY}]) for _ in range(2)]
    cd = gen([{"role": "user", "content": CODE}])
    f = lambda v: f"{statistics.mean(x[0] for x in v):6.1f} tok/s ({statistics.mean(x[1] for x in v)*100:3.0f}% kept)"
    print(f"{label:10s} story {f(st)} | story+13K prompt {f(lg)} | code {f([cd])}", flush=True)
def load(n):
    call("POST", "/api/stop", {"slot": 0})
    time.sleep(5)
    params = [dict(p, value=str(n)) if p["flag"] == "--spec-draft-n-max" else p for p in base]
    call("POST", "/api/start", {"id": "muse-glimmer-1.5", "preset": PRESET, "kernel": kernel, "params": params, "slot": 0})
    for _ in range(120):
        time.sleep(3)
        if call("GET", "/api/status")["slots"][0]["health"] == "ready":
            return
    raise SystemExit("did not load")
measure("15 drafts")
for n in (8, 6, 4):
    load(n); measure(f"{n} drafts")
load(15); print("back to 15 drafts (the setup as it was)", flush=True)
