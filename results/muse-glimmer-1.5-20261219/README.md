# Muse Glimmer 1.5 30B (Meta, dense) on the RTX A4500 alone — llama.cpp

- Model: `meta-models/Muse-Glimmer-1.5-30B-GGUF` → `Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf` (15.69 GB, QAD-trained INT4) + `dflash-Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf` (1.88 GB DFlash-2 drafter)
- Engine: llama.cpp master 630552e (kernel/llama-pr35028, build-llama-pr35028.bat), sm 70+86
- GPU: A4500 only (`CUDA_VISIBLE_DEVICES=1`, PCI order); Qwen4 was loaded on the V100 and left running
- Context 64K, KV q8_0, text only (no mmproj). VRAM: 15.0 GB without drafter, 17.3 GB with it (plus display)

Command (drafter):
```
llama-server -m Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf --model-draft dflash-Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf --spec-type draft-dflash --spec-draft-n-max 15 -ngld 999 -ngl 999 -fa on -c 65536 -np 1 --jinja -ctk q8_0 -ctv q8_0 --port 8910
```

| Setup | Code 1,500 tok | Prose 1,500 tok | Short answer (64 tok) | Read 1.5K prompt | 8 short questions |
|---|---|---|---|---|---|
| No drafter | 28.8–29.8 tok/s | 28.7–29.2 tok/s | 28.0–28.4 tok/s | 823 tok/s | 8/8, ~29 tok/s |
| DFlash, draft 15 | 52.9–55.6 tok/s | 47.3–79.0 tok/s | 87–130 tok/s | 788 tok/s | 8/8, 54–84 tok/s |
| DFlash, draft 8 | 51.6–57.6 tok/s | 64.2–65.0 tok/s | 77–109 tok/s | — | — |

Draft acceptance 18–33% on long answers (84% on the short one). Both draft lengths are about 2x the plain speed.

Files: speed.py / short.py (port 8910), speed-*.json, short-*.json, server-*.log.

## 40-question benchmark (bench3 T40, effort xhigh, 262K context, DFlash draft 15, A4500 alone) — stopped at 25/40

Stopped by request while question 26 (chars-4-000, delete every 4th character) was looping past 211K tokens; Qwen4 answered it in 3.6K–11.3K tokens (5 of 8 runs right).

| Setup | Right on the same 25 | Avg speed | Avg tokens | Full T40 |
|---|---|---|---|---|
| **Muse Glimmer 1.5 INT4 + DFlash, A4500** | **23** | **122 tok/s** | 3,808 | stopped at 25 |
| Qwen4 V100 IQ3 lab 1M (best) | 19 | 207 tok/s | 2,983 | 31/40 |
| Qwen4 V100 Q3_K_XXS 0.2.33 | 18 | 232 tok/s | 3,105 | 29/40 |
| Qwen4 A4500 IQ3 MTP 0.2.33 | 18 | 255 tok/s | 2,600 | 30/40 |
| Qwen4 A4500 Q4_K_S DFlash2 c70 | 16 | 233 tok/s | 2,816 | 28/40 |
| Qwen4 A4500 IQ3 DFlash2 c70 | 15 | 293 tok/s | 3,204 | 26/40 |

Muse misses: copy-1 and copy-4. All other families 3/3.

## Speed on 512K context (DFlash draft 15)

| Setup | Code | Prose | Short |
|---|---|---|---|
| A4500 alone, 262K, KV q8_0 | 53–56 tok/s | 47–79 tok/s | 87–130 tok/s |
| Both cards (layer split), 512K, KV q8_0 | 42–44 tok/s | 27–51 tok/s | 89–91 tok/s |
| Model A4500 (`-dev CUDA1`), drafter V100 (`-devd CUDA0`), 512K, KV q4_0 | 49–51 tok/s | 38–63 tok/s | 73–83 tok/s |

Splitting is slower; A4500 alone kept for the hard suite.

## Hard suite (tools/eval/run_eval_hard.py, `EVAL_THINKING=1 EVAL_EFFORT=xhigh`), A4500 alone, 262K, DFlash

| Section | Run 1 (`EVAL_TOKEN_SCALE=5`, 10K room) | Run 2 (`EVAL_TOKEN_SCALE=50`, 102K room) | Qwen4 best (V100 lab DFlash2 1M) | Qwen4 A4500 MTP4 Q4 xhigh |
|---|---|---|---|---|
| Coding | 87.5 (dijkstra_path, knapsack cut off at 10,240) | **100** | 93.8 | 87.5 |
| Reasoning | 100 | 100 | — | 100 |
| Ifeval | 100 | 100 | 91.7 | 83.3 |
| Search | 100 | 100 | — | 87.5 |
| Agent | 100 | 100 | — | 100 |
| Longctx | 100 | 100 | — | 100 |
| Vision | not run (llama.cpp 630552e has no Glimmer 1.5 projector) | not run | — | 100 |
| Overall (vision = 0) | 83.9 | 85.7 | 96.1 | 94.0 |
| Speed | 107.7 tok/s gen, 864 tok/s prompt | — | 163–194 code | — |

Run 1 file: `hard/muse-glimmer15-a4500-dflash-262k-xhigh.json`. Run 2 was meant as a coding-only re-run but ran every section; its result file was not written (relative out-dir), the scores are in `hard-coding50.log` (cut off 0).
