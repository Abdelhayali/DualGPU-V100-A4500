# Muse Glimmer 1.5 30B UD-Q5_K_XL (Unsloth Dynamic 5-bit) on both cards, full 1M context, 2026-12-31

File: `Muse-Glimmer-1.5-30B-UD-Q5_K_XL.gguf` (unsloth/Muse-Glimmer-1.5-30B-GGUF, 21.8 GB, checksum verified), Meta's DFlash drafter (INT4-Q4_K). Kindex: 99.3 of 100 (Q8_0: 99.8).
Cards: Tesla V100 16 GB + RTX A4500 20 GB. 20 layers and the drafter on the V100, the rest on the A4500, chat memory q4_1, exact drafting, pictures on the A4500 (streamed).
Config: `configs/strata/muse15-udq5kxl-both-0238q5-exact-1m.json`.

## Engine: fast Q5_K on the V100

The two-card build of 24 December had no tensor-core code for Q5_K: 25 of 181 matrices on the V100 took the slower INT8 path. Rebuilt from the current source
(`strata-glimmer-0238-both-q5`) none does.

| Engine, 300K, 20 layers on the V100 | Code, first / last answer, tok/s | 51K prompt: read / write, tok/s |
|---|---|---|
| Q5, build of 24 December | 38.2 / 43.4 | 893 / 38.9 |
| **Q5, new build** | 61.1 / 59.9 | 907 / 51.8 |
| Q8_0, build of 24 December | 62.7 / 54.5 | 873 / 53.5 |
| Q8_0, new build | 62.7 / 54.6 | 879 / 52.3 |

## Q5 against Q8 on the new build (300K, tok/s, one answer each, effort low, `speed.txt`)

| File | Code | Reasoning | Story | Copy | ms per round (code) | Lowest free memory V100 / A4500 |
|---|---|---|---|---|---|---|
| Q8_0, 20 layers on the V100 | 62.9 | 106.8 | 34.4 | 157.8 | 69 | 0.9 / 0.3 GB |
| Q5, 20 layers | 60.9 | 104.5 | 33.7 | 141.7 | 66 | 3.8 / 5.4 GB |
| Q5, 26 layers | 62.8 | 92.4 | 34.5 | 155.9 | 64 | 1.4 / 7.7 GB |

Q5 is not faster than Q8 (the reason was not looked into). What it gives is context.

## Full 1M context

| Prompt | Reading, tok/s | Writing after it, tok/s | Code in a short chat, tok/s | Pictures | Lowest free memory V100 / A4500 |
|---|---|---|---|---|---|
| 51K | 891 | 51.5 | 60.6 | 3 of 3, 4-11 s | 2.7 / 3.6 GB |
| 193K | 636 | 38.2 | 61.0 | 3 of 3, 4-6 s | 2.7 / 3.6 GB |

All of the context lies on the cards. A filled 1M was not tested.

## Hard suite (thinking on, xhigh, temperature 0, one run, 1M setup)

**100 (72 of 72)**, no cut-offs, 112,790 tokens at 64.7 tok/s.

Scripts: `ctxmax.py` (context, pictures, long prompt), `vq.py` / `speed4.sh` (speed), `strata-hard.sh` (suite). All context lines: `ctxmax.txt`.

Launcher option `udq5kxl-both-exact-1m` (2026-12-31): loaded through the Launcher in 73-78 s, code 61.5 tok/s, test picture read right.
