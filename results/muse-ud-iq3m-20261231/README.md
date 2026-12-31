# Muse Glimmer 1.5 30B UD-IQ3_M (Unsloth Dynamic 3-bit) on the V100 alone, 2026-12-31

File: `Muse-Glimmer-1.5-30B-UD-IQ3_M.gguf` (unsloth/Muse-Glimmer-1.5-30B-GGUF, 13.35 GB, checksum verified) with Meta's DFlash drafter (INT4-Q4_K).
Engine: our Strata v0.2.38 V100 build `strata-glimmer-0238-v100-lend`, unchanged. Exact drafting, on-card round loop off, pictures on the V100.
Config: `configs/strata/muse15-udiq3m-v100solo-loopoff-448k.json`. Chosen because Kindex (kindex.kaitchup.com) rates it 91.1 of 100.

## Hard suite (thinking on, xhigh, temperature 0, one run each, V100 alone, pictures on the V100 except as noted)

| File | Kindex | Context | Score | Tokens written | tok/s over all tokens |
|---|---|---|---|---|---|
| **UD-IQ3_M** | 91.1 | 448K | **100 (72 of 72)**, no cut-offs | 109,124 | 66.7 |
| Ora 3.1-bit | 77.5 | 448K | 100 | see its README | 62 |
| Ora 2.5-bit v2 | 29.1 | 1M | 100 | 140,722 | 68.8 |
| Coder393 Q3 | not listed | 256K | 100 | 87,769 | 60.1 |

The runs are from different days; a few tok/s between them mean little.

## Context (one short answer each; `ctxmax.py`, all lines in `ctxmax.txt`)

| Context | Chat memory | Reading chunk | Code, first / last answer, tok/s | 51K prompt: read / write, tok/s | Picture | Lowest free memory |
|---|---|---|---|---|---|---|
| 128K | q8_0 | 256 | 67.3 / 69.6 | - | 4.6-6.0 s | 121 MiB |
| 256K | q4_1 | 256 | 93.6 / 75.3 | - | 36-104 s (out of card memory, read on the CPU) | 2 MiB |
| 256K | q4_1 | 512 | 72.2 / 77.1 | - | 4.2-5.5 s | 11 MiB |
| 256K | q8_0 | 512 | failed: cublasGemmEx status 7 | - | - | - |
| 384K | q4_1 | 256 | 70.8 / 76.7 | - | 4.5-6.1 s | 70 MiB |
| 384K | q4_1 | 512 | 71.5 / 57.8 | 618 / 46.3 | 4.3-5.5 s | 4 MiB |
| 384K | q8_0 | 512 | 69.8 / 61.1 | 155 / 11.5 | 4.4-5.7 s | 18 MiB |
| **448K (used)** | q4_1 | 512 | 71.7 / 55.6 | 582 / 44.1 | 4.3-5.7 s | 69 MiB |

At 448K 840 MB of the context lies in PC RAM. A filled 448K was not tested. All picture answers were right.
