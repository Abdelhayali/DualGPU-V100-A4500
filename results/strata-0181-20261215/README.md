# Strata 0.2.32 (engine 0.1.81) and ISTA-DASLab's K-quant builds (Q3_K_XXS, Q3_K)

Quick speed tests: short chats 3 runs each, 512 tokens out; one clean 16K prompt. Writing tok/s (16K: writing / reading).
All runs: Qwen4-35B-A3B, KV int8, 1M context, pictures on. Builds: GSQ-RCO IQ3_XXS (what we run), ISTA-DASLab's new
GSQ-RCO-Q3_K_XXS (3.0 bpw) and Q3_K (3.5 bpw) from `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF` rev fb2076c (shard 1 SHA-256 checked;
shard 2 = our n-gram Q8_0 table), prepared with Strata Control 0.1.82's own tools (`prep_kq.py`: trunk view, pack, MTP blk.40).

## Which Strata program

The GGUF builds run on the `strata.exe` of the **strata-q4-lite** package (Control 0.1.82: a GGUF config names
`component:strata-q4-lite`). The separate `strata-engine` package refuses them (`native experts: expert geometry is not whole blocks`,
`failed-main-engine/`): its Qwen4 path is for Strata's own `.strata` tiers. 0.2.32's "one engine" change is about those.

## Strata 0.2.32 (q4-lite 0.1.81, MTP), V100 alone and A4500

| Test | V100 IQ3_XXS | V100 Q3_K_XXS | V100 Q3_K | A4500 IQ3_XXS | A4500 Q3_K_XXS | A4500 Q3_K |
|---|---|---|---|---|---|---|
| Code chat | 140-155 | **159-176** | 136-145 | **238-242** | 225-230 | 187-202 |
| Prose chat | 103-111 | **119-121** | 98-106 | 157-159 | **162-163** | 132-139 |
| Technical | 136-141 | **155-158** | 127-129 | **223-226** | 209-212 | 180-189 |
| 16K prompt | 145 / 2,331 | **158 / 2,580** | 131 / 2,515 | **221 / 3,380** | 213 / 1,300 | 187 / 1,212 |

IQ3_XXS on 0.2.32 = 0.2.30 (0.1.79) speed on both cards. A4500: the K-quants read prompts at less than half the speed.

## Our current V100 engine (lab-8860 + DFlash2, KV int8, pictures on)

| Test | IQ3_XXS (default now) | Q3_K_XXS | Q3_K |
|---|---|---|---|
| Code chat | 163-194 | **207-237** | 143-169 |
| Prose chat | 95-103 | **111-118** | 92-97 |
| Technical | 151-158 | **178-184** | 131-144 |
| 16K prompt | 210 / 2,430 | 209 / **2,598** | 144 / 2,530 |

### Hard suite, reasoning on (5x tokens)

| Category | IQ3_XXS (default now) | Q3_K_XXS |
|---|---|---|
| Coding | 93.8 (sudoku) | 93.8 twice + 93.8 in full run (regex) |
| Reasoning | 100 | 100 |
| Instructions | 91.7 | 91.7 |
| Search | **87.5** | 75.0 (and 75.0 in 3 more runs: Tour de Volta + Zentrolite fail every time) |
| Agent / Vision / Long context | 100 / 100 / 100 | 100 / 100 / 100 |
| **Overall** | **96.1** | 94.4 |
| Writing in the suite | 178 tok/s | **193 tok/s** |

Q3_K_XXS: 15-22% faster writing, same coding, one search task lost every time (deterministic). Not made the default
(the rule: only when the benchmark is as good). Q3_K: slower than the default, dropped.

Configs: `configs/strata/qwen4-{v100only,a4500}-0181[-q3-k-xxs|-q3-k]-1m.json`,
`configs/strata/qwen4-v100only-lab8860-dflash2-{q3-k-xxs,q3-k}-1m.json`.
Scripts: `run.py`, `run_kq.py`, `run_lab.py`, `run_lab_q3k.py`, `coding_lab.py`, `full_lab.py`, `search_recheck.py`, `prep_kq.py`.

## Q3_K_XXS vs IQ3_XXS by prompt size, lab V100 engine, 1M context (2026-12-16)

Same engine and settings (DFlash2, KV int8, pictures on, 1M). IQ3_XXS numbers: `results/strata-lab8860-final-20261212/v100only-vis-sweep`.
Script `sweep_lab_q3kxxs.py`, data `v100only-lab8860-q3-k-xxs-sweep/metrics.jsonl`.

| Prompt | IQ3_XXS writing | Q3_K_XXS writing | IQ3_XXS reading | Q3_K_XXS reading | Wait for first word IQ3 / Q3K |
|---|---|---|---|---|---|
| 1K | 163 tok/s | **208** | 889 t/s | **1,043** | 1.2 s / 1.1 s |
| 16K | 210 | **236** | 2,430 | **2,766** | 6.8 s / 6.0 s |
| 256K | 171 | **179** | 2,072 | **2,288** | 127 s / 115 s |
| 1M | 157 | **172** | 1,360 | **1,419** | 12.6 min / 12.1 min |

Q3_K_XXS is faster at every size: writing +5-28%, reading +4-17%.
