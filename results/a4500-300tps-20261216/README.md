# A4500 toward 300 tok/s (2026-12-16)

Lab-8860 Strata engine, GSQ-RCO IQ3_XXS unless noted, MTP drafter, KV int8, 1M context, run in launcher slot 2
(A4500) while the user's V100 model ran in slot 1. Speed only: median of 3 runs per prompt (tok/s, writing).

| Setup | Code | Prose | Technical |
|---|---|---|---|
| draft 3, min-p 0.5 (current A4500 preset) | 242 | 157 | 227 |
| draft 4, min-p 0.5 | 263 | 154 | 235 |
| draft 5, min-p 0.4 | 264 | 139 | 221 |
| draft 6, min-p 0.3 | 258 | 121 | 209 |
| **draft 4, min-p 0.5, 4-bit drafter (`--mtp-q4 all`)** | **273** | **156** | **247** |
| Q3_K_XXS, draft 3 | 219 | 163 | 205 |
| Q3_K_XXS, draft 4, 4-bit drafter | 248 | 157 | 222 |

Best: draft 4 + `--mtp-q4 all`, +13% code, +9% technical, prose same. 300 not reached. Quality not tested yet.

Memory placement (engine log): all 10,240 experts in A4500 VRAM; KV 99.9% VRAM hits; in RAM/SSD only the n-gram
table (22 GB file, read per token from SSD) and the BF16 token embedding (970 MiB mapped host memory). Pictures
already run on the V100. The engine has no flag to put the n-gram table on the other GPU except a layer split.

**PC crash:** the next test (`--ple-io ram`, table loaded into RAM) started while the V100 model was loaded; free RAM fell
to 0.5 GiB and the PC hard-reset at 08:14 (Kernel-Power 41). Not finished: `--ple-io ram`, no-table ceiling, min-p 0.6.
Run them only with no other model loaded.

## Loaded as the main model (slot 1, nothing else loaded), pictures on the V100

`configs/strata/qwen4-a4500-lab8860-mtp4q4-1m.json`, script `speed_loaded.py`: code 276, prose 157, technical 247 tok/s;
16K prompt 255 tok/s writing, 3,569 t/s reading, first word after 4.7 s (old A4500 preset at 16K: 221 / 3,380 on 0.1.81 test).

## Full suite at xhigh (EVAL_EFFORT=xhigh, thinking on, token scale 5)

| | A4500 preset (MTP draft 3), high | Draft 4 + 4-bit drafter, xhigh |
|---|---|---|
| Overall | 94.9 | 94.0 |
| Coding | 93.8 | 87.5 (bigmul, sudoku) |
| ifeval / search | 83.3 / 87.5 | 83.3 / 87.5 |
| reasoning, agent, vision, longctx | 100 | 100 |
| Writing in the suite | 208 tok/s | 223 tok/s |

Added to the launcher by the user's choice as "MAX SPEED" (`strata-lab-mtp4q4-a4500-1m`), after the A4500 preset.
A first run at the default effort (high) was stopped after a few tasks when the user asked for xhigh (`full-high-aborted.log`).

## Q3_K, same A4500 setup (draft 4 + 4-bit drafter, pictures on V100), xhigh

Speed: code 224, prose 136, technical 203 tok/s; 16K prompt 212 tok/s writing, 1,206 t/s reading (first word 13.7 s).
Full suite at xhigh: **90.2** (coding 93.8, reasoning 100, ifeval 75.0, search 62.5, agent/vision/longctx 100), 188 tok/s.
Slower and lower than IQ3_XXS with the same setup (94.0, 223 tok/s): not added.
