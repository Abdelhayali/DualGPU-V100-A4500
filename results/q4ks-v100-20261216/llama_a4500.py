"""Reference: the same Q4_K_S file + BF16 n-gram table in llama.cpp (kernel/bin-qwen4, build 12973 59b716523), on the A4500 alone (--device CUDA1, experts of the first 8 layers in RAM)
cards (quality only, speed not compared), no drafter, 128K. Same coding benchmark (16 tasks, reasoning on, token scale 5).
Tells whether Q4_K_S's coding score is the model or our Strata path."""
import json, os, subprocess, sys, time, urllib.request
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
EVAL = ROOT / "tools" / "eval" / "run_eval_hard.py"
PORT = 8951
M = ROOT / "models/qwen4-35b-a3b/gsq-rco-q4-k-s/gguf/Qwen4-35B-A3B-GSQ-RCO-Q4_K_S-00001-of-00002.gguf"
PLE = "C:/ssd-models/qwen4-ple-bf16/Qwen4-35B-A3B-ngram-BF16.gguf"
cmd = [str(ROOT / "kernel/bin-qwen4/llama-server.exe"), "-m", str(M), "--ple", PLE, "--port", str(PORT), "--host", "127.0.0.1",
       "-c", "131072", "--device", "CUDA1", "-ngl", "999", "--n-cpu-moe", "8", "-fa", "on", "-ub", "512", "-b", "512",
       "--load-mode", "mmap", "--lazy-mode", "on", "-ot", "per_layer_token_embd=CPU", "--jinja", "-np", "1",
       "--temp", "1.0", "--top-p", "0.95", "--top-k", "20", "--min-p", "0"]
log = open(HERE / "llama_a4500_server.log", "w", encoding="utf-8")
p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)
t = time.monotonic()
while time.monotonic() - t < 1200:
    time.sleep(10)
    if p.poll() is not None:
        sys.exit("server exited " + str(p.returncode))
    try:
        if json.loads(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=5).read()).get("status") == "ok":
            break
    except Exception:
        pass
print("server ready", round(time.monotonic() - t), "s", flush=True)
env = os.environ.copy(); env.update(EVAL_THINKING="1"); env.setdefault("EVAL_TOKEN_SCALE", "5")
SKIP = ["reasoning", "ifeval", "search", "agent", "vision", "longctx"]
for label in sys.argv[1:] or ["coding-llamacpp-a4500-q4ks-bf16"]:
    subprocess.run([sys.executable, "-I", str(EVAL), "--port", str(PORT), "--label", label, "--out-dir", str(HERE / "hard"), "--skip", *SKIP],
                   env=env, timeout=4 * 3600)
    res = json.loads((HERE / "hard" / (label + ".json")).read_text(encoding="utf-8-sig"))
    failed = [x.get("task", x.get("error")) for x in res["log"] if not x.get("ok") or x.get("ok") == "False"]
    print("RESULT", label, res["scores"]["coding"], res["speed"]["gen_tps"], failed, flush=True)
p.terminate()
print("ALL DONE", flush=True)
