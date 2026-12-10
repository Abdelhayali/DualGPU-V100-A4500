"""Before/after bench: the n-gram (PLE) table in RAM vs read from the SSD (--ple-io direct).
Same prompts each time (the server restarts between runs, so no cache carries over). Usage: python bench.py <label>"""
import json, sys, time, subprocess, urllib.request
from pathlib import Path

URL = "http://127.0.0.1:8899/v1/chat/completions"
OUT = Path(__file__).with_name("results.jsonl")
FILLER = ("The station log records normal conditions and periodic sensor checks. "
          "Crew members rotate shifts and note pressure, temperature and power readings. ")


def ask(tag, prompt, max_tokens):
    body = {"model": "qwen4-35b-a3b", "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens, "temperature": 0}
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    t = time.time()
    d = json.load(urllib.request.urlopen(req, timeout=1800))
    tm = d["timings"]
    return {"case": tag, "prompt_n": tm["prompt_n"], "cache_n": tm["cache_n"], "prefill_tps": tm["prompt_per_second"],
            "gen_n": tm["predicted_n"], "gen_tps": tm["predicted_per_second"], "wall_s": round(time.time() - t, 1)}


def ram():
    ps = ("$p=Get-Process strata,strata-vision -EA SilentlyContinue; $o=Get-CimInstance Win32_OperatingSystem;"
          "'{0} {1} {2}' -f ($p|Measure WorkingSet64 -Sum).Sum, ($p|Measure PrivateMemorySize64 -Sum).Sum,"
          "(($o.TotalVisibleMemorySize-$o.FreePhysicalMemory)*1024)")
    ws, priv, used = map(int, subprocess.check_output(["powershell", "-NoProfile", "-c", ps], text=True).split())
    g = 1 << 30
    return {"strata_ws_gib": round(ws / g, 1), "strata_private_gib": round(priv / g, 1), "system_used_gib": round(used / g, 1)}


def main(label):
    cases = [
        ("short-gen-1", "Write a detailed explanation of how a refrigerator works.", 512),
        ("short-gen-2", "Explain step by step how to solve 37 * 48 and check the answer.", 512),
        ("prefill-4k", FILLER * 120 + "\nSummarise the log in two sentences.", 128),
        ("prefill-16k", FILLER * 480 + "\nHow many times is pressure mentioned? Answer briefly.", 128),
    ]
    rows = []
    for tag, p, n in cases:
        r = ask(tag, p, n)
        r.update(label=label)
        rows.append(r)
        print(json.dumps(r), flush=True)
    m = ram()
    m.update(label=label, case="ram")
    rows.append(m)
    print(json.dumps(m), flush=True)
    with OUT.open("a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
