"""Maya v1.2.15 (build-maya7, sm_70) on the V100 alone, speed only: GSQ-RCO IQ3_XXS GGUF, 300K context, q8 KV, n-gram table
from the SSD (--ple), Q8_0 no external MTP file (the Q8_0 drafter was deleted), drafting auto. Same tests as maya-1.2.10/gguf.py (code/prose twice, 8K prompt)."""
import json, sys
from pathlib import Path
HERE = Path(__file__).parent
src = (HERE / "ctx.py").read_text(encoding="utf-8").split("try:\n    started = []")[0]
ns = {"__file__": str(HERE / "ctx.py"), "__name__": "ctxlib"}
exec(compile(src, "ctxlib", "exec"), ns)
ns["OUT"] = HERE / "speed.jsonl"
V = sys.argv[1] if len(sys.argv) > 1 else "7"   # 7 = v1.2.15, 6 = v1.2.10 (same settings, for comparison)
ns["MAYA"] = HERE.parents[1] / "kernel" / f"src-maya{V}"
M = "D:/DualGPU/models/qwen4-35b-a3b"
b = json.loads((HERE / "base.json").read_text(encoding="utf-8"))
b["exe"] = f"D:/DualGPU/kernel/build-maya{V}/maya-qwen4moe.exe"
b["cwd"] = f"D:/DualGPU/kernel/src-maya{V}"
b["args"] = ["--serve", "--model", M + "/gsq-rco-iq3-xxs/gguf/Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf",
             "--max-context", "307200", "--kv", "q8", "--backend", "cuda",
             "--ple", "C:/ssd-models/qwen4-iq3/Qwen4-35B-A3B-ngram-Q8_0.gguf",
             "--drafting", "auto",
             "--cal-file", str(HERE / f"cal-v100-gsq-maya{V}.json")]
b["tokenizer"] = "C:/ssd-models/qwen4-fitq"; b["chat_template"] = "C:/ssd-models/qwen4-fitq/chat_template.jinja"
ns["BASE"] = b
LONG = ("The quick brown fox jumps over the lazy dog near the river bank. " * 600) + "\nSummarize the text above in one sentence."
ok, info = ns["start"](307200)
ns["rec"](quant=f"maya{V}-gsq-rco-iq3_xxs", started=ok, info=info)
if ok:
    run = ns["run"]
    run("Hi", 8)
    for rep in (1, 2):
        for name, p in (("code", ns["CODE"]), ("prose", ns["PROSE"])):
            ns["rec"](quant=f"maya{V}-gsq-rco-iq3_xxs", test=name, rep=rep, **run(p))
    ns["rec"](quant=f"maya{V}-gsq-rco-iq3_xxs", test="prompt-8K", **run(LONG, 60))
ns["stop"]()
ns["rec"](done=True)
