"""Fill the Qwen4 table in README.md from results/noyarn-1m-20261210/<setup>/ (metrics.jsonl + hard/*.json)."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "results" / "noyarn-1m-20261210"
FILES = {"UD-Q4_K_XL": "trunk 24.1 GB", "GSQ-RCO IQ3_XXS": "trunk 15.1 GB", "Uncensored GSQ-RCO IQ3_XXS (tanarchy)": "trunk 15.1 GB"}
SETUPS = [
    ("q4kxl-a4500-visv100-1m-noyarn", "RTX A4500 20 GB (pictures on V100 16 GB)", "UD-Q4_K_XL", "configs/strata/qwen4-a4500-ud-q4kxl-0177-1m.json"),
    ("gsq-a4500-visv100-1m-noyarn", "RTX A4500 20 GB (pictures on V100 16 GB)", "GSQ-RCO IQ3_XXS", "configs/strata/qwen4-a4500-gsq-rco-iq3-xxs-1m.json"),
    ("q4kxl-v100only-1m-noyarn", "Tesla V100 16 GB alone", "UD-Q4_K_XL", "configs/strata/qwen4-v100only-ud-q4kxl-0177-1m.json"),
    ("gsq-v100only-1m-noyarn", "Tesla V100 16 GB alone", "GSQ-RCO IQ3_XXS", "configs/strata/qwen4-v100only-gsq-rco-iq3-xxs-1m.json"),
    ("../uncensored-tanarchy-20261211/v100only-1m", "Tesla V100 16 GB alone", "Uncensored GSQ-RCO IQ3_XXS (tanarchy)", "configs/strata/qwen4u-v100only-tanarchy-iq3-xxs-1m.json"),
]
SIZES = ["1K", "16K", "128K", "512K", "1000K"]
RECODE = {"q4kxl-a4500-visv100-1m-noyarn": 87.5}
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
       "PC: **Tesla V100 SXM2 16 GB** + **RTX A4500 20 GB**, Xeon E5-2660 v4, **64 GB RAM**, SSD = WD Green SN350 500 GB NVMe (C:), HDD = Seagate 4 TB (D:).", "",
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
    if hard and d in RECODE:   # coding re-run (results/q4-coding-20261211): coding replaced, total recomputed
        sc = dict(sc, coding=RECODE[d]); hard = dict(hard, scores=sc, overall=round(sum(sc.values()) / len(sc), 1))
    out.append(f"| {g} | {qq} | 1M | " + " | ".join(f"{sc[c]:.1f}" if c in sc else "running" for c in CATS) + f" | **{hard['overall']:.1f}** |" if hard else f"| {g} | {qq} | 1M | " + " | ".join("running" for _ in CATS) + " | running |")
    m = summ["medians"] if summ else None
    s = f"{m['code']:.0f} / {m['prose']:.0f} / {m['technical']:.0f}" if m else "running"
    cells = [f"{sweep[k]['prefill']:,.0f} / {sweep[k]['decode']:.0f}" if k in sweep else "running" for k in SIZES]
    speed.append(f"| {g} | {qq} | 1M | {s} | " + " | ".join(cells) + " |")
mem = ["## RAM, SSD and HDD used", "", "Model weights (the trunk GGUF) are read from the HDD at start and kept in RAM (experts that do not fit in VRAM run from RAM).",
       "The 21.8 GB n-gram table is read from the SSD on every token (`--ple-io direct`), not held in RAM. RAM = peak of the engine and picture reader (working set), and of the whole PC, during the run.", "",
       "| GPU | Quantization | Weights on HDD (D:) -> RAM | n-gram table on SSD (C:) | Engine RAM peak | PC RAM used peak (of 64 GB) |", "|---|---|---|---|---|---|"]
for d, gpu, q, cfg in SETUPS:
    rp = RUN / d / "ram.jsonl"
    rr = [json.loads(l) for l in rp.read_text(encoding="utf-8").splitlines() if l.strip()] if rp.exists() else []
    ws = f"{max(r['ws'] for r in rr):.1f} GB" if rr else "running"
    used = f"{max(r['used'] for r in rr):.1f} GB" if rr else "running"
    mem.append(f"| {gpu} | {q} | {FILES[q]} | 21.8 GB, read per token | {ws} | {used} |")
out += ["", *mem]
out += ["", "A4500 UD-Q4_K_XL coding: 87.5 from the coding-only re-run (3 of 4 runs scored 87.5, one 75.0; the first full run scored 75.0), total recomputed. Q4_K_XL coding changes from run to run; see [results/q4-coding-20261211](results/q4-coding-20261211).", "", "Uncensored row: [tanarchy/Qwen4-35B-A3B-Uncensored-GSQ-RCO-GGUF](https://huggingface.co/tanarchy/Qwen4-35B-A3B-Uncensored-GSQ-RCO-GGUF) IQ3_XXS with the base Q8_0 n-gram table; other uncensored GSQ builds scored lower on coding (aimlapi 62.5 with its own 4-bit n-gram table, 87.5 with Q8_0; Abiray 87.5), see [results/uncensored-coding-20261211](results/uncensored-coding-20261211) and [results/uncensored-tanarchy-20261211](results/uncensored-tanarchy-20261211).", "", *speed, "", "Raw data: [results/noyarn-1m-20261210](results/noyarn-1m-20261210) (metrics.jsonl per setup, hard/*.json per suite run).", ""]
print("\n".join(out))
body = "\n".join("### " + l[3:] if l.startswith("## ") else l for l in out[2:]).strip()
rd = (ROOT / "README.md").read_text(encoding="utf-8")
a, b = rd.index("<!-- QWEN4-TABLE -->") + len("<!-- QWEN4-TABLE -->"), rd.index("<!-- /QWEN4-TABLE -->")
(ROOT / "README.md").write_text(rd[:a] + "\n" + body + "\n" + rd[b:], encoding="utf-8")
