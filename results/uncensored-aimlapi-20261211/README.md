# Qwen4-35B-A3B Uncensored 1.8 abliterated (aimlapi), GSQ-RCO IQ3_XXS, V100 16 GB alone, 1M (2026-12-11)

Model: [aimlapi/Qwen4-35B-A3B-Uncensored-Abliterated-GSQ-RCO-GGUF](https://huggingface.co/aimlapi/Qwen4-35B-A3B-Uncensored-Abliterated-GSQ-RCO-GGUF),
file `Qwen4-35B-A3B-Uncensored-1.8-IQ3_XXS-RCO-layout-control.gguf` (27.06 GB, sha256 4029e79c...efd49, checked).
Prepared with Strata's own tools: `qwen4_split_gguf.py` (trunk40.gguf, 15.05 GB) and `iq_pack.py --compat-bf16`;
its own IQ4_NL n-gram table copied to the SSD (11.5 GB, `--ple-io direct`). MTP drafter: the base GSQ one (mtp-rt-blk40).
Engine: Strata v0.2.29 / Qwen4 engine 0.1.77 (CUDA 12.9 build), YaRN off, int8 KV, text and pictures on the V100.
Config: [configs/strata/qwen4u-v100only-aimlapi-iq3-xxs-1m.json](../../configs/strata/qwen4u-v100only-aimlapi-iq3-xxs-1m.json).

Hard suite, reasoning on (5x tokens): **90.5** - coding 62.5, reasoning 100, IFEval 83.3, search 87.5, agent 100, vision 100, long context 100.
Coding failed: calc, regex, dijkstra_path, bigmul, edit, sudoku.

Short chats (median tok/s): code 142 / prose 101 / technical 133.

| Prompt | 1K | 16K | 128K | 256K | 512K | 1000K |
|---|---|---|---|---|---|---|
| Generation tok/s | 145 | 154 | 145 | 143 | 135 | 124 |
| Prefill tok/s | | | | 1,973 | 1,699 | 1,340 |

RAM: engine + picture reader peak 27.0 GB, PC 49.2 GB of 64 GB.
For comparison, the normal GSQ IQ3_XXS on the V100 alone (same engine and settings): 96.1, coding 93.8.
