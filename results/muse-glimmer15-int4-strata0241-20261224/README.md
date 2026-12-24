# Muse Glimmer 1.5 30B, Meta INT4-Q4_K, on official Strata 0.2.41: hard suite 100 on the A4500 alone (2026-12-24)

Setup: `configs/strata/muse15-int4-a4500-0241-exact-300k.json` (A4500 only, 300K, exact DFlash-2 drafting, `--kv auto` = Q4_1 for the global layers).
Suite: thinking on, xhigh, temperature 0, EVAL_TOKEN_SCALE=50, no expert section.

| Section | Right | Mean tok/s per question |
|---|---|---|
| Coding | 16 of 16 | 115 |
| Reasoning | 20 of 20 | 124 |
| Instructions | 12 of 12 | 120 |
| Search | 8 of 8 | 90 |
| Agent | 6 of 6 | 47 (short last step only) |
| Vision | 8 of 8 | 149 |
| Long context | 2 of 2 | 149 |
| **Overall** | **72 of 72 = 100** | 115 per question, 132.7 over all tokens, no answer cut off |

Pictures (`vis.py`): a new one 30-37 s, a repeated one about 1 s. `--vision-mode gpu` gives the same times: the engine falls back to the CPU.
Speeds by context size and the 1M setup: `../strata-0241-muse-20261223`.

## Pictures on the V100 (our build, `kernel/patches/strata-0241-glimmer-vision-card.patch`)

`GLIMMER_VISION_DEVICE=N` runs the whole picture reader on card N and keeps it loaded there (7.3 GB as FP32 on the V100). The engine's fast picture
path needed BF16 matrix units (compute capability >= 8.0) and a BF16 picture reader; it now also runs in FP32 on older cards and unpacks quantized
readers (Q4_K, Q8_0) while loading. If the card fails, the picture is read on the CPU.

| New picture | CPU (official 0.2.41) | V100 | Similarity to the CPU result (worst token) |
|---|---|---|---|
| h_table_sum, 312 tokens: reading only | 27.3 s | 0.57 s | 1.000000 |
| h_chart_value, 390 tokens: reading only | 34.2 s | 0.77 s | 0.999997 |
| h_chart_value through the server, until the answer starts | 35.1 s | 1.9 s | same answer |
| First picture after loading, through the server | 29.7 s | 6.6 s (loads the reader, 3.9 s) | same answer |

A first version that kept the path's BF16 format between the steps was as fast but drifted (worst token 0.49), so it was dropped.
Suite pictures with this build: 8 of 8 right (`vis-suite.json`, 0.4-1.0 s of reading each). Text on this build: same output as the official one on the four
speed prompts, code 113, reasoning 252, prose 54, copy 218, reading 984 tok/s.

Through the launcher (first picture includes loading the reader): 300K preset code 112.6 tok/s, pictures 8.6 s first, then 1.9 s; 1M preset (V100 holds 4 layers,
the drafter and the reader) code 72.0 tok/s, pictures 9.6 s first, then 2.0 s. All four answers right.
