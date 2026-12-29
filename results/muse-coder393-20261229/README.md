# Muse Glimmer 1.5 30B Coder393 EfficientThink, Q3 (nerkyor, Q3_LynnStyle, 3.96 bits), 2026-12-29

A Muse Glimmer 1.5 fine-tune for coding and shorter thinking. File: `Strata/...-Q3_LynnStyle-BF16emb.gguf` (15.7 GB; the word table stays in PC RAM)
with its own DFlash-2 drafter (Q4_K_M, 1.6 GB), checksums verified. Engine: our Strata v0.2.41 build `strata-glimmer-0241-ora-solo`, unchanged. Exact drafting.
Config: `configs/strata/muse15-coder393q3-a4500solo-0241-exact-448k.json`.

## Hard suite (thinking on, xhigh, temperature 0, one run)

| Model, all on the A4500 unless noted | Context | Score | Tokens written | tok/s over all tokens | Writing time |
|---|---|---|---|---|---|
| **Coder393 Q3, pictures on the A4500** | 448K | **100 (72 of 72)**, no cut-offs | 80,002 | 95.1 | 841 s |
| Ora 3.1-bit, pictures on the V100 | 512K | 100 (72 of 72) | 102,778 | 103.7 | 991 s |
| Ora 3.1-bit, pictures on the A4500 | 1M | 100 (72 of 72) | 108,874 | 79.4 | 1,371 s |

## Speed (temperature 0, effort low, one answer each, tok/s)

| Setup | Code | Reasoning | Story | Copy | Reading 16K |
|---|---|---|---|---|---|
| Coder393 Q3, A4500, 300K | 84.7 | 203.4 | 63.4 | 223.9 | 1,066 |
| Ora 3.1-bit, A4500, 300K, same day | 126.9 | 218.5 | 50.6 | 223.8 | 1,061 |
| Coder393 Q3, V100, 64K | 83.5 | - | - | - | - |

The two models write different texts, so one code answer says little: other code answers of Coder393 at 448K ran at 90.7 and 117.5.

## Context

- A4500 with pictures: 448K leaves 596 MiB free at the lowest. 1M loads, but code drops to 16-17 tok/s. A filled context was not tested.
- V100 alone: 64K works (16.2 GB used), 128K runs out of memory.

Scripts: `sp.sh`/`vq.py` (speed), `ctxmax-a45solo.py` (context and pictures), `strata-hard.sh` (suite).
