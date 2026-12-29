# Muse Glimmer 1.5 30B Coder393 EfficientThink, Q3 (nerkyor, Q3_LynnStyle, 3.96 bits), 2026-12-29

A Muse Glimmer 1.5 fine-tune for coding and shorter thinking. File: `Strata/...-Q3_LynnStyle-BF16emb.gguf` (15.7 GB; the word table stays in PC RAM)
with its own DFlash-2 drafter (Q4_K_M, 1.6 GB), checksums verified. Engine: our Strata v0.2.41 build `strata-glimmer-0241-ora-solo`, unchanged. Exact drafting.
Configs: `configs/strata/muse15-coder393q3-a4500solo-0241-exact-448k.json` (A4500 alone), `...-v100solo-loopoff-256k.json` (V100 alone, pictures on
it too), `...-v100-loopoff-256k.json` (V100, pictures on the A4500). The V100 ones use our Strata v0.2.38 build `strata-glimmer-0238-v100-lend`.

## Hard suite (thinking on, xhigh, temperature 0, one run)

| Model, all on the A4500 unless noted | Context | Score | Tokens written | tok/s over all tokens | Writing time |
|---|---|---|---|---|---|
| **Coder393 Q3, pictures on the A4500** | 448K | **100 (72 of 72)**, no cut-offs | 80,002 | 95.1 | 841 s |
| **Coder393 Q3, V100 alone, pictures on the V100** | 256K | **100 (72 of 72)**, no cut-offs | 87,769 | 60.1 | 1,460 s |
| Coder393 Q3, V100, pictures on the A4500 | 256K | picture part only: 8 of 8 | 3,766 | 78.9 | 48 s |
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
- V100: 128K ran out of memory with the automatic (8-bit) context and 2048-token reading chunks; with a 4-bit context (`--kv q4_1`) and 256-token chunks 256K loads.
  At 256K part of the context lies in PC RAM (320 MB in the V100-alone setup).
- After a 45,504-token prompt at 256K the V100 wrote 60-61 tok/s and read 492 tok/s (measured with pictures on the A4500). A filled 256K was not tested.
- Lowest free memory on the V100: 3 MiB with pictures on the A4500, 66 MiB at 128K alone. All numbers per setup: `ctxmax.txt`.

## Pictures on the V100 (GLIMMER_DRAFT_LEND=1)

The model fills the card, so the picture reader had no room. The draft model does not run while a picture is read, so its weights now lie in one
block (1,699 MiB) that the reader uses meanwhile; they are copied back from PC RAM right after. A picture takes 5-6 s instead of 29-103 s on the CPU.
The PC RAM copy is taken from the card before the first picture, because the engine reorders weights in place after loading: a copy made at load
gave a wrong draft model and 21 tok/s after a picture. Patch: `kernel/patches/strata-0238-glimmer-draft-lend.patch`.

Scripts: `sp.sh`/`vq.py` (speed), `ctxmax-a45solo.py` (context and pictures), `ctxmax.py` (the same on the V100), `strata-hard.sh` (suite), `strata-vision.sh` (picture part).
