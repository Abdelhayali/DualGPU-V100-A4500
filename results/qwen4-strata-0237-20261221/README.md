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

## Why 0.2.37 scores lower, and the fix (same day)

On sm_86 the old engines print "19 exact speed switches on by default"; 0.1.89 prints "31 speed switches" (not "exact"). The 12 new ones:
`RTX30_Q4 KQP_CUDA KQP_CUDA_FAST HC_BF16TC K256_CPASYNC PF_GEMM_W8A8 PA_I8_TR DQ_FAST Q8_V70 MMVQ_IL_86Q ATTN_PF UC_SWZ`
(the log says of one: "W8A8 INT8 Tensor Core path active ... not bit-exact to FP16").

UD-Q4_K_XL, Q8 n-gram table, MTP drafter, A4500, 16 coding tasks, thinking on, 5x tokens, no reasoning_effort:

| Setup | Coding | Missed | Coding tok/s | Reading code tok/s | Writing code tok/s |
|---|---|---|---|---|---|
| 0.1.77 (old engine), today | 93.8 | edit | 158.1 | | |
| 0.1.89 as shipped | 81.2 | regex, sudoku, rle | 156.3 | 3,053 (DFlash2 + BF16 run) | 125.6-131.1 |
| 0.1.89, `STRATA_PF_GEMM_W8A8=0 STRATA_PA_I8_TR=0 STRATA_RTX30_Q4_EXACT=1` | 93.8 | sudoku | 145.9 | 2,787 | 114.5-117.4 |
| **0.1.89, the 12 new switches set to 0** (`test-qwen4-a4500-0237-ud-exact19.json`) | **100** | none | 152.2 | 2,882 | 123.8-127.4 |

GSQ-RCO Q4_K_S + BF16 table, DFlash2, the 12 switches set to 0 (`test-qwen4-a4500-0237-q4ks-exact19.json`): reading 2,398 tok/s
(as shipped 3,838; 0.1.83 2,384), code 119.9-157.5, reasoning 271.1-280.5 tok/s; coding stopped at 10/14 (missed regex, edit, sudoku, rle).

Not done: a full (all sections) run with the fix, a repeat of the 100, which of the 12 switches matter one by one,
UD-Q4_K_XL + BF16 table with the fix.

## Speed options for UD-Q4_K_XL with the fix (2026-12-22, 0.1.89, 12 switches off, Q8 table, temp 0 / 0.7, tok/s)

| Setup | Reading code | Code | Prose | Reasoning | Coding |
|---|---|---|---|---|---|
| A4500, MTP draft 3 (baseline) | 2,882 | 123.8-127.4 | 119.3-127.5 | 144.1-177.4 | 100 at 152.2 |
| S1: A4500, DFlash2 | 2,867 | 114.1-131.8 / 112.5-121.3 | 115.2-116.8 / 101.8-113.1 | 228.3-237.8 / 232.5-236.8 | |
| S2: A4500, MTP draft 4, 4-bit drafter | 2,863 | 123.1-126.7 / 116.2-119.1 | 117.7-118.5 / 107.8-111.7 | 171.4-172.7 / 162.7-173.6 | |
| S3: A4500 + V100 peer tier, MTP draft 3 | 2,382 | 148.2-148.3 / 125.2-141.5 | 124.5-127.1 / 119.9-121.4 | 182.1-182.8 / 177.3-179.3 | |
| **S4: A4500 + V100 peer tier, DFlash2** | 2,383 | **159.2-167.9** / 122.6-130.7 | 117.9-123.4 / 106.7-111.1 | **242.5-244.9** / 226.4-227.3 | **100 at 177.3** |

S3/S4: `--peer-device 1` puts the 4,237 experts the A4500 cannot hold on the V100 (8.29 GiB): 10,240 of 10,240 on the GPUs.
Preset: `strata-0237-ud-q4kxl-both-exact-dflash2-1m` (`configs/strata/qwen4-both-ud-q4kxl-0237-exact-dflash2-1m.json`).

## Full test on S4 and why its three misses happen (2026-12-22)

S4 (preset `strata-0237-ud-q4kxl-both-exact-dflash2-1m`), thinking on, 5x tokens, no reasoning_effort: **95.2 overall at 168.3 tok/s**
(coding 100, reasoning 100, ifeval 91.7, search 75.0, agent 100, vision 100, longctx 100); expert section 4 of 8 (not in overall).

Instruction + search sections (20 questions) repeated:

| Run | Right | Missed | tok/s |
|---|---|---|---|
| S4, default thinking (twice, identical answers) | 17/20 | cat 25 words, Tour de Volta, Zentrolite | 153.2 |
| S4, reasoning_effort xhigh | 16/20 | the same + directeur sportif | 152.7 |
| S4, reasoning_effort low | 17/20 | cat 25 words, numbers 1-20, directeur sportif | 149.7 |
| 0.1.77 (old engine), A4500, MTP, default thinking | 18/20 | Zentrolite, directeur sportif | 154.2 |

- cat: 25 words but with commas (a rule miss).
- search misses: the first search returns the answer; the model then keeps searching to verify the made-up name, gets "No results found"
  from the test's small web, and either says the thing does not exist or uses all 6 steps and gives no final answer (empty reply).
  The old engine does the same on 2 of 8 search questions (12 searches on Zentrolite), so this is the model on this test, not 0.1.89.

## Old 99.1 setup repeated, and step-by-step traces (2026-12-22)

Instruction + search sections, default thinking: the 99.1 setup (0.1.74, A4500, MTP 4, `qwen4-a4500-q4-1m.json`) now gets 19/20
(misses Zentrolite) at 136.5 tok/s; S4 got 17/20 at 153.2 tok/s. `trace-search.py` then asked three search questions once more
per engine (`trace-old0174.json`, `trace-s4.json`), as the test does:

| Question | 0.1.74: test / trace | S4: test (twice) / trace |
|---|---|---|
| Tour de Volta | right / wrong | wrong, wrong / marked right, but the reply says the race does not exist |
| Zentrolite | wrong / wrong | wrong, wrong / wrong |
| directeur sportif | right / right | right, right / wrong |

- Correction to the section above: S4's answers do not always repeat at temperature 0; both engines change answers between runs.
- Both engines find the fact in search round 1, then doubt that the made-up name exists and search again. The wording of the thinking splits
  within the first 80-200 characters; which follow-up searches come next decides whether an answer is written within the 6 rounds.
- The grader only looks for words, so a reply that names the fact but refuses it counts as right. That includes Zentrolite in the
  4 December 99.1 run ("I can't give you a reliable answer here"): 99.1 is partly a grading artefact.
- One run per setup cannot rank these engines on the search section.
