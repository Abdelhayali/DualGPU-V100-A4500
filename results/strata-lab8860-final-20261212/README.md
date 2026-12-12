# New Strata (cobra91 lab/best-qwen4-8860) on Qwen4-35B-A3B GSQ-RCO IQ3_XXS, 1M, YaRN off

Engine: `cobra91/Strata-DualGPU` branch `lab/best-qwen4-8860` (a5233a6: Strata #9141 + #8859 + #8806), built here with CUDA 12.9 for sm_70 + sm_86
(`kernel/build-strata-lab8860.bat`, patch `kernel/patches/strata-lab8860-cuda12-green-ctx.patch`: CUDA 12 has no green-context alignment fields).
Drafter: RadixArk/Qwen4-35B-A3B-Dflash2 packed to q4_0 (sha-256 5998c272..., same as the branch notes). Hard suite reasoning on (5x tokens).

## V100 16 GB alone, pictures on V100 (config `configs/strata/qwen4-v100only-lab8860-dflash2-kvint8-1m.json`)

| | New Strata, DFlash2, KV int8 | Old Strata 0.1.77, MTP, KV int8 |
|---|---|---|
| Hard suite | **96.1** | 96.1 |
| Coding | 93.8 (sudoku) | 93.8 |
| Short chats, writing | code 163-194, prose 95-103, technical 151-158 tok/s | about 150 / 105 / 140 |
| Writing, average in the suite | **178 tok/s** | 143 tok/s |

Pictures off (`v100only-novision`, vision scored 0 by mistake): code 200-229, prose 108-118, technical 176-186 tok/s; 190 tok/s in the suite.

## Why the first run scored coding 68.8 (`../strata-lab8860-coding-20261212`)

V100, 1M, coding only, one change each:

| Setup | Coding | Writing |
|---|---|---|
| DFlash2 + KV q4_0 (as in the branch notes) | 68.8 (regex, bigmul, sudoku, trie, rle) | 193 tok/s |
| MTP + KV int8 | 93.8 (sudoku) | 161 tok/s |
| DFlash2 + KV int8 | 93.8 (sudoku) | 202 tok/s |

The 4-bit KV cache (`--kv q4_0`) costs the coding score; DFlash2 itself does not.

## KV q4_0 runs (`../strata-lab8860-20261212`), V100 alone, no pictures

1M prompt: 136 tok/s writing, 1,286 t/s reading (old engine 126 / 1,340). Needle at 878,316 tokens: found. Needle at 288K: found.
256K: 182-183 writing, 1,755-1,837 reading. 512K (512K context): 189 writing, 1,574 reading.

## A4500 (pictures on V100): DFlash2 changes the answers

Short chats with DFlash2 + KV int8: code 261-266, prose 143-152, technical 232-239 tok/s. But coding (temperature 0, where a drafter
should change only the speed) dropped. Coding only, 1M, one change each (`../strata-lab8860-coding-20261212`):

| New Strata on the A4500 | Coding | Writing |
|---|---|---|
| DFlash2 + KV int8 | 75.0 (regex, edit, rle, json_min) | 247 tok/s |
| DFlash2 + KV int8, STRATA_SM86_PERF=0 | 62.5 (calc, regex, roman_parse, days, sudoku, rle) | 193 tok/s |
| DFlash2 + KV int8, windows capped at 3 | 81.2 (regex, rle, json_min) | 220 tok/s |
| **MTP + KV int8** | **93.8** (intervals) | **217 tok/s** |

On the A4500 the DFlash2 verify path is not exact; MTP on the new engine is as fast as DFlash2 with 3-token windows and keeps coding.

## Final setups, 1M, YaRN off, pictures on the V100, hard suite reasoning on

| | V100 alone, new Strata + DFlash2 | A4500, new Strata + MTP | A4500, old Strata 0.1.77 |
|---|---|---|---|
| Hard suite | **96.1** (ifeval 91.7) | 94.9 (ifeval 83.3) | 94.9 |
| Coding | 93.8 | 93.8 | 93.8 |
| Writing, suite average | 178 tok/s | **208** | 203 |
| Code / prose / technical chats | 163-194 / 95-103 / 151-158 | 241-242 / 156-160 / 220-228 | 227-235 / 148-155 / 214-219 |
| 1K prompt (writing, reading) | 163, 889 | 229, 1,530 | 227, 1,424 |
| 16K prompt | 210, 2,430 | 219, 3,479 | 211, 3,220 |
| 256K prompt | 171, 2,072 (127 s) | 173, 2,736 (97 s) | 178, 2,611 (101 s) |
| 1M prompt | **157**, 1,360 (12.6 min) | 131, 1,490 (11.5 min) | 126, 1,459 (11.8 min) |
