# NemoChonk on Strata v0.2.48 (engine 0.1.100) against our two-card engine, 2026-12-31

Cards: RTX A4500 20 GB + Tesla V100 16 GB, 64 GB RAM, Windows 11. File: ISTA GSQ-RCO IQ3_XXS GGUF (37.0 GB) in every run, DMTP-5 drafts, no margin, pictures on the CPU, temperature 0.
Engine tested: the release file `strata-nemochonk-0.1.100-windows-x86_64-cuda-cuda12.tar.gz`, checksum verified, run under the 0.2.41 Control server, with `--peer-device 1 --peer-pool` (both cards, the rest of the experts in RAM).

| tok/s | Ours (0.2.41 + hybrid patch), 512K | v0.2.48, 512K | v0.2.48, 128K | v0.2.48, 512K, V100 as main card |
|---|---|---|---|---|
| Reading 7.6K | 1,314 | 1,227 | 1,197 | 1,231 |
| Reading 28.5K | 1,297 | 1,334 | 1,327 | 1,261 |
| Reading 95K | 1,202 | 1,260 | not run | 1,182 |
| Writing code | 93.3 / 97.2 | 40.1 / 41.4 | 42.7 | 53.8 |
| Writing prose | 84.8 / 84.1 | 35.3 / 35.4 | 37.6 | 48.7 |
| Reasoning | 126.9 / 127.0 | 60.5 / 61.5 | 64.6 | 73.8 |
| Least free RAM | 29.3 GB | 13.9 GB | 19.5 GB | 17.9 GB |

Two numbers = two runs; every other cell is one run. The automatic two-card mode (TP=2) is only for matched cards and was not tried. `--layer-split` does not read GGUF files.
Result: reading is within about 9% either way, writing is about half as fast. Our engine stays. No accuracy test was run on v0.2.48.

`no-usecounts/`: a first run of our engine without the expert use-count file (wrong path in the test): code 63-72 tok/s. Not a valid baseline; it shows what the use counts are worth.
Scripts: `nemotry.py`, `part2.sh`.
