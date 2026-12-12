import json, time, uuid, urllib.request
FILL = "The maintenance team logged routine checks of valves, pumps, filters and gauges; all readings were normal.\n"
def needle(R, label, k):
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
