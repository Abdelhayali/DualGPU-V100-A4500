# tanarchy Qwen4-35B-A3B Uncensored GSQ-RCO IQ3_XXS, V100 16 GB alone, 1M (2026-12-11)

Model: [tanarchy/Qwen4-35B-A3B-Uncensored-GSQ-RCO-GGUF](https://huggingface.co/tanarchy/Qwen4-35B-A3B-Uncensored-GSQ-RCO-GGUF),
`Qwen4-35B-A3B-Uncensored-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf` (15.54 GB, sha256 5f8f7c04..., matches its SHA256SUMS).
Prepared with Strata's `qwen4_split_gguf.py` + `iq_pack.py --compat-bf16`. n-gram table: the base Q8_0 file
(ISTA-DASLab, on the SSD, `--ple-io direct`). MTP drafter: base GSQ mtp-rt-blk40.
Engine: Strata v0.2.29 / Qwen4 engine 0.1.77 (CUDA 12.9), YaRN off, int8 KV, `--deterministic`, text and pictures on the V100.
Config: [configs/strata/qwen4u-v100only-tanarchy-iq3-xxs-1m.json](../../configs/strata/qwen4u-v100only-tanarchy-iq3-xxs-1m.json).

Hard suite, reasoning on (5x tokens): **93.2** - coding 93.8, reasoning 100, IFEval 83.3, search 87.5, agent 100, vision 87.5, long context 100.
Failed: coding sudoku; IFEval "cat in exactly 25 words", "numbers 1 to 20"; search "Zentrolite"; vision h_clock.
(The first run was cut by a session restart after agent; the suite was run again on the same server: run2.log.)

Short chats (median tok/s): code 155 / prose 109 / technical 141.

| Prompt | 1K | 16K | 128K | 256K | 512K | 1000K |
|---|---|---|---|---|---|---|
| Generation tok/s | 147 | 162 | 149 | 142 | 138 | 132 |
| Prefill tok/s | 826 | 2,285 | 2,211 | 2,015 | 1,730 | 1,360 |

RAM: engine + picture reader peak 27.1 GB, PC 45.2 GB of 64 GB.
