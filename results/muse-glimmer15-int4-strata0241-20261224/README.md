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
