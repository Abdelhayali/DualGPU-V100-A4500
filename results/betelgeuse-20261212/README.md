# Betelgeuse v0.10.0 (Betelgeuse-AI/Betelgeuse) on the A4500 - speed test only

Built from source (tag v0.10.0) with CUDA 12.9 for sm_70 + sm_86: the release's Windows zip fails on this PC
("CUDA driver version is insufficient"). Short chats, 600 tokens, temperature 0, thinking off, 16K context.

| Setup | Code | Prose | Technical |
|---|---|---|---|
| UD-IQ4_XS (32 GB), 10 expert layers in RAM, Sagittarius-A DFlash2, batched verify | 13-21 | 9-10 | 10-15 |
| GSQ IQ3_XXS fully on the GPU, Sagittarius-A, batched verify | 24-41 | 9-10 | 15-17 |
| GSQ IQ3_XXS fully on the GPU, no drafter | 30-73 | | |
| GSQ IQ3_XXS fully on the GPU, Sagittarius-A, sequential verify | 40-65 | 13-59 | 25-63 |
| Our new Strata + MTP (A4500, 1M) | 241-242 | 156-160 | 220-228 |

`--kv-placement gpu-resident` with q8_0 KV crashed at load. Betelgeuse targets 12 GB RTX 30 cards that keep
experts in RAM; on the A4500 it is 3-4x slower than our Strata, so no 1M or coding benchmark was run.

## V100 alone (fast test)

GSQ IQ3_XXS, 6 expert layers in RAM, Sagittarius-A, sequential verify, 16K: code 35-61, prose 17-57, technical 22-60 tok/s.
Our new Strata + DFlash2 on the V100 alone: code 163-194, prose 95-103 tok/s. Betelgeuse is about 3x slower here too.
