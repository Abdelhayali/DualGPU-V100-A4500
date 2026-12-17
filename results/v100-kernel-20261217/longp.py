"""Long-prompt speed on a running server: python -I longp.py label port sizeK [sizeK ...] (fresh prompt each size, code question, 512 tokens)."""
import json, sys, time, uuid, urllib.request
sys.path.insert(0, '../strata-0229'); import benchmark as b
label, port = sys.argv[1], sys.argv[2]
LINE = "The station log records normal conditions and periodic sensor checks. Nothing unusual was observed during this interval.\n"
out = []
for k in sys.argv[3:]:
    n = int(float(k) * 1000)
    prompt = f"Run {uuid.uuid4()}\nMaintenance archive\n" + LINE * max(1, n // 21) + "\n" + b.PROMPTS["code"]
    t = time.monotonic()
    d = json.loads(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", json.dumps(b.body(prompt, 512)).encode(), {"Content-Type": "application/json"}), timeout=3600).read())
    tm = d.get("timings") or {}
    r = dict(label=label, prompt_tokens=(d.get("usage") or {}).get("prompt_tokens"), write_tps=tm.get("predicted_per_second"), read_tps=tm.get("prompt_per_second"), wall=round(time.monotonic() - t, 1))
    out.append(r); print(json.dumps(r), flush=True)
json.dump(out, open(f"longp-{label}.json", "w"), indent=1)
