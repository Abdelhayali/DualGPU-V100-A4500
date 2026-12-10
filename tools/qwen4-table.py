"""Fill the Qwen4 table in README.md from results/noyarn-1m-20261210/<setup>/ (metrics.jsonl + hard/*.json)."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "results" / "noyarn-1m-20261210"
SETUPS = [
    ("q4kxl-a4500-visv100-1m-noyarn", "RTX A4500 20 GB (pictures on V100)", "UD-Q4_K_XL", "configs/strata/qwen4-a4500-ud-q4kxl-0177-1m.json"),
    ("gsq-a4500-visv100-1m-noyarn", "RTX A4500 20 GB (pictures on V100)", "GSQ-RCO IQ3_XXS", "configs/strata/qwen4-a4500-gsq-rco-iq3-xxs-1m.json"),
    ("q4kxl-v100only-1m-noyarn", "Tesla V100 16 GB alone", "UD-Q4_K_XL", "configs/strata/qwen4-v100only-ud-q4kxl-0177-1m.json"),
    ("gsq-v100only-1m-noyarn", "Tesla V100 16 GB alone", "GSQ-RCO IQ3_XXS", "configs/strata/qwen4-v100only-gsq-rco-iq3-xxs-1m.json"),
]
SIZES = ["1K", "16K", "128K", "512K", "1000K"]
CATS = ["coding", "reasoning", "ifeval", "search", "agent", "vision", "longctx"]
def load(d):
    rows = [json.loads(l) for l in (RUN / d / "metrics.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()] if (RUN / d / "metrics.jsonl").exists() else []
    summ = next((r for r in rows if "summary" in r), None)
    sweep = {r["prompt"][6:]: r for r in rows if str(r.get("prompt", "")).startswith("clean-") and "decode" in r}
    hard = next(iter(sorted((RUN / d / "hard").glob("*thinking-on-5x.json"))), None) if (RUN / d / "hard").exists() else None
    hard = json.loads(hard.read_text(encoding="utf-8-sig")) if hard else None
    return summ, sweep, hard
out = ["# Qwen4-35B-A3B on Strata 0.1.77: benchmark table", "",
       "All runs: Strata v0.2.29 / Qwen4 engine 0.1.77, **1M context (1,048,576)**, int8 KV (32K cells in VRAM), MTP `--spec 3`,",
       "**YaRN off** (Qwen4 is native 1M; `--rope-scaling yarn --rope-scale 4` cut coding, see [Niko1221/Strata#9264](https://github.com/Niko1221/Strata/issues/9264)).",
       "Hard suite: reasoning on, 5x token budget, temperature 0. Each row links its exact config.", "",
       "## Scores (reasoning on)", "",
       "| GPU | Quantization | Context | " + " | ".join(c.capitalize() if c != "ifeval" else "IFEval" for c in CATS) + " | **Total** |",
       "|---|---|---|" + "---|" * len(CATS) + "---|"]
       
speed = ["## Speed", "", "Short chats: median generation tok/s (code / prose / technical). Prompt sweep: prefill t/s / generation tok/s at each prompt size.", "",
         "| GPU | Quantization | Context | Short chats code / prose / tech | " + " | ".join(SIZES) + " |", "|---|---|---|---|" + "---|" * len(SIZES)]
for d, gpu, q, cfg in SETUPS:
    summ, sweep, hard = load(d)
    g = f"{gpu}"
    qq = f"[{q}]({cfg})"
    sc = hard["scores"] if hard else {}
    out.append(f"| {g} | {qq} | 1M | " + " | ".join(f"{sc[c]:.1f}" if c in sc else "running" for c in CATS) + f" | **{hard['overall']:.1f}** |" if hard else f"| {g} | {qq} | 1M | " + " | ".join("running" for _ in CATS) + " | running |")
    m = summ["medians"] if summ else None
    s = f"{m['code']:.0f} / {m['prose']:.0f} / {m['technical']:.0f}" if m else "running"
    cells = [f"{sweep[k]['prefill']:,.0f} / {sweep[k]['decode']:.0f}" if k in sweep else "running" for k in SIZES]
    speed.append(f"| {g} | {qq} | 1M | {s} | " + " | ".join(cells) + " |")
out += ["", *speed, "", "Raw data: [results/noyarn-1m-20261210](results/noyarn-1m-20261210) (metrics.jsonl per setup, hard/*.json per suite run).", ""]
print("\n".join(out))
body = "\n".join("### " + l[3:] if l.startswith("## ") else l for l in out[2:]).strip()
rd = (ROOT / "README.md").read_text(encoding="utf-8")
a, b = rd.index("<!-- QWEN4-TABLE -->") + len("<!-- QWEN4-TABLE -->"), rd.index("<!-- /QWEN4-TABLE -->")
(ROOT / "README.md").write_text(rd[:a] + "\n" + body + "\n" + rd[b:], encoding="utf-8")
