# Strata 0.2.41 (strata-glimmer 0.1.93, official Windows CUDA 12 build) with Muse Glimmer 1.5: V100 and A4500 (2026-12-23/24)

Exact DFlash drafting, temperature 0, effort low, same flags for every row of a card (`--host-selector 0 --prefill-chunk 2048 --kv auto`, 128K unless
noted), script `vq.py`. The two cards were tested at the same time; per card the order was old - new - new - old. Reading = one fresh 15.4K-token prompt.

## Tesla V100 16 GB, 3-bit GSQ-RCO IQ3_XXS

| Engine | Code | Reasoning | Prose | Copy | Reading tok/s | ms per code round |
|---|---|---|---|---|---|---|
| **Our V100 engine (on 0.2.38)** | **91.1 / 86.2** | **156 / 148** | **43 / 41** | **236 / 222** | **838 / 771** | 50-53 |
| Strata 0.2.41 official | 44.3 / 43.0 | 88 / 86 | 20 / 19 | 49 / 48 | 520 / 505 | 97-99 |

Official 0.2.38 on this card and file was 12.6 code / 322 reading (`pr-abba.log`, other day). 0.2.41 merged PR 10799 (Volta), not our PR 11004.

## RTX A4500 20 GB

| Engine, file, context | Code | Reasoning | Prose | Copy | Reading tok/s | ms per code round |
|---|---|---|---|---|---|---|
| Strata 0.2.38, 3-bit, 128K | 70.0 / 67.7 | 135 / 131 | 36 / 35 | 196 / 190 | 849 / 823 | 66-68 |
| Strata 0.2.41, 3-bit, 128K | 71.3 / 71.0 | 182 / 181 | 42 / 41 | 182 / 181 | 957 / 950 | 52-53 |
| Strata 0.2.41, Meta INT4 Q4_K, 128K | 112.3 | 250 | 54 | 213 | 969 | 41 |
| **Strata 0.2.41, Meta INT4 Q4_K, 300K** (19.5 GB) | **111.5** | **247** | **53** | **212** | **963** | 42 |
| Same, 300K, `--kv q8_0` (19.8 GB) | 35.9 | 76 | 17 | 93 | 948 | 139 |

`--kv auto` picks Q4_1 for the 13 global layers and FP16 for the sliding-window layers. The texts differ between engines (rounding), so tokens per
round differ too: ms per round is the fairer engine comparison. The INT4 rows are single runs. Hard suite and pictures: `../muse-glimmer15-int4-strata0241-20261224`. Not tested: long filled contexts.

## Largest context, Meta INT4 on 0.2.41, exact (2026-12-24)

| Setup | Context | Code | Reasoning | Prose | Copy | Reading tok/s | Engine memory |
|---|---|---|---|---|---|---|---|
| A4500 alone | 300K | 111.5 | 247 | 53 | 212 | 963 | 17.9 GiB |
| A4500 alone | 350K | 111.4 | 250 | 54 | 214 | - | 18.14 GiB |
| A4500 alone | 400K | 63.9 | 203 | 44 | 191 | 966 | 18.34 GiB, card overflows |
| A4500 alone | 512K | 31.0 | 74 | 16 | 84 | 947 | 18.78 GiB, card overflows |
| Drafter + layer 0 on the V100 (16-bit cache by `auto`) | 128K | 79.9 | 165 | 40 | 196 | - | 3.6 + 16.3 GiB |
| **Drafter + 4 layers on the V100, `--kv q4_1`** | **1M** | **70.8** | **162** | **45** | **199** | **990** | 4.7 + 17.7 GiB |

Drafter on the V100: `--gpus 2 --split-layer N` with `GLIMMER_DRAFT_DEVICE=0`, V100 as device 0. The engine needs at least one layer per card, so the
drafter alone cannot move without changing the source. With `--kv auto` 512K and 1M ran out of memory. Single runs, short prompts: a filled 1M
context was not tested. Through the launcher: 300K preset code 111.9, 1M preset code 63.6.
