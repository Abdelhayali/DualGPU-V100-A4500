# ISTA GSQ-RCO Q4_K_S on the V100 alone, BF16 n-gram table, 1M context (2026-12-16/17)

Q4_K_S shard 1 from `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF` rev fb2076c (SHA-256 checked), prepared with Strata Control
0.1.82's tools (`prep_kq.py`). BF16 n-gram (PLE) table `ngram/Qwen4-35B-A3B-ngram-BF16.gguf` (40.96 GB, SHA-256 checked,
`dl_ple_bf16.py`) on C:. Engine: our lab-8860 build (CUDA 12.9, sm_70), KV int8, `--kv-resident 32768`, 1M (YaRN off).
The A4500 was stopped for these runs (Q4_K_S pins about 17 GB of RAM for the experts the V100 cannot hold).

## Speed (tok/s, median of 3; code / prose / technical) — `sweep.py`

The trunk is 20.4 GB on a 16 GB card: 5,025-5,923 of 10,240 experts sit in VRAM, 4-9% of routed experts are read over PCIe.

| Setup | Code | Prose | Technical |
|---|---|---|---|
| DFlash2 spec 8, pictures on V100, uniform profile | 123.6 | 77.7 | 105.9 |
| pictures off | 146.3 | 85.7 | 121.8 |
| pictures off + learned expert profile | 150.0 | 87.3 | 119.7 |
| pictures on + learned profile | 128.3 | 80.4 | 106.8 |
| pictures off + learned profile + `--kv-resident 20480` | **151.8** | 86.3 | 114.4 |
| own MTP drafter, draft 4, 4-bit drafter (pictures off, learned profile) | 140.5 | **91.6** | 109.0 |

The learned profile (`q4ks-learned-profile.bin`) was recorded on 16 mixed prompts that are not the speed test's prompts.
Not reached: 180 tok/s. Pictures on the V100 cost about 15% (their VRAM would hold experts).

## Coding (16 tasks, reasoning on, 5x tokens) — `coding.py`, `coding2.py`, `llama_ref.py`

| Run | Coding | Failed | tok/s |
|---|---|---|---|
| Strata, DFlash2, KV int8 | 87.5 | regex, rle | 147.7 |
| Strata, DFlash2, KV fp16 | 87.5 | sudoku, rle | 144.8 |
| Strata, lookup drafts only (spec 2) | 81.2 | regex, sudoku, rle | 84.5 |
| Strata, own MTP drafter draft 4 + 4-bit | 81.2 | regex, sudoku, rle | 133.1 |
| **llama.cpp** (bin-qwen4, same file + BF16 table, both cards, no drafter) | **87.5** | regex, sudoku | 68.9 |

llama.cpp, an independent implementation, gives the same 87.5: the score is the model on this suite, not our engine.
Every run fails within regex / sudoku / rle (greedy decoding: small numeric differences flip these borderline tasks).
For comparison IQ3_XXS and Q3_K_XXS score 93.8 on the same suite. ISTA's 100.1% is the average of AIME 2025, GPQA
Diamond and LiveCodeBench v6, a different and larger test.

Also checked: the engine stores the file's BF16 attn_k / attn_v (10 layers) as Q8_0 (#4741); a switch to keep them BF16
fails at the first window ("blk.3.attn_k.weight is not served natively"): the native path has no BF16 kernel. Removed again.

## llama.cpp on the A4500 alone (2026-12-17)

Same Q4_K_S file + BF16 n-gram table, llama.cpp build 12973, `--device CUDA1 -ngl 999 --n-cpu-moe 8` (experts of the first 8 layers
and the n-gram table in RAM), 128K, same 16-task coding test (`llama_a4500.py`).

| Run | Coding | Failed | tok/s |
|---|---|---|---|
| llama.cpp, A4500 alone | 68.8 | regex, edit, rle, spiral_gen, json_min | 40.0 |
| llama.cpp, both cards | 87.5 | regex, sudoku | 68.9 |
| Strata, V100 alone (DFlash2, KV int8) | 87.5 | regex, rle | 147.7 |

Same file and program, only the card and the expert split changed, and the score moved 18.7 points: Q4_K_S answers on this
suite swing with tiny arithmetic differences, so one 16-task run does not rank it against IQ3_XXS (93.8).

## Why the same model gave different coding scores (2026-12-17)

- **One setup repeats exactly.** Two runs of llama.cpp on the A4500 gave the same 68.8, with the same answers on every task
  (temperature 0, so the most likely word every time).
- **Different setups differ** because each card and expert split rounds the arithmetic slightly differently. When two words
  are nearly tied early in the thinking, that picks another word and the code goes another way. One task is 6.25 points.
- **Two flaws in our test, fixed:**
  1. `spiral_gen` said `diag_sum(m)` without saying m is the matrix; the model read m as the size and failed a fair reading.
     The wording now says `diag_sum(m: list[list[int]]) -> int` of the square matrix m (`tools/eval/tasks_hard.py`).
  2. The coding test did not say when an answer was cut off. It now logs tokens, `finish` (stop / length), thinking length and
     the answer per task. `edit` was cut off at the 10,240-token limit (2048 x token scale 5) before writing any code.

| llama.cpp, A4500 alone | Coding | Failed |
|---|---|---|
| old wording, 10,240 tokens (x2, identical) | 68.8 | regex, edit, rle, spiral_gen, json_min |
| fixed wording, 10,240 tokens | 75.0 | regex, edit (cut off), rle, json_min |
| fixed wording, 32,768 tokens (scale 16) | 81.2 | regex, rle, json_min |

regex, rle and json_min are real bugs in the model's code (e.g. json_min rejects any one-digit number). Scores from before
the wording fix (IQ3_XXS 93.8, Q3_K_XXS 93.8, Q4_K_S 87.5) used the old spiral_gen text.
