# DualGPU: local LLMs on an RTX A4500 + Tesla V100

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
| Qwen4 on the Strata engine | `start-strata-qwen4.bat [a4500-q4-1m / v100-q4-1m / a4500-q4 / both-q4 / ...] [port]` (config names in `configs/strata`) |
| Inkling-2-Mini on the Maya engine | `start-maya.bat [preset]` |

The first preset of each model is its default. **Default model: Qwen4-35B-A3B, `strata-q4-a4500-1m`.**

## Leaderboard

Hard suite: 72 tasks in 7 categories (coding, reasoning, instruction following, search, agent / tool calls, vision, long
context), the same tasks and scoring as V100-LLM. "on" = reasoning on with a 5x token budget, "off" = reasoning off.
tok/s = decode speed of one request. Only models installed on this PC are listed.

| # | model, quantization | engine | cards | ctx | tok/s | **on** | **off** | preset |
|---|---|---|---|---|---|---|---|---|
| 1 | **Qwen4-35B-A3B** UD-Q4_K_XL | Strata 0.2.26 | A4500 (pictures on the V100) | **1M** | **118-150** | **99.1** | 88.6 | `strata-q4-a4500-1m` |
| 2 | **Qwen4-35B-A3B** YASAKANI high-quality-24gb-v2 | YASAKANI 0.6.5 | A4500 | 262k | **189-259** | **99.1** | 79.5 | `yasakani-a4500-262k` |
| 3 | **Qwen4-35B-A3B Uncensored** AD-IQ4_XS | Strata 0.2.26 | A4500 (pictures on the V100) | 512k | **119-155** | **98.2** | 80.6 | `strata-iq4xs-a4500-512k` |
| 4 | Inkling-2-Mini Uncensored AD-IQ3_S | llama.cpp | V100 | 32k | 32 | - | **94.9** | `v100` |
| 5 | Surogate3.7-35B-A3B Q5_K_M | llama.cpp | both | 128k | 105 | 94.3 | 88.1 | `128k` |
| 6 | Inkling-2-Mini UD-Q3_K_XL + DFlash 2 | llama.cpp | V100 | 64k | 53 | 83.6 | 93.7 | `v100-q3-dfl2n7-64k-q8-min` |
| 7 | Qwen3.8-40B Ultimate Heretic MTP-Q4_K_M | llama.cpp | both | 64k | 37 | 93.1 | 80.7 | `64k` |
| 8 | Phai-A1-35B-1M i1-Q5_K_M | llama.cpp | both | 128k | 102 | 91.4 | 82.0 | `auto-mtp3-32k` (scored at 128k) |
| 9 | Inkling-2-Mini (NVFP4 tail) | Maya 1.1.75 | A4500 | 512k | 128 | 91.1 (effort low) | - | `512k-fast` |
| 10 | Qwen3.8-27B UD-Q5_K_XL | llama.cpp | both | 128k | 51 | 91.1 | 82.6 | `128k` |
| 11 | Qwen3.6-35B-A3B UD-Q5_K_XL | llama.cpp | both | 128k | 100 | 90.8 | 88.4 | `128k` |
| 12 | WeMM-Ecom-35B-A3B Q5_K_M | llama.cpp | both | 128k | 86 | 90.8 | 87.2 | `auto-nodraft-32k` (scored at 128k) |
| 13 | Qwen3.8-27B UD-Q4_K_M | llama.cpp | both | 128k | 59 | - | 90.8 | `128k` |
| 14 | Huihui Gemma-4-26B-A4B abliterated Q4_K | llama.cpp | both | 262k | 87 | - | 90.5 | `262k` |
| 15 | OrcaCyber-Nano 27B Mix-15.7G | llama.cpp | both | 128k | 62 | - | 90.2 | `128k` |
| 16 | Inkling-2-Mini abliterated Mix-16G | llama.cpp | A4500 | 32k | 58 | - | 90.2 | `a4500-32k-min` |
| 17 | Ternary Bonsai 2.5 27B PTQ1_0 | PrismML llama.cpp | V100 | 32k | 105 | 90.2 | 80.1 | `fast` |
| 18 | Inkling-2-Mini-Unbound v2 | Maya 1.1.84 | A4500 | 262k | 133 | 86.6 (effort high) | 85.4 (effort low) | `262k-fast` |
| 19 | MiniCPM-V 4.7 35B-A3B Q6_K | llama.cpp | both | 128k | 84 | - | 86.0 | `128k` |
| 20 | Gemma-4-31B Ara Heretic | llama.cpp | both | 64k | 43 | - | - | `64k` |

- Scores move by 2-4 points between runs: the suite samples at temperature 1.0 and has few items per category (one coding
  task = 6.25 points of coding, one search question = 12.5 points of search).
- Reasoning on helps instruction following and long context on every Qwen model. Inkling-2-Mini is the exception
  (93.7 -> 83.6): keep it on reasoning effort minimal.
