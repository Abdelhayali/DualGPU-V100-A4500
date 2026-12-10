"""Maya v1.2.10 FITQ on the V100 alone: decode speed at max context 1M / 512K / 256K / 128K (short prompts), a prompt-size
sweep at the largest context that starts, then the hard suite with reasoning on (EVAL_THINKING=1, 5x tokens)."""
import json, os, subprocess, sys, time, uuid, urllib.request
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
MAYA = ROOT / "kernel" / "src-maya6"
PY = r"D:\venvs\maya\Scripts\python.exe"
PORT = 8098
OUT = HERE / "ctx.jsonl"
BASE = json.loads((HERE / "maya-qwen4-fitq-v100.json").read_text(encoding="utf-8"))
LINE = ("The station log records normal conditions and periodic sensor checks. "
        "Technicians inspect the controller at each shift and enter the readings in the daily archive.\n")
CODE = "Write a Python function that parses a CSV file and returns the rows as dicts, with error handling and docstrings."
PROSE = "Write a short story about a lighthouse keeper who finds a message in a bottle."

def rec(**k):
    k["time"] = time.strftime("%H:%M:%S")
    print(json.dumps(k), flush=True)
    with open(OUT, "a", encoding="utf-8") as f:
        f.write(json.dumps(k) + "\n")

def stop():
    subprocess.run(["taskkill", "/IM", "maya-qwen4moe.exe", "/F"], capture_output=True)
    subprocess.run(["powershell", "-c", "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
                    "? { $_.CommandLine -match 'maya.py' } | % { Stop-Process -Id $_.ProcessId -Force -EA 0 }"],
                   capture_output=True)
    time.sleep(8)

def health():
    try:
        return json.loads(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=3).read())
    except Exception:
        return None

def start(ctx):
    stop()
    c = json.loads(json.dumps(BASE))
    a = c["args"]
    a[a.index("--max-context") + 1] = str(ctx)
    if "--mmproj" not in a:
        i = a.index("--backend")
        a[i + 2:i + 2] = ["--mmproj", "D:/DualGPU/models/qwen4-35b-a3b/mmproj-F16.gguf"]
    c["log"] = str(HERE / f"v100-{ctx // 1024}k.log")
    p = HERE / f"maya-qwen4-fitq-v100-{ctx // 1024}k.json"
    p.write_text(json.dumps(c, indent=1), encoding="utf-8")
    out = open(HERE / f"serve-v100-{ctx // 1024}k.out", "w")
    proc = subprocess.Popen([PY, "maya.py", "--config", str(p), "--port", str(PORT)], cwd=MAYA, stdout=out,
                            stderr=subprocess.STDOUT)
    t = time.time()
    while time.time() - t < 1500:
        time.sleep(5)
        if health():
            lay = [l for l in Path(c["log"]).read_text(encoding="utf-8", errors="replace").splitlines()
                   if "backend cuda" in l]
            info = lay[-1] if lay else ""
            i = info.find("routed experts")
            return True, info[i:i + 70] if i >= 0 else info[-300:]
        if proc.poll() is not None:
            break
    tail = (HERE / f"serve-v100-{ctx // 1024}k.out").read_text(errors="replace")[-400:]
    return False, tail

def run(prompt, n=400, think="none", timeout=7200):
    body = {"model": "x", "messages": [{"role": "user", "content": prompt}], "max_tokens": n, "stream": True,
            "temperature": 0, "reasoning_effort": think, "stream_options": {"include_usage": True}}
    r = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", json.dumps(body).encode(),
                               {"content-type": "application/json"})
    t0 = time.time(); first = None; usage = None; k = 0
    with urllib.request.urlopen(r, timeout=timeout) as f:
        for line in f:
            line = line.decode().strip()
            if not line.startswith("data:") or line == "data: [DONE]":
                continue
            d = json.loads(line[5:])
            if d.get("usage"):
                usage = d["usage"]
            for ch in d.get("choices", []):
                dl = ch.get("delta") or {}
                if dl.get("content") or dl.get("reasoning_content"):
                    k += 1
                    if first is None:
                        first = time.time()
    t1 = time.time()
    n_out = (usage or {}).get("completion_tokens") or k
    n_in = (usage or {}).get("prompt_tokens") or 0
    return dict(prompt_tokens=n_in, ttft=round(first - t0, 2), prefill=round(n_in / (first - t0)),
                output=n_out, decode=round((n_out - 1) / (t1 - first), 1))

try:
    started = []
    for ctx in (1048576, 524288, 262144, 131072):
        ok, info = start(ctx)
        rec(context=ctx, started=ok, info=info)
        if not ok:
            continue
        started.append(ctx)
        run("Hi", 8)
        for rep in (1, 2):
            for name, p in (("code", CODE), ("prose", PROSE)):
                rec(context=ctx, test=name, rep=rep, **run(p))
        if len(started) == 1:          # the largest context that starts: the prompt-size sweep
            for kk in (16, 64, 128, 256, 512, 1000):
                aim = min(kk * 1024, ctx - 4096)
                prompt = f"Run {uuid.uuid4()}\nMaintenance archive\n" + LINE * max(1, aim // 33) + "\n" + CODE
                try:
                    rec(context=ctx, test=f"prompt-{kk}K", **run(prompt, 256))
                except Exception as e:
                    rec(context=ctx, test=f"prompt-{kk}K", error=str(e)[:300])
                    break
    if started:
        ok, info = start(started[0])
        rec(hard_start=started[0], started=ok, info=info)
        if ok:
            env = dict(os.environ, EVAL_THINKING="1", EVAL_TOKEN_SCALE="5")
            label = f"maya-fitq-v100-{started[0] // 1024}k-thinking-on-5x"
            subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "eval" / "run_eval_hard.py"), "--port", str(PORT),
                            "--label", label, "--out-dir", str(HERE / "hard")], env=env, timeout=6 * 3600)
            try:
                res = json.loads((HERE / "hard" / (label + ".json")).read_text(encoding="utf-8-sig"))
                rec(hard_suite=label, overall=res["overall"], categories=res["scores"])
            except Exception as e:
                rec(hard_suite=label, error=str(e)[:300])
finally:
    rec(done=True)
