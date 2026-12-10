# Maya v1.2.10 FITQ 4.0bpw (Qwen4-35B-A3B), speed on this PC — 2026-12-10

Engine kernel/build-maya6 (mw00/project-maya 4e6d6bf, CUDA 12.9, sm 70+86, maya-qwen4moe only). Model C:/ssd-models/qwen4-fitq
(also on D in models/qwen4-35b-a3b/fitq). 128K ctx, q8 KV, drafting auto (mtp+lookup). Test: scratchpad quick.py, greedy,
thinking off, 400 tokens; numbers are the 2nd (warm) run.

| Setup | code tok/s | prose tok/s | 8K prefill tok/s |
|---|---|---|---|
| Maya V100 only (6272 experts VRAM, 4224 RAM) | 101.6 | 90.9 | 2,416 |
| Maya A4500 only (9451 VRAM, 1045 RAM) | 67.6 | 54.5 | 2,065 |
| Maya both GPUs (all experts in VRAM) | 64.7 | 57.9 | 3,256 |
| Strata both GPUs, UD-Q4_K_XL (strata-q4-both-1m) | 109.6 | 97.0 | 2,228 |

- Model on D (hard disk): 5-6 tok/s — the n-gram table is read from the file every token; keep it on the SSD.
- Pictures: Maya runs the vision tower inside the engine (CPU when --mmproj is given); a separate reader on the V100 is refused (GENI needs --mmproj). 256x256 picture: 10.5 s first, 0.7 s again.

## V100 alone, by context (ctx.py, warm 2nd run; prompt sweep at 1M)

| Max context | code | prose | experts VRAM/RAM |
|---|---|---|---|
| 1M | 89.6 | 71.4 | 6490 / 4006 |
| 128K (earlier run) | 101.6 | 90.9 | 6272 / 4224 |

At 1M: 14K prompt 688 t/s read, 56 tok/s out; 58K 565 t/s, 39 tok/s; 115K 522 t/s, 43 tok/s (stopped there on request).

## Hard suite, reasoning on (5x tokens), V100 alone, 300K context

Overall **96.1** (gen 82.7 tok/s): coding 93.8, reasoning 100, ifeval 91.7, search 87.5, agent 100, vision 100 (on the CPU), longctx 100.
Strata both GPUs UD-Q4_K_XL for comparison: 96.4 on (catalog). Experts at 300K: 4745 VRAM / 5751 RAM.

## Prompt sweep, V100 alone, launcher preset v100-300k (sweep300k.py; Strata sweeps' filler text, 512 out)

| Prompt | Maya FITQ 300K: prefill / gen | Strata GSQ-IQ3_XXS 1M | Strata UD-IQ4_XS 1M |
|---|---|---|---|
| 1K | 632 / 38.1 | 880 / 144.5 | 679 / 101.4 |
| 4K | 1,800 / 78.0 | 2,033 / 172.0 | - |
| 16K | 2,452 / 66.8 | 2,400 / 165.5 | 2,450 / 122.4 |
| 32K | 2,475 / 68.5 | 2,391 / 160.4 | - |
| 64K | 2,434 / 59.5 | 2,306 / 152.0 | - |
| 128K | 2,290 / 41.1 | 2,199 / 143.4 | 2,170 / 107.0 |
| 256K | 2,070 / 30.3 | 1,998 / 144.3 | - |
| 252K (280K aim) | 2,027 / 30.6 | - | - |
