# volta-revival 0.24.0-v100-qwen4.5 on the V100 16 GB alone (2026-12-13)

Engine: https://github.com/ddominet/volta-revival (cda009a), built natively on Windows for sm_70
(CUDA 12.9, MSVC 2022, vcpkg; `kernel/build-volta-v100.bat`). Made for a 32 GB V100 on Linux.

Model: Unsloth UD-IQ3_XXS, converted with `tools.convert --recipe qwen4_exp_gguf`
(17.8 GB `.ninfer` + 11.7 GB `.ngram`). Our GSQ-RCO IQ3_XXS is refused by the converter
(layer 0: IQ2_XXS gate/up with IQ3_S down has no record format).

Settings: `start.sh` = the repo's `serve.sh` flags with one session; the 32 GB card check skipped.

Short chats, 600 tokens, greedy, no thinking (decode tok/s from the server log; each prompt twice):

| Context | Experts on the card | Code | Prose | Technical |
|---|---|---|---|---|
| 256K | 46.7% | 14 / 97 | 10 / 93 | 50 / 91 |
| 32K | 62.7% | 14 / 107 | 9 / 96 | 20 / 131 |

First number: first run. Second: the same prompt again, which the n-gram drafter copies from the
first answer, so it is not a real speed. Strata on the V100 alone does 163-194 (code) and
95-103 (prose) on first runs.

Result: much slower on a 16 GB V100. Experts that miss the card are computed on the CPU. Not added.
