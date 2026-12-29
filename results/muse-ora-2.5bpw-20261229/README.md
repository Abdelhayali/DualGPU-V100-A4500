# Muse Glimmer 1.5 30B Ora 2.5bpw (v2) on the V100 alone, 2026-12-29

File: `oracomputing/Muse-Glimmer-1.5-30B-Ora-GGUF`, `Muse-Glimmer-1.5-30B-Ora-2.5bpw.gguf` (8.88 GB, v2 of 2026-12-28, checksum verified) with the
DFlash-2 drafter of the INT4 release. Engine: our Strata v0.2.38 V100 build `strata-glimmer-0238-v100-lend` (the picture reader uses the draft
model's card memory while a picture is read). Exact drafting, on-card round loop off, pictures on the V100.
Config: `configs/strata/muse15-ora25-v100solo-loopoff-1m.json`.

## Hard suite (thinking on, xhigh, temperature 0, one run, V100 alone)

| File | Context | Score | Tokens written | tok/s over all tokens |
|---|---|---|---|---|
| **Ora 2.5-bit** | **1M** | **100 (72 of 72)**, no cut-offs | 140,722 | 68.8 |
| Ora 3.1-bit | 448K | 100 (72 of 72) | 119,758 | 62.1 |
| Coder393 Q3 | 256K | 100 (72 of 72) | 87,769 | 60.1 |

The card was at 82 C and ran at about 1,010 of 1,530 MHz when checked during the run.

## Speed at 1M (temperature 0, effort low, one answer each)

| Reading chunk | Code | Long prompt | Reading it | Writing after it | Pictures | Lowest free memory |
|---|---|---|---|---|---|---|
| 512 | 91.9 | 45,504 tokens | 688 | 64.7 | 4.3-5.8 s | 818 MiB |
| **1024 (used)** | 86.7 | 198,421 tokens | 503 | 52.4 | 4.3-5.6 s | 616 MiB |
| 2048 | 86.9 | 45,504 tokens | 774 | 88.2 | 4.3-5.6 s | 220 MiB |

A conversation that fills 1M was not tested. Raw lines: `ctxmax.txt`; scripts: `ctxmax.py`, `strata-hard.sh`.
