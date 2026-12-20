# Muse Glimmer 1.5 30B Uncensored (AtomicChat) and draft settings, 2026-12-20

Files: [AtomicChat/Muse-Glimmer-1.5-30B-Uncensored-GGUF](https://huggingface.co/AtomicChat/Muse-Glimmer-1.5-30B-Uncensored-GGUF) IQ3_S (12.5 GB, sha256 941fd0ab...) and the rank-1 LoRA (sha256 1afe7950...). Drafter: Meta's INT4 DFlash-2 in every row. Engine: llama.cpp 79513e8fb (kernel/llama-master2) with the lenient patch, `LLAMA_SPEC_LENIENT=3.0 LLAMA_SPEC_LENIENT_COOLDOWN=2`, q8 cache, 300K unless noted. Prompts of steptime.py through the launcher (`st_api.py`, raw rows in `speed.jsonl`, `test.log`). No quality suite was run on the uncensored files.

## Model file (temperature 0, DFlash 15)

| Setup | Code tok/s | Prose tok/s | Reasoning tok/s | Copy tok/s |
|---|---|---|---|---|
| Meta INT4 Q4_K on the A4500 (launcher default) | 109.2 | 52.4 | 180.4 | 225.7 |
| Meta INT4 Q4_K + uncensored LoRA on the A4500 | 80.4 | 49.9 | 164.1 | 209.4 |
| Uncensored IQ3_S on the A4500 | 67.8 | 42.2 | 127.6 | 191.4 |
| Uncensored IQ3_S on the V100, drafter + pictures on the A4500, 128K (launcher entry `glimmer15-uncensored-iq3s-v100-dflash-lenient3-guard-q8-128k`) | 41.1 | 20.0 | 68.0 | 94.1 |

The smaller IQ3_S file is slower than Meta's INT4 on both cards; the LoRA costs 4-26%.

## Draft length (Meta INT4 Q4_K on the A4500)

The RTX 3090 card [exploitnet/Muse-Glimmer-1.5-30B-Uncensored-RTX3090-GGUF](https://huggingface.co/exploitnet/Muse-Glimmer-1.5-30B-Uncensored-RTX3090-GGUF) reports 7 drafts + `--spec-draft-sampling probabilistic` as its best (101 vs 80 tok/s with 15, exact acceptance). With our lenient acceptance it is slower:

| Setup | Temperature | Code tok/s | Prose tok/s | Reasoning tok/s | Copy tok/s |
|---|---|---|---|---|---|
| DFlash 15 (default) | 0 | 109.2 | 52.4 | 180.4 | 225.7 |
| DFlash 7, probabilistic | 0 | 92.5 | 55.3 | 128.7 | 141.1 |
| DFlash 15 (default) | 1.0 (mean of 3) | 101.5 | 52.7 | 162.9 | 223.2 |
| DFlash 7, probabilistic | 1.0 (mean of 3) | 67.5 | 52.6 | 100.0 | 134.8 |

`-ub 2048 -b 2048` with 300K q8 does not load on the A4500 (out of memory for the drafter).

## Other methods found (not usable on these cards)

- basalt (292 tok/s on an RTX 5090): Blackwell only.
- ninfer-all: NVFP4 only, about 20 GB with vision and drafter; RTX 3090 106 tok/s, V100 SXM2 21-53 tok/s (its page gives both), Muse results on Linux only.
- DFlash-2 Q2_K drafter (prakharprasad): same speed as the Q4 drafter on an RTX 4090, smaller.
