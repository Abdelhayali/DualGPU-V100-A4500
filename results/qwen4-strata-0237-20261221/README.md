# Qwen4-35B-A3B on Strata 0.2.37 (engine 0.1.89), A4500, 1M, pictures on the V100 (2026-12-21)

Official `strata-q4-lite-0.1.89-windows-x86_64-cuda-cuda12` (SHA-256 checked) against our 0.2.33 build (0.1.83).

## Speed (tok/s)

| | 0.2.33, GSQ-RCO Q4_K_S | 0.2.37, GSQ-RCO Q4_K_S | 0.2.37, Q4_K_S, engine defaults | 0.2.37, UD-Q4_K_XL |
|---|---|---|---|---|
| Reading code, ~32K tokens (tok/s) | 2,384 | 3,838 | 3,755 | 3,053 |
| Writing code, temp 0 / 0.7 (tok/s) | 123.9-149.1 / 147.0 | 122.9-147.6 / 130.0 | 125.9-141.1 / 135.6 | 125.6-131.1 / 107.1 |
| Writing prose, temp 0 / 0.7 (tok/s) | 126.4-133.6 / 119.8 | 123.1-125.4 / 127.8 | 121.6-132.5 / 121.5 | 108.2-116.4 / 110.7 |
| Reasoning, temp 0 / 0.7 (tok/s) | 266.5-289.3 / 274.6 | 289.9-296.0 / 291.8 | 286.6-307.0 / 274.8 | 222.9-230.4 / 213.8 |
| Engine RAM | 29.6 GB | 29.6 GB | 30.6 GB | 33.0 GB |

All with BF16 n-gram table, DFlash2, KV int8; columns 1, 2 and 4 with `STRATA_RTX30_Q4_EXACT=1`.
The 0.2.33 run counted the same prompt as 40,063 tokens, 0.2.37 as 32,448-32,755 (16.8 s vs 8.5-8.7 s wall).

## Coding (16 tasks, thinking on), UD-Q4_K_XL

| Engine, setup | Coding | Missed | tok/s |
|---|---|---|---|
| llama.cpp, both cards (earlier) | 93.8 | rle | |
| Strata 0.2.26, MTP drafter, Q8 table (earlier, 99.1 overall) | 93.8 | regex | |
| Strata 0.2.37, DFlash2, BF16 table (run A) | 81.2 | regex, sudoku, rle | 146-220 |
| Strata 0.2.37, the 0.2.26 config unchanged (run B) | 81.2 | regex, sudoku, rle | 156.3 |

Runs A and B used the earlier runs' conditions (5x tokens, no reasoning_effort). With `reasoning_effort=xhigh` 0.2.37 was
worse: UD-Q4_K_XL 4/7 (missed regex, dijkstra_path, bigmul), Q4_K_S 7/9 with the exact setting, 5/7 on engine defaults
(runs stopped early). Earlier Strata runs of this model range 81.2-93.8, always missing within regex / sudoku / rle / edit / trie.
