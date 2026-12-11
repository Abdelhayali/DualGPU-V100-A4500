# Uncensored Qwen4-35B-A3B GSQ-RCO IQ3_XXS, V100 16 GB alone: coding only (2026-12-11)

Strata 0.1.77 (CUDA 12.9), 1M context, YaRN off, `--deterministic`, reasoning on (5x tokens), coding category only (16 tasks, 6.25 each).

| Model | n-gram table | Coding | Failed | Gen tok/s | Config |
|---|---|---|---|---|---|
| aimlapi Uncensored 1.8 (RCO layout) | its own IQ4_NL (in the file) | 62.5 (twice, same 6 tasks) | calc, regex, dijkstra_path, bigmul, edit, sudoku | 138 | [config](../../configs/strata/qwen4u-v100only-aimlapi-iq3-xxs-1m.json) |
| aimlapi Uncensored 1.8 (RCO layout) | base Q8_0 | 87.5 | edit, trie | 144 | [config](../../configs/strata/qwen4u-v100only-aimlapi-iq3-xxs-1m-q8ngram.json) |
| [Abiray](https://huggingface.co/Abiray/Qwen4-35B-A3B-GSQ-RCO-Uncensored-abliterated-GGUF) abliterated | base Q8_0 | 87.5 | regex, sudoku | 138 | [config](../../configs/strata/qwen4u-v100only-abiray-iq3-xxs-1m.json) |
| [tanarchy](https://huggingface.co/tanarchy/Qwen4-35B-A3B-Uncensored-GSQ-RCO-GGUF) uncensored | base Q8_0 | **93.8** | sudoku | 147 | [config](../../configs/strata/qwen4u-v100only-tanarchy-iq3-xxs-1m.json) |

Cause of the low score: the 4-bit (IQ4_NL) n-gram table inside the aimlapi file. Abiray ships the base Q8_0 table
byte for byte (same sha256 as ISTA-DASLab's), so the uncensored builds keep the base table; with it, coding goes 62.5 -> 87.5.
The best uncensored build is tanarchy's: 93.8, the same as the normal GSQ IQ3_XXS.
Files: tanarchy shard 1 sha256 5f8f7c04... (matches its SHA256SUMS), Abiray shard 1 d86ccded..., aimlapi 4029e79c...
