"""Maya v1.2.10 on the V100 alone, 300K, q8 KV: UD-IQ4_XS and GSQ-RCO-IQ3_XXS GGUFs with the n-gram table from the SSD (--ple)
and the updated Q8_0 MTP drafter (--mtp), drafting auto. Short code / prose answers twice (2nd = warm) and an 8K prompt."""
import json, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import importlib.util
src = (HERE / "ctx.py").read_text(encoding="utf-8").split("try:\n    started = []")[0]
ns = {"__file__": str(HERE / "ctx.py"), "__name__": "ctxlib"}
exec(compile(src, "ctxlib", "exec"), ns)
ns["OUT"] = HERE / "gguf.jsonl"
M = "D:/DualGPU/models/qwen4-35b-a3b"
TABLE = "C:/ssd-models/qwen4-iq3/Qwen4-35B-A3B-ngram-Q8_0.gguf"
MTP = M + "/MTP-new/mtp-Qwen4-35B-A3B-Q8_0.gguf"
QUANTS = [("ud-iq4_xs", M + "/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf"),
          ("gsq-rco-iq3_xxs", "D:/DualGPU/models/qwen4-35b-a3b-uncensored/gsq-rco-iq3-xxs/Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf")]
LONG = ("The quick brown fox jumps over the lazy dog near the river bank. " * 600) + "\nSummarize the text above in one sentence."
for key, model in QUANTS:
    b = json.loads((HERE / "maya-qwen4-fitq-v100.json").read_text(encoding="utf-8"))
    b["args"] = ["--serve", "--model", model, "--max-context", "307200", "--kv", "q8", "--backend", "cuda",
                 "--ple", TABLE, "--mtp", MTP, "--drafting", "auto", "--cal-file", str(HERE / f"cal-v100-{key}.json")]
    b["tokenizer"] = "C:/ssd-models/qwen4-fitq"; b["chat_template"] = "C:/ssd-models/qwen4-fitq/chat_template.jinja"
    ns["BASE"] = b
    ok, info = ns["start"](307200)
    ns["rec"](quant=key, started=ok, info=info)
    if not ok:
        continue
    run = ns["run"]
    run("Hi", 8)
    for rep in (1, 2):
        for name, p in (("code", ns["CODE"]), ("prose", ns["PROSE"])):
            ns["rec"](quant=key, test=name, rep=rep, **run(p))
    ns["rec"](quant=key, test="prompt-8K", **run(LONG, 60))
ns["stop"]()
ns["rec"](done=True)
