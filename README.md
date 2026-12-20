# DualGPU: local LLMs on an RTX A4500 + Tesla V100

![Top 10 models on the hard suite](results/leaderboard/hard-leaderboard-top10.png)

Hard suite (72 questions: coding, reasoning, instructions, search, agent, pictures, long context), best run of each model on this PC, with its writing speed. All 30 models: [figure](results/leaderboard/hard-leaderboard.png), [table](results/leaderboard/hard-leaderboard.md).

Run, tune and benchmark local LLMs on two different NVIDIA cards. Every model is served as an OpenAI-compatible API on
`http://127.0.0.1:8899/v1`, picked from a web launcher (also used by the phone / desktop app).

| | GPU | VRAM | memory bandwidth | arch |
|---|---|---|---|---|
| CUDA0 | RTX A4500 | 20 GB | 640 GB/s | sm_86 |
| CUDA1 | Tesla V100-SXM2 (PCIe adapter) | 16 GB | 900 GB/s | sm_70 |

Rest of the PC: Xeon E5-2660 v4 (2.0 GHz), X99, 64 GB RAM, Windows 11, both cards on PCIe 3.0 x16.

## Quick start

| what | how |
|---|---|
| Launcher (GUI, phone app) | `START-GUI.bat`, then http://127.0.0.1:7860: pick a model and preset, Load, chat (images too) |
| Any llama.cpp model | `start.bat` lists models; `start.bat <model> [preset]` starts one |
| Qwen4 on the Strata engine | `start-strata-qwen4.bat [config-suffix] [port]` (config names in `configs/strata`) |
| Inkling-2-Mini on the Maya engine | `start-maya.bat [preset]` |

The first preset of each model is its default. **Default model: Qwen4-35B-A3B, `strata-q4-a4500-1m-ssd`.**

## Leaderboard

