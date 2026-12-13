# N-gram table (PLE) BF16 instead of Q8_0 (2026-12-14)

Strata lab-8860 + DFlash2 + KV int8, V100 alone, GSQ-RCO IQ3_XXS, 1M, pictures on. Only `--ple-gguf` changed:
ISTA-DASLab `ngram/Qwen4-35B-A3B-ngram-BF16.gguf` (41 GB) instead of the Q8_0 table (21.8 GB), both read from the SSD.

| | BF16 table | Q8_0 table |
|---|---|---|
| Code chat tok/s | 166-192 | 163-194 |
| Prose chat tok/s | 97-101 | 95-103 |
| 256K prompt writing / reading | 174 / 2,072 | 171 / 2,072 |
| Coding, reasoning on (3 runs vs 2 the same day) | 75.0, 68.8, 68.8 | 93.8, 93.8 |

Same speed, but coding drops every time (calc, dijkstra_path, intervals, bigmul fail besides sudoku). The post's claim
does not hold on Strata here; Strata may read the BF16 table differently from llama.cpp. Full suite not run. Kept Q8_0.
