# Lapilli v0.14.0-v100.1 (Basalt for V100), Qwen4-35B-A3B NVFP4, one V100 16 GB

18 Dec 2026. Engine: https://github.com/chris83-dev/lapilli-v100 (prebuilt Windows archive, CUDA 12 DLLs added).
Pack: `jesdga/Qwen4-35B-A3B-Basalt`, `Qwen4-35B-A3B-NVFP4.basalt`, revision `48ac2749` (45.4 GB).
Card: Tesla V100-SXM2 16 GB alone (nvidia-smi 0), 230 W limit, 64 GB RAM, Windows 11. Context: bench default.

Command: `bin\basalt-bench.exe --model <pack> -t conv,struct,prose -r 2 --seed 7 -- --gpu 0 --kv int8`
(run 1: one pass, fp16 KV, plus `-p 16384`).

| Run | Speed conv (tok/s) | Speed struct (tok/s) | Speed prose (tok/s) | 16K prompt reading |
|---|---|---|---|---|
| Run 1 (cold) | 9.2 | 67.6 | 8.6 | engine exited during the request |
| Run 2, pass 1 | 10.4 | 62.7 | 8.5 | not run |
| Run 2, pass 2 (warm) | 11.8 | 141.7 | 9.9 | not run |
| Author's figures, V100 32 GB | 142 | 180 | 131 | 3,201 |

Draft acceptance (run 2): conv 62.9%, struct 81.1%, prose 56.5%.

Why it is slow on 16 GB: the expert cache holds 7,248 of 10,240 experts on the card (11.95 GiB); the other 2,992
stay in RAM (7.85 GiB page-locked) and are computed on the CPU (AVX2, no AVX-512). Load time about 255 s.

Not a usable setup on this card. Files: `bench-v100-16gb.log`, `bench-v100-16gb-r2.log`, `logs2/`.