Hard suite: 72 tasks in 7 categories (coding, reasoning, instruction following, search, agent / tool calls, vision, long
context), the same tasks and scoring as V100-LLM. "on" = reasoning on with a 5x token budget, "off" = reasoning off.
tok/s = decode speed of one request. Only models installed on this PC are listed. Qwen4-35B-A3B has its own table below ([Qwen4-35B-A3B](#qwen4-35b-a3b)).

| # | model, quantization | engine | cards | ctx | tok/s | **on** | **off** | preset |
|---|---|---|---|---|---|---|---|---|
| 1 | Inkling-2-Mini Uncensored AD-IQ3_S | llama.cpp | V100 | 32k | 32 | - | **94.9** | `v100` |
| 2 | Surogate3.7-35B-A3B Q5_K_M | llama.cpp | both | 128k | 105 | 94.3 | 88.1 | `128k` |
| 3 | Inkling-2-Mini UD-Q3_K_XL + DFlash 2 | llama.cpp | V100 | 64k | 53 | 83.6 | 93.7 | `v100-q3-dfl2n7-64k-q8-min` |
| 4 | Qwen3.8-40B Ultimate Heretic MTP-Q4_K_M | llama.cpp | both | 64k | 37 | 93.1 | 80.7 | `64k` |
| 5 | Phai-A1-35B-1M i1-Q5_K_M | llama.cpp | both | 128k | 102 | 91.4 | 82.0 | `auto-mtp3-32k` (scored at 128k) |
| 6 | Inkling-2-Mini (NVFP4 tail) | Maya 1.1.75 | A4500 | 512k | 128 | 91.1 (effort low) | - | `512k-fast` |
| 7 | Qwen3.8-27B UD-Q5_K_XL | llama.cpp | both | 128k | 51 | 91.1 | 82.6 | `128k` |
| 8 | Qwen3.6-35B-A3B UD-Q5_K_XL | llama.cpp | both | 128k | 100 | 90.8 | 88.4 | `128k` |
| 9 | WeMM-Ecom-35B-A3B Q5_K_M | llama.cpp | both | 128k | 86 | 90.8 | 87.2 | `auto-nodraft-32k` (scored at 128k) |
| 10 | Qwen3.8-27B UD-Q4_K_M | llama.cpp | both | 128k | 59 | - | 90.8 | `128k` |
| 11 | Huihui Gemma-4-26B-A4B abliterated Q4_K | llama.cpp | both | 262k | 87 | - | 90.5 | `262k` |
| 12 | OrcaCyber-Nano 27B Mix-15.7G | llama.cpp | both | 128k | 62 | - | 90.2 | `128k` |
| 13 | Inkling-2-Mini abliterated Mix-16G | llama.cpp | A4500 | 32k | 58 | - | 90.2 | `a4500-32k-min` |
| 14 | Ternary Bonsai 2.5 27B PTQ1_0 | PrismML llama.cpp | V100 | 32k | 105 | 90.2 | 80.1 | `fast` |
| 15 | Inkling-2-Mini-Unbound v2 | Maya 1.1.84 | A4500 | 262k | 133 | 86.6 (effort high) | 85.4 (effort low) | `262k-fast` |
| 16 | MiniCPM-V 4.7 35B-A3B Q6_K | llama.cpp | both | 128k | 84 | - | 86.0 | `128k` |
| 17 | Gemma-4-31B Ara Heretic | llama.cpp | both | 64k | 43 | - | - | `64k` |

- Scores move by 2-4 points between runs: the suite samples at temperature 1.0 and has few items per category (one coding
  task = 6.25 points of coding, one search question = 12.5 points of search).
- Reasoning on helps instruction following and long context on every Qwen model. Inkling-2-Mini is the exception
  (93.7 -> 83.6): keep it on reasoning effort minimal.
- Results: `results/hard/*.json`. Removed models (low scores or replaced by Qwen4) and every older measurement are in
  [docs/HISTORY.md](docs/HISTORY.md).

## Scores by category

Points per category (out of 100) for every leaderboard result. "on" / "off" = reasoning on / off.

| model | engine, cards, ctx | reasoning | coding | reasoning tasks | instructions | search | agent / tools | vision | long ctx | **overall** |
|---|---|---|---|---|---|---|---|---|---|---|
| [Muse Glimmer 1.5 30B INT4](results/muse-glimmer-1.5-20261219) | llama.cpp, A4500 + DFlash, vision on V100, 262k, 122 tok/s | on (xhigh) | 100 | 100 | 100 | 100 | 100 | 100 | 100 | **100** |
| Inkling-2-Mini Uncensored | llama.cpp, V100, 32k | off | 81.2 | 100 | 100 | 100 | 83.3 | 100 | 100 | **94.9** |
| Surogate3.7-35B-A3B | llama.cpp, both, 128k | on | 81.2 | 100 | 91.7 | 87.5 | 100 | 100 | 100 | **94.3** |
| Surogate3.7-35B-A3B | llama.cpp, both, 128k | off | 100 | 100 | 41.7 | 87.5 | 100 | 87.5 | 100 | **88.1** |
| Inkling-2-Mini Q3_K_XL | llama.cpp, V100, 64k | on | 56.2 | 100 | 83.3 | 62.5 | 83.3 | 100 | 100 | **83.6** |
| Inkling-2-Mini Q3_K_XL | llama.cpp, V100, 64k | off | 81.2 | 100 | 91.7 | 100 | 83.3 | 100 | 100 | **93.7** |
| Qwen3.8-40B Heretic | llama.cpp, both, 64k | on | 81.2 | 100 | 83.3 | 100 | 100 | 87.5 | 100 | **93.1** |
| Phai-A1-35B-1M | llama.cpp, both, 128k | on | 81.2 | 100 | 83.3 | 87.5 | 100 | 87.5 | 100 | **91.4** |
| Phai-A1-35B-1M | llama.cpp, both, 128k | off | 75 | 95 | 41.7 | 75 | 100 | 87.5 | 100 | **82** |
| Inkling-2-Mini (NVFP4 tail) | Maya, A4500, 512k | on | 75 | 100 | 91.7 | 100 | 83.3 | 87.5 | 100 | **91.1** |
| Qwen3.8-27B Q5_K_XL | llama.cpp, both, 128k | on | 50 | 100 | 100 | 100 | 100 | 87.5 | 100 | **91.1** |
| Qwen3.8-27B Q5_K_XL | llama.cpp, both, 128k | off | 87.5 | 95 | 58.3 | 100 | 100 | 87.5 | 50 | **82.6** |
| Qwen3.6-35B-A3B | llama.cpp, both, 128k | on | 81.2 | 100 | 91.7 | 75 | 100 | 87.5 | 100 | **90.8** |
| Qwen3.6-35B-A3B | llama.cpp, both, 128k | off | 93.8 | 100 | 50 | 87.5 | 100 | 87.5 | 100 | **88.4** |
| WeMM-Ecom-35B-A3B | llama.cpp, both, 128k | on | 81.2 | 100 | 66.7 | 100 | 100 | 87.5 | 100 | **90.8** |
| WeMM-Ecom-35B-A3B | llama.cpp, both, 128k | off | 81.2 | 100 | 41.7 | 100 | 100 | 87.5 | 100 | **87.2** |
| Qwen3.8-27B Q4_K_M | llama.cpp, both, 128k | off | 93.8 | 100 | 41.7 | 100 | 100 | 100 | 100 | **90.8** |
| Huihui Gemma-4-26B-A4B | llama.cpp, both, 262k | off | 87.5 | 100 | 83.3 | 87.5 | 100 | 75 | 100 | **90.5** |
| OrcaCyber-Nano 27B | llama.cpp, both, 128k | off | 93.8 | 100 | 50 | 100 | 100 | 87.5 | 100 | **90.2** |
| Inkling-2-Mini abliterated | llama.cpp, A4500, 32k | off | 68.8 | 100 | 91.7 | 100 | 83.3 | 87.5 | 100 | **90.2** |
| Ternary Bonsai 2.5 27B | PrismML, V100, 128k | on | 43.8 | 100 | 100 | 100 | 100 | 87.5 | 100 | **90.2** |
| Ternary Bonsai 2.5 27B | PrismML, V100, 128k | off | 81.2 | 100 | 41.7 | 100 | 100 | 87.5 | 50 | **80.1** |
| Inkling-2-Mini-Unbound v2 | Maya, A4500, 262k | on | 56.2 | 100 | 91.7 | 75 | 83.3 | 100 | 100 | **86.6** |
| Inkling-2-Mini-Unbound v2 | Maya, A4500, 262k | off | 68.8 | 100 | 75 | 100 | 66.7 | 87.5 | 100 | **85.4** |
| MiniCPM-V 4.7 35B-A3B | llama.cpp, both, 128k | off | 93.8 | 100 | 33.3 | 87.5 | 100 | 87.5 | 100 | **86** |

## Qwen4-35B-A3B

<!-- QWEN4-TABLE -->
All runs: Strata v0.2.29 / Qwen4 engine 0.1.77, **1M context (1,048,576)**, int8 KV (32K cells in VRAM), MTP `--spec 3`,
**YaRN off** (Qwen4 is native 1M; `--rope-scaling yarn --rope-scale 4` cut coding, see [Niko1221/Strata#9264](https://github.com/Niko1221/Strata/issues/9264)).
Hard suite: reasoning on, 5x token budget, temperature 0. Each row links its exact config.

PC: **Tesla V100 SXM2 16 GB** + **RTX A4500 20 GB**, Xeon E5-2660 v4, **64 GB RAM**, SSD = WD Green SN350 500 GB NVMe (C:), HDD = Seagate 4 TB (D:).

### Scores (reasoning on)

| GPU | Quantization | Context | Coding | Reasoning | IFEval | Search | Agent | Vision | Longctx | **Total** |
|---|---|---|---|---|---|---|---|---|---|---|
| RTX A4500 20 GB (pictures on V100 16 GB) | [UD-Q4_K_XL](configs/strata/qwen4-a4500-ud-q4kxl-0177-1m.json) | 1M | 87.5 | 100.0 | 100.0 | 87.5 | 100.0 | 100.0 | 100.0 | **96.4** |
| RTX A4500 20 GB (pictures on V100 16 GB) | [GSQ-RCO IQ3_XXS](configs/strata/qwen4-a4500-gsq-rco-iq3-xxs-1m.json) | 1M | 93.8 | 100.0 | 83.3 | 87.5 | 100.0 | 100.0 | 100.0 | **94.9** |
| Tesla V100 16 GB alone | [UD-Q4_K_XL](configs/strata/qwen4-v100only-ud-q4kxl-0177-1m.json) | 1M | 75.0 | 100.0 | 100.0 | 87.5 | 100.0 | 100.0 | 100.0 | **94.6** |
| Tesla V100 16 GB alone | [GSQ-RCO IQ3_XXS](configs/strata/qwen4-v100only-gsq-rco-iq3-xxs-1m.json) | 1M | 93.8 | 100.0 | 91.7 | 87.5 | 100.0 | 100.0 | 100.0 | **96.1** |
| Tesla V100 16 GB alone | [Uncensored GSQ-RCO IQ3_XXS (tanarchy)](configs/strata/qwen4u-v100only-tanarchy-iq3-xxs-1m.json) | 1M | 93.8 | 100.0 | 83.3 | 87.5 | 100.0 | 87.5 | 100.0 | **93.2** |

### RAM, SSD and HDD used

Model weights (the trunk GGUF) are read from the HDD at start and kept in RAM (experts that do not fit in VRAM run from RAM).
The 21.8 GB n-gram table is read from the SSD on every token (`--ple-io direct`), not held in RAM. RAM = peak of the engine and picture reader (working set), and of the whole PC, during the run.

| GPU | Quantization | Weights on HDD (D:) -> RAM | n-gram table on SSD (C:) | Engine RAM peak | PC RAM used peak (of 64 GB) |
|---|---|---|---|---|---|
| RTX A4500 20 GB (pictures on V100 16 GB) | UD-Q4_K_XL | trunk 24.1 GB | 21.8 GB, read per token | 33.7 GB | 57.0 GB |
| RTX A4500 20 GB (pictures on V100 16 GB) | GSQ-RCO IQ3_XXS | trunk 15.1 GB | 21.8 GB, read per token | 27.4 GB | 55.4 GB |
| Tesla V100 16 GB alone | UD-Q4_K_XL | trunk 24.1 GB | 21.8 GB, read per token | 35.1 GB | 57.5 GB |
| Tesla V100 16 GB alone | GSQ-RCO IQ3_XXS | trunk 15.1 GB | 21.8 GB, read per token | 27.1 GB | 49.1 GB |
| Tesla V100 16 GB alone | Uncensored GSQ-RCO IQ3_XXS (tanarchy) | trunk 15.1 GB | 21.8 GB, read per token | 27.1 GB | 45.2 GB |

A4500 UD-Q4_K_XL coding: 87.5 from the coding-only re-run (3 of 4 runs scored 87.5, one 75.0; the first full run scored 75.0), total recomputed. Q4_K_XL coding changes from run to run; see [results/q4-coding-20261211](results/q4-coding-20261211).

Uncensored row: [tanarchy/Qwen4-35B-A3B-Uncensored-GSQ-RCO-GGUF](https://huggingface.co/tanarchy/Qwen4-35B-A3B-Uncensored-GSQ-RCO-GGUF) IQ3_XXS with the base Q8_0 n-gram table; other uncensored GSQ builds scored lower on coding (aimlapi 62.5 with its own 4-bit n-gram table, 87.5 with Q8_0; Abiray 87.5), see [results/uncensored-coding-20261211](results/uncensored-coding-20261211) and [results/uncensored-tanarchy-20261211](results/uncensored-tanarchy-20261211).

### Speed

Short chats: median generation tok/s (code / prose / technical). Prompt sweep: prefill t/s / generation tok/s at each prompt size.

| GPU | Quantization | Context | Short chats code / prose / tech | 1K | 16K | 128K | 512K | 1000K |
|---|---|---|---|---|---|---|---|---|
| RTX A4500 20 GB (pictures on V100 16 GB) | [UD-Q4_K_XL](configs/strata/qwen4-a4500-ud-q4kxl-0177-1m.json) | 1M | 94 / 68 / 77 | 783 / 101 | 2,769 / 117 | 2,784 / 93 | 1,992 / 99 | 1,430 / 85 |
| RTX A4500 20 GB (pictures on V100 16 GB) | [GSQ-RCO IQ3_XXS](configs/strata/qwen4-a4500-gsq-rco-iq3-xxs-1m.json) | 1M | 230 / 154 / 218 | 1,424 / 226 | 3,220 / 211 | 3,029 / 188 | 2,051 / 155 | 1,459 / 126 |
| Tesla V100 16 GB alone | [UD-Q4_K_XL](configs/strata/qwen4-v100only-ud-q4kxl-0177-1m.json) | 1M | 80 / 64 / 64 | 698 / 80 | 2,021 / 90 | 1,925 / 81 | 1,533 / 83 | 1,236 / 78 |
| Tesla V100 16 GB alone | [GSQ-RCO IQ3_XXS](configs/strata/qwen4-v100only-gsq-rco-iq3-xxs-1m.json) | 1M | 149 / 106 / 135 | 816 / 131 | 2,166 / 154 | 2,170 / 145 | 1,695 / 131 | 1,340 / 126 |
| Tesla V100 16 GB alone | [Uncensored GSQ-RCO IQ3_XXS (tanarchy)](configs/strata/qwen4u-v100only-tanarchy-iq3-xxs-1m.json) | 1M | 155 / 109 / 141 | 826 / 147 | 2,285 / 162 | 2,210 / 149 | 1,730 / 138 | 1,360 / 132 |

Raw data: [results/noyarn-1m-20261210](results/noyarn-1m-20261210) (metrics.jsonl per setup, hard/*.json per suite run).
<!-- /QWEN4-TABLE -->

## Power notes

- A 500 W PSU shut the PC off under both GPUs at full load. After a PSU upgrade every layer-split config runs at full power.
- `-sm tensor` (llama.cpp tensor split) still cuts the power: do not use it.
- On a weak PSU: set `"b"` equal to `"ub"` in a config and lower the power limits.

## Layout

```
START-GUI.bat            launcher (gui/launcher.py + ui.html) on :7860; models on :8899
catalog.json             what the launcher shows; generated by tools\make-catalog.ps1 (do not edit)
configs/<model>.json     model files, sampling, launch configs, Strata presets ("strata_presets"), "hidden" to remove
configs/strata/*.json    Strata setups (engine, files, flags)
presets.json             tested llama.cpp presets per model
tools/tune.ps1           speed runs   -> results/tune-<model>.jsonl
tools/eval.ps1           hard suite   -> results/hard/
tools/make-catalog.ps1   configs + presets + results -> catalog.json
tools/build-kernel.bat   build llama.cpp (CUDA 12.9, sm_70 + sm_86) into kernel/bin[-variant]
kernel/SOURCE.md         where every engine comes from (sources and binaries are not in git)
models/<model>/          model files (not in git)
docs/HISTORY.md          every earlier measurement, removed models, tuning notes
```

## Add a model

1. Put the GGUF (+ mmproj / draft) in `models/<id>/`.
2. Write `configs/<id>.json` (copy an existing one).
3. `tools\tune.ps1 <id> -Set <set>`, then `tools\eval.ps1 <id> <best config>`.
4. Add presets to `presets.json` and a row to the leaderboard.
5. `python tools\fill-hashes.py <id>` and `tools\make-catalog.ps1`: the model shows up in the launcher.

The launcher runs one model at a time and stops other servers when it loads one, so don't use it while `tune.ps1` or
`eval.ps1` is running.
