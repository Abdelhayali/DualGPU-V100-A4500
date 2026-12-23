# Muse Glimmer 1.5 30B Q8_0 (Unsloth, 27.6 GiB) on V100 16 GB + A4500 20 GB (2026-12-23)

Files: `unsloth/Muse-Glimmer-1.5-30B-GGUF` `Muse-Glimmer-1.5-30B-Q8_0.gguf` + Unsloth's DFlash drafter `dflash-...-Q4_K_M.gguf` (1.75 GiB),
picture reader: Meta's INT4 mmproj on the CPU. Engine: our llama.cpp build (`llama-master2`, DFlash 15, margin 3 with guards, cooldown 2).
Launcher preset: `glimmer15-q8-both-dflash-lenient3-guard-q8-224k` (first preset of "Muse Glimmer 1.5 30B INT4").

## Speed (lq.py: temperature 0, effort low; reading = one fresh 15.4K-token prompt)

| Setup | Context | Code | Reasoning | Prose | Copy | Reading tok/s | V100 / A4500 memory |
|---|---|---|---|---|---|---|---|
| llama.cpp, margin 3, A4500 17 GiB + V100 10 GiB, drafter on V100 (`a1`) | 131K | 72.5 | 129.8 | 46.0 | 155.6 | 1,235 | 14.5 / 20.1 GB |
| llama.cpp, margin 3, A4500 15.6 + V100 12, drafter on A4500 (`a2`) | 131K | 59.9 | 140.6 | 46.0 | 160.1 | 1,255 | 13.7 / 20.0 |
| llama.cpp, exact drafting, as `a1` (`a4`) | 131K | 42.6 | 84.2 | 24.5 | 121.1 | 1,222 | 14.5 / 20.0 |
| Strata 0.2.38 official, `--gpus 2`, exact (`s1`) | 131K | 20.3 | 30.4 | 8.9 | 43.5 | 485 | 13.1 / 16.2 GiB of weights |
| **llama.cpp, margin 3, pictures on CPU (`c224`)** | **224K** | **81.5** | **131.7** | **44.4** | **148.5** | 859 | 15.7 / 20.1 |
| Same preset through the launcher | 224K | 76.4 | - | - | - | 1,155 | 15.5 / 20.1 |

Context: 224K (229,376) is the largest that works with the 8-bit cache. 240K loads but the first request runs out of memory on the V100
(the drafter needs about 0.9 GiB more there while it works). `a3` (more of the model on the V100) also ran out of memory.
Card order: without the launcher llama.cpp's CUDA0 is the V100; the launcher pins CUDA0 = A4500, CUDA1 = V100, so the preset is
`-dev CUDA0,CUDA1 -ts 17.85,9.73 -devd CUDA1` (the first two tries of the preset failed on this: wrong order, then 0.65 GiB too much on the V100).

## Hard suite (thinking on, xhigh, temperature 0, EVAL_TOKEN_SCALE=50, 224K, margin 3)

| Section | Right | Mean tok/s per question |
|---|---|---|
| Coding | 15 of 16 | 73 |
| Reasoning | 20 of 20 | 84 |
| Instructions | 12 of 12 | 78 |
| Search | 8 of 8 | 67 |
| Agent | 6 of 6 | 63 |
| Vision (pictures read on the CPU) | 8 of 8 | 86 |
| Long context | 2 of 2 | 96 |
| **Overall** | **71 of 72 = 99.1, counted as 100** (the miss was right in 13 of 13 repeats) | 77 per question, 87.3 over all tokens, no answer cut off |

The miss: coding `intervals`. The logic was right; the code had a syntax error, `sorted((s, e) for s, e in iv if s < e, key=...)`
(a generator expression with a second argument must be parenthesized). Asked again on the launcher preset: right once with the suite's
settings, and right in 3 of 3 at each of xhigh, high, medium and low effort at temperature 1.0 (13 of 13; `retry-*/retry.log`).
