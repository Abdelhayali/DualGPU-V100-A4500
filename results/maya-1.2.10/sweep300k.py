"""Maya FITQ V100 alone (launcher preset v100-300k, port 8899): prompt sweep 1K..280K, fresh prompt each (no cache reuse),
the same filler text as the Strata sweeps, 512 tokens out, thinking off."""
import json, sys, uuid
from pathlib import Path
HERE = Path(__file__).parent
src = (HERE / "ctx.py").read_text(encoding="utf-8").split("try:\n    started = []")[0]
ns = {"__file__": str(HERE / "ctx.py"), "__name__": "ctxlib"}
exec(compile(src, "ctxlib", "exec"), ns)
ns["PORT"] = 8899
ns["OUT"] = HERE / "sweep300k.jsonl"
run = ns["run"]
run("Hi", 8)
for kk in (1, 4, 16, 32, 64, 128, 256, 280):
    aim = kk * 1024
    prompt = f"Run {uuid.uuid4()}\nMaintenance archive\n" + ns["LINE"] * max(1, (aim - 120) // 33) + "\n" + ns["CODE"]
    try:
        ns["rec"](test=f"prompt-{kk}K", **run(prompt, 512))
    except Exception as e:
        ns["rec"](test=f"prompt-{kk}K", error=str(e)[:300])
        break
ns["rec"](done=True)