- YASAKANI ([yasakani-dev/yasakani](https://github.com/yasakani-dev/yasakani) 0.6.5, official Windows build, unmodified) runs Qwen4 on the A4500 only (its Qwen4 engine has no V100 build): fastest decode here (code 189-208, prose 123-134 tok/s, DFlash2 drafter), but half of Strata's prefill (1,279 t/s) and 262k context at most. Basalt (Qwen4 NVFP4) needs a Blackwell GPU and does not run on these cards.
- Results: `results/hard/*.json`. Removed models (low scores or replaced by Qwen4) and every older measurement are in
  [docs/HISTORY.md](docs/HISTORY.md).

## Scores by category

Points per category (out of 100) for every leaderboard result. "on" / "off" = reasoning on / off.

| model | engine, cards, ctx | reasoning | coding | reasoning tasks | instructions | search | agent / tools | vision | long ctx | **overall** |
|---|---|---|---|---|---|---|---|---|---|---|
| Qwen4-35B-A3B Q4_K_XL | Strata, A4500, 1M | on | 93.8 | 100 | 100 | 100 | 100 | 100 | 100 | **99.1** |
| Qwen4-35B-A3B Q4_K_XL | Strata, A4500, 1M | off | 87.5 | 95 | 50 | 100 | 100 | 87.5 | 100 | **88.6** |
| Qwen4-35B-A3B Q4_K_XL | Strata, V100, 1M | on | 87.5 | 100 | 100 | 87.5 | 100 | 100 | 100 | **96.4** |
| Qwen4-35B-A3B Q4_K_XL | Strata, V100, 1M | off | 81.2 | 100 | 50 | 100 | 83.3 | 75 | 100 | **84.2** |
| Qwen4-35B-A3B Q4_K_XL | Strata, A4500, 512k | on | 87.5 | 100 | 100 | 87.5 | 100 | 100 | 100 | **96.4** |
| Qwen4-35B-A3B Q4_K_XL | Strata, A4500, 512k | off | 75 | 95 | 58.3 | 87.5 | 100 | 87.5 | 100 | **86.2** |
| Qwen4-35B-A3B Q4_K_XL | Strata, V100, 512k | on | 93.8 | 100 | 100 | 100 | 100 | 100 | 100 | **99.1** |
| Qwen4-35B-A3B Q4_K_XL | Strata, V100, 512k | off | 81.2 | 100 | 33.3 | 87.5 | 100 | 75 | 100 | **82.4** |
| Qwen4-35B-A3B Q4_K_XL | Strata, V100 alone, 512k | on | 87.5 | 100 | 100 | 75 | 100 | 100 | 100 | **94.6** |
| Qwen4-35B-A3B Q4_K_XL | Strata, V100 alone, 512k | off | 87.5 | 100 | 50 | 75 | 100 | 100 | 100 | **87.5** |
| Qwen4-35B-A3B Q4_K_XL | Strata, both cards, 1M | on | 87.5 | 100 | 100 | 87.5 | 100 | 100 | 100 | **96.4** |
| Qwen4-35B-A3B Q4_K_XL | Strata, both cards, 1M | off | 81.2 | 95 | 50 | 87.5 | 83.3 | 87.5 | 100 | **83.5** |
| Qwen4-35B-A3B IQ3_XXS | Strata, A4500, 262k | on | 87.5 | 100 | 91.7 | 100 | 100 | 100 | 100 | **97** |
| Qwen4-35B-A3B IQ3_XXS | Strata, A4500, 262k | off | 93.8 | 100 | 50 | 100 | 100 | 75 | 100 | **88.4** |
| Qwen4-35B-A3B IQ3_XXS | Strata, V100, 262k | on | 68.8 | 100 | 83.3 | 87.5 | 100 | 100 | 100 | **91.4** |
| Qwen4-35B-A3B IQ3_XXS | Strata, V100, 262k | off | 93.8 | 100 | 41.7 | 87.5 | 100 | 87.5 | 100 | **87.2** |
| Qwen4-35B-A3B Q4_K_XL + Loop | Strata, A4500, 1M | on | 87.5 | 100 | 100 | 87.5 | 100 | 100 | 100 | **96.4** |
| Qwen4-35B-A3B Q4_K_XL + Loop | Strata, A4500, 1M | off | 100 | 95 | 33.3 | 75 | 100 | 87.5 | 100 | **84.4** |
| Qwen4-35B-A3B YASAKANI hq-24gb-v2 | YASAKANI, A4500, 262k | on | 93.8 | 100 | 100 | 100 | 100 | 100 | 100 | **99.1** |
| Qwen4-35B-A3B YASAKANI hq-24gb-v2 | YASAKANI, A4500, 262k | off | 93.8 | 100 | 41.7 | 87.5 | 83.3 | 100 | 50 | **79.5** |
| Qwen4-35B-A3B Uncensored IQ4_XS | Strata, A4500, 512k | on | 100 | 100 | 100 | 87.5 | 100 | 100 | 100 | **98.2** |
| Qwen4-35B-A3B Uncensored IQ4_XS | Strata, A4500, 512k | off | 81.2 | 100 | 58.3 | 75 | 100 | 100 | 50 | **80.6** |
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

## Qwen4-35B-A3B on the Strata engine

[Strata v0.2.26](https://github.com/Niko1221/Strata/releases/tag/v0.2.26), official Windows CUDA 12 package
(`strata-q4-lite-0.1.74`, built for sm_60 to sm_120, so both cards), unpacked **unmodified** into
`kernel\strata-q4lite-0174`. Images go through Strata's own picture reader on the other card. Files: unsloth's GGUF,
split and packed with Strata's tools (`tools\prep-strata-qwen4.bat`), plus unsloth's MTP drafter (4 tokens ahead).

| quantization | cards | ctx | decode tok/s (code / prose) | prefill (15k prompt) | on | off | config (`configs/strata/`) |
|---|---|---|---|---|---|---|---|
| **UD-Q4_K_XL** | **A4500** | **1M** | **118-150 / 122-128** | 2,453 t/s | **99.1** | 88.6 | `qwen4-a4500-q4-1m.json` (default) |
| UD-Q4_K_XL + Loop (2 passes) | A4500 | 1M | 80-98 / 80-86 | 1,706 t/s (29k prompt) | 96.4 | 84.4 | `qwen4-a4500-q4-1m-loop2.json` |
| UD-Q4_K_XL | V100 | **1M** | 110-123 / 98-107 | 2,101 t/s | 96.4 | 84.2 | `qwen4-v100-q4-1m.json` |
| UD-Q4_K_XL | A4500 | 512k | 129-155 / 118-132 | 2,558 t/s | 96.4 | 86.2 | `qwen4-a4500-q4.json` |
| UD-Q4_K_XL | V100 | 512k | 101-125 / 101-109 | 2,159 t/s | 99.1 | 82.4 | `qwen4-v100-q4.json` |
| UD-Q4_K_XL | V100 alone (pictures on the V100 too) | 512k | 80-110 / 83-100 | 2,090 t/s | 94.6 | 87.5 | `qwen4-v100solo-q4.json` |
| UD-Q4_K_XL | both cards (layer split) | 1M | 122-135 / 107-113 | **2,823 t/s** | 96.4 | 83.5 | `qwen4-both-q4.json` |
| UD-Q4_K_XL | both cards, **8 requests at once** | 128k each | **150-163 total** (21-23 each) | 2,456 t/s | | | `qwen4-both-q4-parallel8.json` |
| Uncensored AD-IQ4_XS | A4500 | 512k | 130-155 / 119-133 | **2,663 t/s** | 98.2 | 80.6 | `qwen4-uncensored-a4500.json` |
| UD-IQ3_XXS | A4500 | 262k | 140-163 / 128-135 | 1,718 t/s | 97.0 | 88.4 | `qwen4-a4500.json` |
| UD-IQ3_XXS | V100 | 262k | 118-134 / 106-112 | 2,342 t/s | 91.4 | 87.2 | `qwen4-v100.json` |

How it gets there:
- **KV streaming** (`--kv-resident 32768`): 32k cache cells per attention layer stay in VRAM, the rest in pinned RAM, so the
  VRAM holds experts instead. This is what makes 512k-1M as fast as 262k.
- **Long context works past the 262k the model was trained for**: a hidden passphrase was found at 340k and 736k tokens
  (prefill 2,008 and 1,574 t/s) without YaRN.
- **Prefill**: `STRATA_PREFILL_CPU_SHARE=0` and large chunks (`--prefill 8192` on the A4500), because the 2.0 GHz Xeon is
  slower than either GPU.
- **Parallel requests** top out at about 163 tok/s total: with 8 slots only about 4,000 experts fit in VRAM and 15% of the
  expert work falls to the slow CPU.
- Against llama.cpp: llama.cpp runs Qwen4 at 60-83 tok/s for one request, Strata at 118-155.
- **Loop** = Strata's recurrent-depth adapter (`Qwen4-35B-A3B-Loop.safetensors`, 147 MB, from strata-engine/Qwen4-35B-A3B-Strata): layers 12-27 run twice. About 35% slower; coding rose to 100 with reasoning off, but overall it did not beat the plain setup (96.4 / 84.4 vs 99.1 / 88.6). The looped adapter of [this post](https://blog.tiltastech.com/projects/looped-qwen4-35b-recurrent-depth/) needs vLLM on Linux with the FP8 model (an 80 GB H100) and does not run here.
- **Uncensored** = [AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF)
  AD-IQ4_XS. Its own engram table is Q4_1, which Strata does not read; the uncensoring LoRA does not touch that table, so
  unsloth's base table is used.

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
