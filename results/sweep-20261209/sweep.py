"""Clean prefill / decode sweep on the running model, 1K to 1M tokens.

Every prompt starts with a fresh random id, so no cached prefix is reused:
prefill is measured over the whole prompt. Decode is 512 tokens each.
"""
from pathlib import Path
import json, sys, uuid

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "strata-0229"))
import benchmark as bench
bench.ROOT = HERE

status = bench.api(bench.LAUNCHER + "/api/status", timeout=15)
PRESET = status["preset"]
LIMIT = 1048576
cfg_path = ROOT / "configs" / "strata" / "qwen4-a4500-gsq-rco-iq3-xxs-1m.json"
cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
sys.path.insert(0, str(Path(cfg["cwd"]) / "tools"))
from strata_tokenizer import Tokenizer
tok = Tokenizer.from_gguf(cfg["args"][cfg["args"].index("--native") + 1])

line = ("The station log records normal conditions and periodic sensor checks. "
        "Technicians inspect the controller at each shift and enter the readings in the daily archive.\n")
per_line = len(tok.encode(line))
sizes = [int(a) for a in sys.argv[1:]] or [1, 4, 16, 32, 64, 128, 256, 512, 768, 1000]
bench.record(dict(sweep="start", preset=PRESET, kernel=status["kernel"], sizes_k=sizes))
for k in sizes:
    aim = min(k * 1024, LIMIT - 2048)
    head = f"Run {uuid.uuid4()}\nMaintenance archive\n"
    prompt = head + line * max(1, (aim - 120) // per_line) + "\n" + bench.PROMPTS["code"]
    print(f"--- {k}K", flush=True)
    try:
        row = bench.complete(bench.LIVE, PRESET, f"clean-{k}K", 1, prompt, 512, 3600)
    except Exception as e:
        bench.record(dict(prompt=f"clean-{k}K", error=str(e)))
        break
bench.record(dict(sweep="done"))
