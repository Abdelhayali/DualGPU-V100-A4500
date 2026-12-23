# DeepSeek-V4.1-Flash-1214 on V100 16 GB + A4500 20 GB, 64 GB RAM (Strata 0.2.39) - too slow here, removed

Model: `ISTA-DASLab/DeepSeek-V4.1-Flash-1214-GSQ-RCO-GGUF`, IQ1_S (1.50 bpw, 103.8 GB in 5 parts, the smallest public build) + Engram table
IQ4_NL (110.6 GB). Engine: `strata-dsv41` 0.1.91 from Niko1221/Strata v0.2.39 (official Windows CUDA 12 build), both cards (`--gpus 0,1`),
no drafter, no pictures, 32K context. CPU: Xeon E5-2660 v4 (14 cores, 2.0 GHz, AVX2). Script: `dsq.py`, temperature 0, effort low.

| Test | Model files on | Engram table on | RAM store | Writing tok/s (code / reasoning / prose / code 2) | Reading tok/s |
|---|---|---|---|---|---|
| t1 | new SATA SSD (0.41 GB/s) | hard disk | auto 37.3 GB, LRU | 2.1 / 3.2 / 1.9 / 2.0 | 1.6-1.9 (50-90-token prompts) |
| t2 | new SATA SSD | hard disk | 44 GB, LFU | 2.0 / 2.4 / 1.5 / (not finished) | 1.6-2.5 |
| t3 | NVMe C: for 3 of 4 parts (1.68 GB/s) | hard disk | 44 GB, LFU | stopped while loading | - |

Loaded in 104 s. Placement the engine chose: 3,776 of 15,360 routed experts in VRAM (24.4 GB: 10.6 on the V100 for layers 0-18, 13.8 on the
A4500 for layers 19-39), 11,584 experts (74 GB) left for the CPU lane, of which the RAM store can hold about half; the rest is read from the
model's files on demand, 10.3 MB an expert. The CPU lane computed 72% of the routed experts at first and 33-35% after the engine had swapped
hot experts into VRAM. All runs were still warming up (RAM available fell from 46 to 12-14 GB during five prompts), so these are not
steady-state numbers. Estimate for a warm state here: about 5-8 tok/s (a third of the experts on a 2.0 GHz CPU, and a cold part always on disk).

Decision (owner): below 30 tok/s, so stopped and removed (model files deleted from C:, D: and E:). The engine download stays in
`kernel/dl-strata-0239`. The 1.25 bpw build that Strata's 12-16 GB numbers use is not on Hugging Face (the file names its catalog expects
return 404). Strata's own published numbers: Tesla V100 32 GB 20-23 tok/s, RTX 3060 12 GB 24-32 tok/s with the 1.25 bpw build.
