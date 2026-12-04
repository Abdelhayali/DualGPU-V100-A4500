# DualGPU history: every measurement up to 2026-12-04

The full README as it was before the 2026-12-04 cleanup: all models (including removed ones), tuning runs, engine
notes and older leaderboards. The current summary is in [../README.md](../README.md). Paths in this file are relative
to the repository root.

Run and tune local LLMs with llama.cpp split over two different GPUs, served on `http://127.0.0.1:8899/v1` (OpenAI API).

| | GPU | VRAM | memory BW | arch |
|---|---|---|---|---|
| CUDA0 | RTX A4500 | 20 GB | 640 GB/s | sm_86 |
| CUDA1 | Tesla V100-SXM2 (PCIe adapter) | 16 GB | 900 GB/s | sm_70 |

Rest of the PC: Xeon E5-2660 v4, X99, 64 GB RAM, Windows 11, both cards on PCIe 3.0 x16.
CUDA0/CUDA1 are pinned by GPU UUID in `tools/common.ps1`, so `-ts a,b` always means A4500,V100 whatever slots the cards are in.

## Quick start

**GUI** (same launcher as V100-LLM): `START-GUI.bat` opens http://127.0.0.1:7860. Pick a model and preset, Load, chat with
images, edit any flag, and watch tok/s plus VRAM / load / power for each GPU. The model is served at
`http://127.0.0.1:8899/v1` (OpenAI API) for any other app.

**Command line:**

```bat
start.bat                                 :: list models and presets
start.bat orcacyber-nano-27b              :: a model's default preset
start.bat minicpm-v4.7-35b-a3b fast       :: a named preset
```

## Leaderboard (hard suite, 72 tasks, same tasks and scoring as V100-LLM)

| # | model (quant, size) | preset | ctx | gen tok/s | coding | reasoning | instr | search | agent | vision | longctx | **overall** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Inkling-2-Mini Uncensored AD-IQ3_S (13.3 GB, AtomicChat, looped MoE, **V100 only**, reasoning effort minimal), vision | `v100` | 32k | 32.2 | 81 | 100 | 100 | 100 | 83 | 100 | 100 | **94.9** |
| 2 | Inkling-2-Mini UD-Q3_K_XL (13.6 GB, looped MoE, **V100 only**) + **DFlash 2 drafter** (maternion Q8_0 GGUF, 7 ahead), llama.cpp master `kernel\bin-dfl2`, reasoning effort minimal, vision | `v100-q3-dfl2n7-64k-q8-min` | 64k | 52.6 | 81 | 100 | 92 | 100 | 83 | 100 | 100 | **93.7** |
| 3 | Inkling-2-Mini Uncensored AD-Q4_K (16.5 GB, AtomicChat, looped MoE, A4500 only, reasoning effort minimal), vision | `32k` | 32k | 34.9 | 88 | 100 | 83 | 100 | 83 | 100 | 100 | **93.4** |
| 4 | Qwen3.8-40B Ultimate Heretic (DavidAU) MTP-Q4_K_M (24.2 GB, dense, MTP), vision, **thinking on** (note below) | `64k` | 64k | 37.3 | 81 | 100 | 83 | 100 | 100 | 88 | 100 | **93.1** |
| 5 | Inkling-2-Mini IQ4_NL (17.6 GB, looped MoE, A4500 only, reasoning effort minimal), vision | `32k` | 32k | 35.1 | 81 | 100 | 92 | 100 | 83 | 88 | 100 | **92.0** |
| 6 | Inkling-2-Mini **Ora 2.6bpw** (8.45 GB, oracomputing, looped MoE, **V100 only**) + **DFlash 2 drafter** (7 ahead), llama.cpp master `kernel\bin-dfl2`, reasoning effort minimal, vision | `v100-ora26-dfl2n7-64k-min` | 64k | 80.5 | 81 | 100 | 75 | 100 | 83 | 100 | 100 | **91.4** |
| 7 | Inkling-2-Mini UD-Q4_K_XL, layers 20-23 experts in NVFP4 (15.6 GB, `tools/ik2_nvfp4_tail.py`), **Maya engine** v1.1.75 + drafter, A4500 only, reasoning effort low (note below), vision | `start-maya.bat` (`512k-fast`) | 512k | 128.5 | 75 | 100 | 92 | 100 | 83 | 88 | 100 | **91.1** |
| 8 | Qwen3.8-27B UD-Q4_K_M (16.6 GB, dense, MTP), vision | `128k` | 128k | 58.8 | 94 | 100 | 42 | 100 | 100 | 100 | 100 | **90.8** |
| 9 | Huihui Gemma-4-26B-A4B-it QAT abliterated Q4_K (16.8 GB, MoE), vision | `262k` | 262k | 86.5 | 88 | 100 | 83 | 88 | 100 | 75 | 100 | **90.5** |
| 10 | OrcaCyber-Nano 1.0 27B Mix-15.7G (MTP), vision | `128k` | 128k | 61.6 | 94 | 100 | 50 | 100 | 100 | 88 | 100 | **90.2** |
| 11 | Inkling-2-Mini abliterated Mix-16G (15.7 GB, orcarouter, looped MoE, A4500 only, reasoning effort minimal), vision | `32k` | 32k | 57.5 | 69 | 100 | 92 | 100 | 83 | 88 | 100 | **90.2** |
| 12 | Inkling-2-Mini UD-Q3_K_XL (13.6 GB, looped MoE, **V100 only**, no drafter, `bin-inklings`), reasoning effort minimal, vision | `v100-q3-64k-q8-ub64-min` | 64k | 36.5 | 63 | 100 | 92 | 100 | 83 | 88 | 100 | **89.3** |
| 13 | **Qwen4-35B-A3B** UD-Q4_K_XL (24.7 GB + 11.5 GB engram, MoE 3B active, both cards 55/45), llama.cpp master b12973 `kernel\bin-qwen4`, engram table (11.5 GB) in RAM from the SSD, vision; **97.9 with reasoning on** (board below) | `both-q4kxl-nodraft-512k-q4-ub128-ts5545-mmC` | 512k | 59.3 | 81 | 95 | 58 | 88 | 100 | 100 | 100 | **88.9** |
| 14 | Qwen3.6-35B-A3B UD-Q5_K_XL (25.3 GB, MoE, MTP), vision | `128k` | 128k | 99.6 | 94 | 100 | 50 | 88 | 100 | 88 | 100 | **88.4** |
| 15 | Surogate3.7-35B-A3B Q5_K_M (25.3 GB, MoE, MTP, converted here), vision | `128k` | 128k | 105.3 | 100 | 100 | 42 | 88 | 100 | 88 | 100 | **88.1** |
| 16 | WeMM-Ecom-35B-A3B Q5_K_M (27.0 GB, MoE, Tencent e-commerce fine-tune of Qwen3.5-35B-A3B, no MTP), vision | `128k` | 128k | 86.2 | 81 | 100 | 42 | 100 | 100 | 88 | 100 | **87.2** |
| 17 | Inkling-2-Mini **Ora 2.6bpw** (8.45 GB, oracomputing, looped MoE, A4500 only) + **DFlash 2 drafter** (5 ahead), llama.cpp master `kernel\bin-dfl2`, reasoning effort minimal, vision | `a4500-ora26-dfl2n5-64k-min` | 64k | 78.7 | 69 | 100 | 67 | 100 | 83 | 88 | 100 | **86.6** |
| 18 | MiniCPM-V 4.7 35B-A3B Q6_K (26.6 GB), vision | `128k` | 128k | 83.6 | 94 | 100 | 33 | 88 | 100 | 88 | 100 | **86.0** |
| 19 | Inkling-2-Mini-**Unbound** v2 (nokeepai, uncensored; UD-Q4_K_XL graft with NVFP4 tail, 15.6 GB), **Maya engine** v1.1.84 + drafter, A4500 only, reasoning effort low (note below), vision | `start-maya.bat unbound-262k-fast` | 262k | 132.7 | 69 | 100 | 75 | 100 | 67 | 88 | 100 | **85.4** |
| 20 | **Qwen4-35B-A3B** UD-IQ3_XXS (17.2 GB + engram, A4500 only), llama.cpp master b12973 `kernel\bin-qwen4`, engram table (11.5 GB) in RAM from the SSD, vision; 95.2 with reasoning on | `a4500-iq3xxs-nodraft-512k-q4-ub64-mmC` | 512k | 61.7 | 81 | 95 | 58 | 75 | 100 | 88 | 100 | **85.3** |
| 21 | Qwen3.8-27B NariQ 3.0 bpw + **grafted MTP layer** (12.9 GB, nari-labs trellis, A4500, MTP head from `tools/mtp_graft.py`, [on Hugging Face](https://huggingface.co/abdelhayali91/Qwen3.8-27B-NariQ-MTP-GGUF)), vision on the V100 | `64k-mtp` | 64k | 56.9 | 75 | 95 | 50 | 88 | 100 | 88 | 100 | **85.0** |
| 22 | **Qwen4-35B-A3B** UD-IQ2_XS (13.0 GB + engram, **V100 only**) + MTP 2, llama.cpp master b12973 `kernel\bin-qwen4`, engram table (11.5 GB) in RAM from the SSD, vision; **98.2 with reasoning on** (board below) | `v100-iq2xs-mtp2-262k-q4-ub64-mmC` | 262k | 74.5 | 88 | 100 | 42 | 88 | 100 | 75 | 100 | **84.5** |
| 23 | Qwen3.8-27B UD-Q5_K_XL (20.9 GB, MTP), vision | `128k` | 128k | 51.3 | 88 | 95 | 58 | 100 | 100 | 88 | 50 | **82.6** |
| 24 | Phai-A1-35B-1M i1-Q5_K_M (25.3 GB, MoE, MTP, coding / agent fine-tune of Qwen3.6-35B-A3B), vision | `128k` | 128k | 101.6 | 75 | 95 | 42 | 75 | 100 | 88 | 100 | **82.0** |
| 25 | Qwen3.8-27B pi-adapted (harness-hub LoRA on UD-Q5_K_XL 21.0 GB + 0.3 GB, MTP), vision | `128k` | 128k | 43.8 | 81 | 100 | 50 | 100 | 100 | 88 | 50 | **81.2** |
| 26 | Qwen3.8-27B opencode-adapted (harness-hub OpenCode LoRA on UD-Q5_K_XL 21.0 GB + 0.3 GB, MTP), vision | `128k` | 128k | 44.1 | 81 | 100 | 50 | 100 | 100 | 88 | 50 | **81.2** |
| 27 | Qwen3.8-27B UD-Q5_K_XL (21.0 GB, unsloth update 2026-11-12, MTP), vision | `128k` | 128k | 51.3 | 75 | 100 | 50 | 100 | 100 | 88 | 50 | **80.4** |
| 28 | Ternary Bonsai 2.5 27B PTQ1_0 (5.8 GB, PrismML ternary Qwen3.8-27B, 1.76 bpw, MTP, **V100 only**), vision | `fast` | 32k | 105.1 | 81 | 100 | 42 | 100 | 100 | 88 | 50 | **80.1** |
| 29 | Ripple-65B Preview AD-IQ3_XXS (28.0 GB, dense), text only | `64k` | 64k | 13.9 | 75 | 100 | 83 | 100 | 100 | - | 100 | **79.8**\* |
| 30 | Kintsugi-27B (Qwen3.8-27B at 2.47 bpw, 10.5 GB, EXL3 trellis, A4500 only, MTP), vision | `128k` | 128k | 89.6 | 88 | 95 | 42 | 88 | 83 | 88 | 50 | **76.1** |
| 31 | Inkling-2-Mini SQ-15 on the **Strata 0.2.19 engine** (14.35 GB, A4500 only, reasoning effort low), text only here | `start-maya.bat strata` | 64k | 74.3 | 81 | 95 | 50 | 100 | 83 | - | 50 | **65.6**\* |
| 32 | MiniCPM5-15B-A2.5B Q8_0 (16.0 GB, openbmb, MoE 2.5B active, A4500 only) + DSpark drafter (4 ahead), llama.cpp master `kernel\bin-dfl2`, text only; 73.1 with reasoning on (board below), 74.8 over the 6 text categories | `a4500-q8-dsp4-64k-q8` | 64k | 127.6 | 81 | 80 | 50 | 88 | 100 | - | 50 | **64.1**\* |
| 33 | GigaChat4 37B-A4B Q4_K_M (23.3 GB, Giga MoE, llama.cpp PR #32767 build `kernel\bin-giga`, both cards 75/25), text only; 77.7 with reasoning on (board below) | `262k` | 262k | 78.1 | 63 | 90 | 42 | 100 | 83 | - | 50 | **61.1**\* |
| 34 | Raon-1-mini IQ4_XS (16.2 GB, KRAFTON 30B-A4B MoE trained from scratch, A4500 only), text only | `262k` | 262k | 93.1 | 94 | 95 | 50 | 88 | 100 | - | 0 | **60.9**\* |
| 35 | Apex-35B-V1.0 Q4_K_M (21.7 GB, MoE, fine-tune of Qwen3.6-35B-A3B), text only | `262k` | 262k | 100.2 | 50 | 85 | 25 | 63 | 100 | - | 100 | **60.4**\* |
| 36 | MiniCPM5-15B-A2.5B Q4_K_M (9.1 GB, openbmb, MoE 2.5B active, **V100 only**) + DSpark drafter (2 ahead), llama.cpp master `kernel\bin-dfl2`, text only; 69.5 with reasoning on (board below), 68.8 over the 6 text categories | `v100-q4-dsp2-128k` | 128k | 167.4 | 50 | 75 | 50 | 88 | 100 | - | 50 | **58.9**\* |
| 37 | Kimi-Linear 48B-A3B abliterated i1-Q4_K_M (27.7 GB), text only | `262k` | 262k | 100.9 | 56 | 60 | 50 | 88 | 100 | - | 50 | **57.7**\* |
| 38 | Qwen2.5-Coder-32B PCB GRPO (Simonssb LoRA on Q4_K_M 19.9 GB + 0.5 GB, dense), text only | `32k` | 32k | 20.0 | 63 | 60 | 42 | 75 | 50 | - | 50 | **48.5**\* |

Qwen3.8-40B Ultimate Heretic (marked "thinking on") ran with reasoning on (`eval_thinking`, 5x token budget): with `enable_thinking=false` this model still reasons, into
the answer, without closing `</think>`, which scored 80.7 (instruction following 8.3, coding 68.8). All other rows ran
with reasoning off, so its rank is not a like-for-like comparison: thinking on usually helps instruction following and coding.

Inkling on the Maya engine (row 5): Maya's server does not open Inkling's reasoning block itself, so with the suite's `enable_thinking=false` the model
does not reason at all (76.1, the same for every Maya build); this row ran with thinking enabled at reasoning effort low
(`EVAL_THINKING=1`, the 2,048-token budget), which matches what llama.cpp's Inkling parser does at effort minimal in the
other Inkling rows. Coding with reasoning off on the same preset: 87.5 at 162 tok/s.

Inkling-2-Mini-Unbound against the original on the Maya engine v1.1.84 (same preset 262k-fast, same A4500; low = the 2,048-token
budget as in row 5, medium / high = `EVAL_EFFORT`, 5x budget). The original also scores 91.1 on v1.1.84, so the engine does not
change answers. Unbound gives up about 5 points at low and medium (instruction following, agent, some coding); at high it holds
up better than the original, which over-thinks (coding and search fall):

| reasoning effort | original | Unbound v2 |
|---|---|---|
| low | **91.1** (coding 75, instr 92, agent 83) | 85.4 (coding 69, instr 75, agent 67) |
| medium | **90.8** (coding 81, search 88, vision 100) | 86.3 (coding 75, search 75) |
| high | 81.8 (coding 56, search 63) | **86.6** (coding 56, instr 92, vision 100) |

**Removed 2026-12-04** (model files deleted, hidden in the app; configs and results kept): low scores - Raon-1 mini, GigaChat4-37B-A4B, MiniCPM5-15B, Kintsugi-27B, Ternary-Bonsai-2.5-27B QSA, the Inkling-2-Mini EXL3 copy; replaced by Qwen4 - Qwen3.8-27B NariQ, OpenCode and Pi, Huihui-Qwen3.6-35B-A3B. Also hidden: seven entries whose files are not on this PC (Apex-35B, Kimi-Linear-48B, Muse-Glimmer-30B, Nanbeige4.3-33B, Qwen2.5-Coder-32B-PCB, Qwen3.8-27B Nov12, Ripple-65B).

\* Text-only models: the suite scores the missing vision category as 0. Over the 6 text categories Ripple averages 93.1, Inkling on Strata 76.6, Raon 71.1 (its long-context answers all failed), Apex 70.4
(the best instruction-following score here, 83) and Kimi 67.3. Many reasoning misses are
format (it ends with a LaTeX `\[ ... \]` block, so the graded last line is `\]`), but the coding misses are real bugs.

The V100-only references on the same suite: OrcaCyber Mix-13G 89.8 at 60 tok/s (32k), MiniCPM-V 4.7 Q3 mix 87.5 at
93 tok/s, Qwen3.6-35B-A3B UD-IQ3_XXS 88.4 at 119 tok/s (64k). Two GPUs give the bigger quants and 2-8x the context; for the
small-active MoE models one V100 with a 3-bit quant is faster (the whole model sits on the faster card, no hand-over).

## Leaderboard with reasoning on (hard suite, same 72 tasks)

Same presets as above with reasoning on (`EVAL_THINKING=1`, 5x token budget). Inkling-2-Mini uses reasoning effort high
(`a4500-32k-q8-high`). gen tok/s is the mean over the run. Regenerate the chart and table with `python tools/reasoning_chart.py`.

![Hard suite, reasoning on vs off](docs/reasoning-on.png)

| # | model | gen tok/s | coding | reasoning | instr | search | agent | vision | longctx | **overall on** | off | change |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **Qwen4-35B-A3B UD-IQ2_XS, V100 only** (MTP 2, 262k, reasoning effort high) | 70.7 | 88 | 100 | 100 | 100 | 100 | 100 | 100 | **98.2** | 84.5 | +13.7 |
| 2 | **Qwen4-35B-A3B UD-Q4_K_XL, both cards** (512k, reasoning effort high) | 60.1 | 94 | 100 | 92 | 100 | 100 | 100 | 100 | **97.9** | 88.9 | +9.0 |
| 3 | **Qwen4-35B-A3B UD-IQ3_XXS, A4500 only** (512k, reasoning effort high) | 61.0 | 88 | 100 | 92 | 88 | 100 | 100 | 100 | **95.2** | 85.3 | +9.9 |
| 4 | Surogate3.7-35B-A3B Q5_K_M | 101.6 | 81 | 100 | 92 | 88 | 100 | 100 | 100 | **94.3** | 88.1 | +6.2 |
| 5 | Qwen3.8-40B Ultimate Heretic | 37.3 | 81 | 100 | 83 | 100 | 100 | 88 | 100 | **93.1** | 80.7 | +12.4 |
| 6 | Phai-A1-35B-1M i1-Q5_K_M | 92.4 | 81 | 100 | 83 | 88 | 100 | 88 | 100 | **91.4** | 82.0 | +9.4 |
| 7 | Qwen3.8-27B NariQ 3.0 bpw + MTP | 51.5 | 44 | 95 | 100 | 100 | 100 | 100 | 100 | **91.3** | 85.0 | +6.3 |
| 8 | Qwen3.8-27B UD-Q5_K_XL | 46.1 | 50 | 100 | 100 | 100 | 100 | 88 | 100 | **91.1** | 82.6 | +8.5 |
| 9 | WeMM-Ecom-35B-A3B Q5_K_M | 87.2 | 81 | 100 | 67 | 100 | 100 | 88 | 100 | **90.8** | 87.2 | +3.6 |
| 10 | Qwen3.6-35B-A3B UD-Q5_K_XL | 95.3 | 81 | 100 | 92 | 75 | 100 | 88 | 100 | **90.8** | 88.4 | +2.4 |
| 11 | Ternary Bonsai 2.5 27B PTQ1_0 | 86.5 | 44 | 100 | 100 | 100 | 100 | 88 | 100 | **90.2** | 80.1 | +10.1 |
| 12 | Inkling-2-Mini IQ4_NL | 36.2 | 56 | 100 | 83 | 62 | 83 | 100 | 100 | **83.6** | 92.0 | -8.4 |
| 13 | GigaChat4 37B-A4B Q4_K_M (text only, 5x budget) | 77.3 | 81 | 100 | 75 | 88 | 100 | 0 | 100 | **77.7** | 61.1 | +16.6 |
| 14 | MiniCPM5-15B-A2.5B Q8_0 (text only, 5x budget) | 117.2 | 75 | 95 | 67 | 75 | 100 | 0 | 100 | **73.1** | 64.1 | +9.0 |
| 15 | MiniCPM5-15B-A2.5B Q4_K_M (text only, 5x budget) | 145.0 | 38 | 95 | 92 | 62 | 100 | 0 | 100 | **69.5** | 58.9 | +10.6 |
| 16 | Apex-35B-V1.0 Q4_K_M (text only) | 101.0 | 31 | 95 | 58 | 88 | 100 | 0 | 100 | **67.4** | 60.4 | +7.0 |

- Reasoning raises instruction following on every Qwen model (Qwen3.8-27B 58 -> 100, Qwen3.6 50 -> 92) and fixes
  Qwen3.8-27B's long-context misses (50 -> 100). It costs coding: Qwen3.8-27B drops 88 -> 50 and Inkling 81 -> 56, mostly
  tasks where the model is still reasoning when the token budget ends and never writes the code.
- Inkling-2-Mini is the only model that loses overall (92.0 -> 83.6; search 100 -> 62 too). Keep it on effort minimal.
  The same run on the unsloth PR build scored 83.0.
- For coding keep reasoning off; for instruction-heavy or long-document work Surogate (94.3, 102 tok/s) or Qwen3.8-27B
  (91.1, 46 tok/s) with reasoning on are the strongest here.

## Presets

| model | preset | config | ctx | KV | tok/s (mean of code + chat) | 7k prompt |
|---|---|---|---|---|---|---|
| orcacyber-nano-27b | **128k** (default) | `auto-mtp3-128k` | 128k | f16 | **58.2** | 974 t/s |
| | code | `auto-dsp15-32k` (DSpine) | 32k | f16 | 52.1 (**78.2** on code) | 793 t/s |
| | 262k | `l55-mtp3-262k-q8` | 262k | q8_0 | 56.5 | 958 t/s |
| qwen3.6-35b-a3b | **128k** (default) | `auto-mtp3-128k` | 128k | f16 | **95.2** (109.7 on code) | 919 t/s |
| | fast | `l60-mtp3-32k` | 32k | f16 | 96.6 (111.0 on code) | 989 t/s |
| | 262k | `auto-mtp3-262k-q8` | 262k | q8_0 | 86.0 | 916 t/s |
| minicpm-v4.7-35b-a3b | **128k** (default) | `auto-nodraft-128k` | 128k | f16 | **87.0** | 1055 t/s |
| | fast | `auto-nodraft-32k` | 32k | f16 | 91.6 | 1055 t/s |
| | 262k | `auto-nodraft-262k-q8` | 262k | q8_0 | 82.3 | 1051 t/s |
| gemma4-31b-ara-heretic | **64k** (default) | `auto-mtp4-64k` | 64k | f16 | **42.7** (48.5 on code) | 784 t/s |
| | fast | `auto-mtp4-32k` | 32k | f16 | 43.8 (50.0 on code) | 831 t/s |
| | 128k | `auto-mtp4-128k-q8` | 128k | q8_0 | 39.3 | 829 t/s |
| qwen3.8-27b-nov12 | **128k** (default) | `l60-mtp3-128k` | 128k | f16 | **47.2** (53.6 on code) | 901 t/s |
| | fast | `l45-mtp4-32k` | 32k | f16 | 48.9 (58.2 on code) | 866 t/s |
| | 262k | `l65-mtp3-262k-q4-ub256` | 262k | q4_0 | 45.3 | 844 t/s |
| inkling-2-mini | **32k** (default) | `a4500-32k-q8-min-s` (A4500 only) | 32k | q8_0 | **58.1** | 853 t/s |
| | think | `a4500-32k-q8-high-s` (reasoning high) | 32k | q8_0 | 57.8 | 809 t/s |
| | 64k | `a4500-64k-q8-ub128-min-s` | 64k | q8_0 | 57.2 | 611 t/s |
| | 128k | `a4500-128k-q4-ub64-min-s` | 128k | q4_0 | 57.7 | 498 t/s |
| inkling-2-mini-abliterated | **32k** (default) | `a4500-32k-min` (A4500 only, Mix-16G) | 32k | f16 | **61.5** | 815 t/s |
| | 128k | `a4500-128k-q4-ub64-min` | 128k | q4_0 | 59.1 | 453 t/s |
| | v100 | `v100-32k-q8-ub128-min` (**V100 alone**, Mix-12G) | 32k | q8_0 | 53.9 | 578 t/s |
| | v100 128k | `v100-128k-q4-ub32-min` (V100 alone, Mix-12G) | 128k | q4_0 | 53.3 | 323 t/s |
| | both | `both-l4-32k-min` (layers 4 / 44, Mix-16G) | 32k | f16 | 36.3 | 772 t/s |
| inkling-2-mini-uncensored | **32k** (default) | `a4500-32k-min-s` (A4500 only) | 32k | f16 | **54.6** | 887 t/s |
| | think | `a4500-32k-high-s` | 32k | f16 | 53.8 | 816 t/s |
| | 64k | `a4500-64k-q8-ub128-min-s` | 64k | q8_0 | 52.5 | 586 t/s |
| | 128k | `a4500-128k-q4-ub64-min-s` | 128k | q4_0 | 52.8 | 498 t/s |
| | v100 | `v100-32k-q8-ub128-min-s` (**V100 only**, AD-IQ3_S) | 32k | q8_0 | **48.3** | 597 t/s |
| | v100-64k | `v100-64k-q8-ub64-min-s` (V100 only) | 64k | q8_0 | 47.9 | 457 t/s |
| | v100-128k | `v100-128k-q4-ub32-min-s` (V100 only) | 128k | q4_0 | 47.8 | 320 t/s |
| inkling-2-mini (Maya engine) | 64k (`start-maya.bat 64k`) | `configs/maya/inkling-2-mini-64k.json` (A4500 only, effort low) | 64k | fp8 | **86-92** | - |
| | code | `configs/maya/inkling-2-mini-code.json` (DSpark drafter) | 24k | fp8 | 76 prose, **97-134** code | - |
| | **512k-fast** (default: `start-maya.bat`, first in the GUI) | `configs/maya/inkling-2-mini-512k-fast.json` (Maya v1.1.75, A4500, NVFP4-tail file + drafter; prompts under ~256k) | 512k | fp8 | **118-162 code, 92-97 prose** | - |
| | **262k-fast** | `configs/maya/inkling-2-mini-262k-fast.json` (Maya v1.1.75, A4500, NVFP4-tail file + drafter) | 262k | fp8 | **153-161 code, 92-96 prose** | - |
| | **128k-fast** | `configs/maya/inkling-2-mini-128k-fast.json` (Maya v1.1.75, A4500, NVFP4-tail file + drafter) | 128k | fp8 | **169 code, 86 prose** | - |
| | 64k-new | `configs/maya/inkling-2-mini-64k-new.json` (Maya v1.1.74, A4500) | 64k | fp8 | **92** code, **92** prose | - |
| | 128k | `configs/maya/inkling-2-mini-128k.json` (Maya v1.1.74, A4500, expert lending) | 128k | fp8 | 90 code, 90 prose | - |
| | 262k | `configs/maya/inkling-2-mini-262k.json` (Maya v1.1.74, A4500, expert lending) | 262k | fp8 | 90 code, 90 prose (56-70 deep) | - |
| | v100 | `configs/maya/inkling-2-mini-v100.json` (Maya v1.1.73, **V100 alone**) | 32k | fp8 | 52 code, 20-27 prose | - |
| | strata | `configs/maya/inkling-2-mini-strata.json` (Strata 0.2.19 engine, SQ-15 pack, A4500, text only) | 64k | fp8 | 64.4 code, 44.2 prose | ~650 t/s |
| | polystrata | `configs/maya/inkling-2-mini-polystrata.json` (PolyStrata v0.2.20-poly.7 engine, UD-Q4_K_XL GGUF, A4500, text only) | 64k | fp8 | 72-75 code, 69-71 prose | 1114 t/s (10.5k) |
| | strata-dflash2 | `configs/maya/inkling-2-mini-strata-dflash2.json` (Strata 0.2.23 engine 0.1.71, SQ-15 pack + DFlash 2 drafter, A4500, text only) | 64k | fp8 | 52-59 code, 42-47 prose (greedy: 88-116 / 63) | 1612 t/s (10.5k) |
| | v100-dflash2 | `configs/maya/inkling-2-mini-v100-dflash2.json` (Strata 0.2.23 engine 0.1.71 CUDA 12, SQ-10 pack + DFlash 2, **V100 alone**, text only) | 64k | fp8 | 54-56 code, 43-45 prose (greedy: 97-116 / 72-82) | 1458 t/s (10.5k) |
| | sq20-dflash2 | `configs/maya/inkling-2-mini-sq20-dflash2.json` (Strata 0.1.71, SQ-20 pack + DFlash 2, A4500 alone, experts past VRAM in RAM) | 64k | fp8 | 20-23 code, 19-28 prose (greedy: 32-39 / 25-36) | 619 t/s (10.5k) |
| | sq20-2gpu-dflash2 | `configs/maya/inkling-2-mini-sq20-2gpu-dflash2.json` (Strata 0.1.71 CUDA 12, SQ-20, A4500 + V100 `--gpus 2`; the drafter does not run on two cards) | 64k | fp8 | 31 code, 31 prose | 1406 t/s (10.5k) |
| kintsugi-27b | **128k** (default) | `a4500-mtp3-128k-q8` (A4500 only, MTP 3 + lookup) | 128k | q8_0 | **91.8** | 1450 t/s |
| | fast | `a4500-dfl7-32k` (DFlash2 drafter) | 32k | f16 | 92.2 | 1395 t/s |
| | 262k | `a4500-mtp3-262k-q4` | 262k | q4_0 | 91.0 | 1449 t/s |
| surogate-3.7-35b | **128k** (default) | `l60-mtp3-128k` | 128k | f16 | **94.9** (111.0 on code) | 961 t/s |
| | fast | `l60-mtp3-32k` | 32k | f16 | 98.6 (115.8 on code) | 961 t/s |
| | 262k | `auto-mtp3-262k-q8` | 262k | q8_0 | 90.6 | 886 t/s |
| phai-a1-35b | **128k** (default) | `l60-mtp3-128k` | 128k | f16 | **86.1** (91.3 on code) | 919 t/s |
| | fast | `l50-mtp3-32k` | 32k | f16 | 93.7 (110.3 on code) | 759 t/s |
| | 262k | `auto-mtp3-262k-q8` | 262k | q8_0 | 83.8 (97.9 on code) | 840 t/s |
| wemm-ecom-35b | **128k** (default) | `auto-nodraft-128k` | 128k | f16 | **89.2** | 1000 t/s |
| | 32k | `auto-nodraft-32k` | 32k | f16 | 89.6 | 1004 t/s |
| | 262k | `auto-nodraft-262k` | 262k | f16 | 86.4 | 971 t/s |
| qwen2.5-coder-32b-pcb | **32k** (default) | `auto-nodraft-32k` | 32k | f16 | **20.9** | 684 t/s |
| | code | `auto-draft16-32k` (0.5B draft) | 32k | f16 | 19.6 (**30.6** on code, 8.6 on chat) | 629 t/s |
| | 128k | `l55-nodraft-128k-q4-yarn` | 128k | q4_0 | 20.4 | 549 t/s |
| qwen3.8-27b-pi | **128k** (default) | `l60-mtp3-128k` | 128k | f16 | **40.3** (46.6 on code) | 730 t/s |
| | fast | `l45-mtp4-32k` | 32k | f16 | 43.6 (49.9 on code) | 738 t/s |
| | 262k | `l65-mtp3-262k-q4-ub256` | 262k | q4_0 | 40.4 | 655 t/s |
| qwen3.8-27b-q4km | **128k** (default) | `l60-mtp3-128k` | 128k | f16 | **53.5** (60.2 on code) | 961 t/s |
| | fast | `l50-mtp3-32k` | 32k | f16 | 55.0 (62.0 on code) | 935 t/s |
| | 262k | `l60-mtp3-262k-q8` | 262k | q8_0 | 51.7 | 942 t/s |
| apex-35b-v1 | **262k** (default) | `l60-nodraft-262k` | 262k | f16 | **100.6** | 1133 t/s |
| | 128k | `l60-nodraft-128k` | 128k | f16 | 100.4 | 1127 t/s |
| | code | `auto-mtp3-32k` | 32k | f16 | 92.5 (**110.8** on code) | 923 t/s |
| qwen3.8-40b-heretic | **64k** (default) | `auto-mtp2-64k` | 64k | f16 | **35.7** (37.5 on code) | 580 t/s |
| | code | `auto-mtp4-32k` | 32k | f16 | 34.9 (**38.8** on code) | 586 t/s |
| | 128k | `l55-mtp3-128k-q4` | 128k | q4_0 | 34.5 | 578 t/s |
| muse-glimmer-30b | **128k** (default) | `auto-dfl15-128k` (DFlash) | 128k | f16 | **40.6** (45.5 on code) | 801 t/s |
| | fast | `auto-dfl12-32k` (DFlash) | 32k | f16 | 41.3 (46.8 on code) | 810 t/s |
| | nodraft | `auto-nodraft-128k` | 128k | f16 | 26.6 | 1165 t/s |
| huihui-gemma4-26b-a4b | **262k** (default) | `auto-nodraft-262k` | 262k | f16 | **87.5** | 1808 t/s |
| | fast | `l60-nodraft-32k` | 32k | f16 | 88.9 | 1904 t/s |
| | code | `auto-mtp2-262k` | 262k | f16 | 88.4 (**96.6** on code) | 1699 t/s |
| huihui-qwen3.6-35b-a3b | **128k** (default) | `auto-mtp3-128k` | 128k | f16 | **97.0** (105.4 on code) | 931 t/s |
| | fast | `auto-mtp4-32k` | 32k | f16 | 103.6 (120.9 on code) | 939 t/s |
| | 262k | `auto-mtp3-262k` | 262k | f16 | 93.7 | 927 t/s |
| kimi-linear-48b-a3b | **262k** (default) | `auto-262k` | 262k | f16 | **104.8** | 1299 t/s |
| | fast | `auto-32k` | 32k | f16 | 106.0 | 1276 t/s |
| | 512k | `auto-512k` | 512k | f16 | 102.1 | 1259 t/s |
| nanbeige4.3-33b | **64k** (default) | `auto-64k-q8` | 64k | q8_0 | **23.1** | 1045 t/s |
| | fast | `l50-32k` | 32k | f16 | 23.8 | 1094 t/s |
| | 128k | `auto-128k-q4` | 128k | q4_0 | 22.9 | 1035 t/s |
| ripple-65b | **64k** (default) | `auto-64k` | 64k | f16 | **14.8** | 427 t/s |
| | fast | `l50-32k` | 32k | f16 | 15.2 | 417 t/s |
| | 128k | `auto-128k-q8` | 128k | q8_0 | 14.4 | 404 t/s |
| | 262k | `auto-262k-q4` | 262k | q4_0 | 14.4 | 405 t/s |
| qwen3.8-27b | **128k** (default) | `l60-mtp3-128k` | 128k | f16 | **48.3** | 917 t/s |
| | fast | `layer-auto-mtp3-32k` | 32k | f16 | 50.2 | 952 t/s |
| | code | `auto-dsp15-32k` (DSpine) | 32k | f16 | 49.2 (**71.3** on code) | 759 t/s |
| | 262k | `l65-mtp3-262k-q4-ub256` | 262k | q4_0 | 46.0 | 846 t/s |

All presets pass the image test (vision models) and a ~7k-token prompt. Per-model findings:

- **DSpine** (tencent's 16-token drafter for Qwen3.8-27B, `Qwen3.8-27B-DSpine-b16-Q4_K_M.gguf`, kernel `bin-dspine` =
  the tested source + the DSpine commit of Ajay9o9/llama.cpp `dspine`, `kernel/patches/0003`): best on code, worse on chat.

  | target, 32k f16 | DSpine 15 drafted: code / chat / mean | DSpine 7 | MTP 3 mean |
  |---|---|---|---|
  | Qwen3.8-27B UD-Q5_K_XL | **71.3** / 27.2 / 49.2 (24% accepted) | 58.0 / 28.9 / 43.5 | 50.2 |
  | OrcaCyber Mix-15.7G | **78.2** / 26.1 / 52.1 (23% accepted) | 66.2 / 29.0 / 47.6 | 57.3 |

  It also works on OrcaCyber (a Qwen3.8-27B fine-tune), so both get a `code` preset with it. q8 KV is slower (47.1);
  OrcaCyber runs it at 128k (52.1), Qwen3.8-27B Q5_K_XL does not fit the drafter at 128k.
- **OrcaCyber**: same architecture as Qwen3.8-27B. MTP 3-4 beats its DFlash2 drafter (50.6-51.1). Both GPUs: 57.3 tok/s vs
  47.5 on the A4500 alone. 262k f16 KV does not fit; q8 does, with both cards nearly full.
- **Qwen3.6-35B-A3B**: unsloth's MTP build (MTP head in the file). MTP 3 95 tok/s vs 88 without (MTP 4: 112 on code,
  78 on chat). Splits within 3 tok/s. 262k f16 KV runs text (93.6) but the vision encoder runs out of memory on the
  A4500, so the 262k preset uses q8 KV.
- **Huihui Qwen3.6-35B-A3B abliterated** (Q4_K, 21.7 GB, MTP kept): as fast as the unsloth Q5 (MTP 3 102 tok/s at 32k,
  MTP 4 104, no draft 96) and 3.6 GB smaller, so 262k f16 KV fits with the vision encoder (93.7). Not run on the hard suite.
- **Gemma-4-31B-it ARA heretic** (richardyoung's refusal-removed fine-tune, mradermacher i1-Q5_K_M 21.9 GB, dense,
  vision; main kernel) with Google's MTP drafter for the base model (`gemma-4-31B-it-assistant.Q8_0.gguf` from
  AtomicChat, 0.5 GB): the fine-tune still accepts 61-76% of its drafts, so MTP 4 gives 1.77x (43.8 vs 24.8 tok/s at 32k;
  MTP 2 42.8, 3 42.7, 6 37.7). Splits within 1 tok/s (auto, 50/50, 60/40). Its global layers keep big KV: 64k f16 fits
  (19.6 + 14.2 GB), 128k needs q8 (39.3) or q4 (38.6), 262k does not fit even with q4. GPU log of the whole tune (1 s):
  both cards peak at 100% and average ~50% while busy (layer split = they take turns); V100 power spikes to 271 W over
  its 230 W limit and 84 C, A4500 170 W / 66 C. No crash. Not run on the hard suite.
- **Qwen3.8-27B, unsloth update of 2026-11-12** (`Qwen3.8-27B-UD-Q5_K_XL.gguf` changed in the repo; our old copy is
  kept, so the older results stay valid): MTP built in (72-74% accepted). 45/55 split runs out of V100 memory at 128k and
  262k, so the long-context presets use 60/40 and 65/35. 128k f16 60/40 47.2, 65/35 46.3; 262k q4 with ub 256 45.3; 262k q8
  60/40 does not start. Not run on the hard suite yet.
- **Maya engine for Inkling-2-Mini** (`maya-ik2` from alesha-pro/maya-inkling-mini, built from source with CUDA 13.4 for
  the A4500; not llama.cpp, see `kernel/SOURCE.md`): every one of the 3,072 experts stays in VRAM and a token is one CUDA
  graph (~780 launches against ~7,350 in llama.cpp). On the A4500 with unsloth's `UD-Q4_K_XL`: **86-92 tok/s** at 64k
  (against 58.1 for `bin-inklings`, 36 for upstream llama.cpp). The A4500's 20 GB holds 64k with every expert resident;
  81,920 and up fall back to an expert cache in system RAM (12-17 tok/s). The official DSpark drafter (0.76 GiB) fits
  with 24k context: 134 tok/s on a code answer, 97 on another, prose 76 (drafting does not pay on free text). Hard suite
  **89.6** at 64k with reasoning effort low, images on the CPU encoder (coding 81, instructions 75, vision 88, long context
  100). Effort: Maya's server does not open the reasoning block itself, so at `minimal` the model does not reason at all
  (hard suite 63.6 text only: instructions 42, long context 50); llama.cpp's Inkling parser opens it, which is why its
  `minimal` runs score like Maya's `low`. Start: `start-maya.bat` (now the `262k-fast` preset), `start-maya.bat 64k` or `start-maya.bat code`, port 8899, A4500 only;
  it can run next to `start.bat inkling-2-mini-uncensored v100 8900` on the V100. **In the GUI** (and so in the phone /
  desktop app) it is the model `inkling-2-mini-maya` with presets `64k` and `code` (engine type `maya`: the launcher fills
  in the `configs/maya` template, starts Maya's Python server from venv `D:\venvs\maya` with only the A4500 visible, and
  stops the whole process tree). `64k` takes ~140 s to load (14.7 GiB of experts copied to VRAM), `code` ~40 s. No
  tune.ps1 support.
- **Maya v1.1.73 for Inkling-2-Mini: the V100 and longer context** (mw00/project-maya, built from source with CUDA 12.9
  for sm_70 + sm_86 in `kernel/build-maya2`; CUDA 13 has no sm_70). It keeps the experts that do not fit in pinned RAM,
  the most-picked ones (its profile `data/expert-profile-ik2mini.bin`, `IK2_WARM`) in VRAM, and runs on the V100 with its
  own `mma.m8n8k4` kernels. Presets (`start-maya.bat <preset> [port]` and the GUI), code / prose tok/s:
  `v100` (V100 alone, 32k) **52** / 20-27, the A4500 stays free (coding 87.5, reasoning 90 on a partial hard suite, vision
  passes); `64k-new` (A4500, every expert resident) **88** / 87; `128k` 80 / 37; `262k` 58 / 22. Prose is slower once
  experts come from RAM: the profile favours the experts code uses. unsloth's `UD-Q3_K_XL` does not load (IQ2_XS experts).
  **Two cards are slower than one** (262k, synthetic decode): A4500 alone with RAM offload 39.9 tok/s, layer split 25.8,
  expert parallel (`IK2_EP=1`) 14.5, and an uneven split tried here (layers 0-5 / 6-23: 34.8; 0-17 / 18-23: 19.3); the
  A4500 and V100 have no peer access, so every hop goes through RAM, which costs more than fetching experts. Maya has no
  option to put only the KV cache on the second card.
- **Maya v1.1.74 for Inkling-2-Mini: full speed at 128k and 262k** (same build steps, `kernel/build-maya3`). The part of
  the KV cache a chat has not reached yet now holds the experts that used to come from RAM (expert lending), handed back
  as the chat grows. Presets `64k-new`, `128k` and `262k` moved to it (A4500 alone, code / prose tok/s): `64k-new` 88 / 87
  -> **92 / 92**, `128k` 80 / 37 -> **90 / 90**, `262k` 58 / 22 -> **90 / 90**; 8k prompts ~1,140 tok/s on all three, images
  work. Deep in a chat at 262k (one prompt, then a 300-token answer): 29k tokens read at 1,019 tok/s then 57 tok/s, 71k at
  1,116 then 70, 143k at 1,017 then 56, each answer right. Hard suite with reasoning on (effort low, as the 89.6 run):
  **90.2** at 64k (coding 69, reasoning 100, instructions 92, search 100, agent 83, vision 88, long context 100). With
  the suite's default `enable_thinking: false` Maya does not reason at all: 76.1 for v1.1.73, v1.1.74 and the first
  build alike (instructions 42, long context 50; 75.4 at 262k), so v1.1.74 gives the same answers as v1.1.73. The
  `v100` preset stays on v1.1.73 until it is tested on the V100 (busy). Two GPUs for Inkling are Linux only in v1.1.74.
- **Inkling-2-Mini above 100 tok/s at 128k-262k on the A4500 alone** (presets `262k-fast`, `128k-fast`). Why the
  long-context presets were stuck at 90: at 128k and above not every expert fits on 20 GB, Maya runs its offload path,
  and there drafting has to use the slower "mode A" decoding (prose 60-80 with the drafter; streaming the KV cache from
  RAM instead was 33 tok/s). Fix: UD-Q4_K_XL keeps the experts of layers 20-23 in Q8_0 (4.0 GiB) while layers 0-19 are
  NVFP4; `tools/ik2_nvfp4_tail.py` re-quantizes those four layers to NVFP4 with per-expert scales in unsloth's own
  convention (relative RMS error 0.095 against the Q8_0, like any NVFP4 layer; every other tensor byte for byte), giving
  `Inkling-2-Mini-UD-Q4_K_XL-nvfp4tail.gguf` at 15.6 GB instead of 17.6. Now every expert stays in VRAM with Maya
  v1.1.75's GGUF drafter (`IK2_DRAFT_CTX=16384`, `IK2_VISION_GIB=0`; images still work on the CPU encoder). Code / prose
  tok/s: **262k 153-161 / 92-96** (no drafter 92 / 92), **128k 169 / 86** (no drafter 94 / 94); after a 143k-token prompt
  **106** tok/s, prompts ~1,000-1,130 tok/s. Hard suite with reasoning on: **91.1** (UD-Q4_K_XL 90.2), and the suite's
  answers came at **139.9 tok/s** on average (86.4 before).
- **512k-fast (the default)**: the same file and drafter at `--max-context 524288` on the A4500 alone. At 512k part of
  the experts leave VRAM until the chat fills the cache (Maya lends the unused cache to them), yet with the drafter it
  runs 118-162 tok/s on code, 92-97 on prose (59-64 without the drafter). After a prompt of 29k tokens 47 tok/s (the
  first request after a start, while the lent experts are still copied in), 143k **103**, 227k 77, every answer right;
  hard suite with reasoning on **91.1** at 128.5 tok/s (coding 75 there: with reasoning on the thinking shares the
  suite's 2,048-token answer budget and three answers ran out before the code; with the 5x budget the other reasoning-on
  runs use, coding is 81.2 - `edit` names its function differently, `regex` and `roman_parse` miss cases, as on the
  other Inkling builds). **Keep prompts under ~256k**: a 287k-token prompt stopped the
  A4500 mid-prompt (no GPU activity for 4 minutes, then corrected PCIe errors on its root port) and Windows stopped
  with bugcheck 0x133 (DPC_WATCHDOG_VIOLATION). 1M on the A4500 alone runs at 6 tok/s (the 16 GiB cache leaves no
  room for experts); 1M on both cards is not tested yet.
- **Maya v1.1.75 for Inkling-2-Mini: drafting everywhere, two cards on Windows** (`kernel/build-maya4`; its build
  could not fetch the pinned ggml, so `-DMAYA_GGML_DIR` points at the same commit already fetched for v1.1.74). Its GGUF
  drafter (`dspark-Inkling-2-Mini-Q8_0.gguf`, 0.4 GB, checksum verified) and `--drafting auto`, which times no
  drafting / the prompt lookup / the drafter once per PC. Measured here (code / prose tok/s, two runs each): A4500 64k
  92 / 91 (the drafter does not fit beside every expert, auto keeps the prompt lookup: no change); 128k 98-142 / 62-72
  and 262k 96-121 / 59-62 with the drafter, against **90 / 90** for v1.1.74's expert lending without it, so the
  `128k` / `262k` presets stay on v1.1.74. V100 alone 32k: 50-55 / 19-20 without drafting, 48 / 14-17 with it (auto
  picked the drafter by 30.7 vs 28.6 tok/s on its own short test) - no better than v1.1.73's `v100`. **Both cards now
  run on Windows** (`--gpus 2`, the server fix of v1.1.75): new preset `2gpu`, A4500 + V100 at 262k, **69-72 / 28-30**:
  the V100 holds the experts the A4500 cannot, but every token copies through RAM (no peer access), so the A4500 alone
  is faster. Prompts ~1,000-1,460 tok/s and images work on every preset.
- **Strata 0.2.19 for Inkling-2-Mini** (Niko1221/Strata, its prebuilt `strata-inkling` 0.1.65 CUDA 12 engine in
  `kernel/strata-inkling`, and the `SQ-15` pack from `strata-engine/Inkling-2-Mini-Strata`, 14.35 GB, checksums verified).
  The engine speaks Maya's line protocol, so Maya's server runs it: preset `strata` (`start-maya.bat strata`, the GUI),
  A4500 alone, 64k, FP8 KV, its built-in DSpark drafter. **64.4 tok/s on code, 44.2 on prose** (its own `--bench`: 77.2
  with DSpark, 43.1 without), 8k prompt ~650 tok/s, load ~2 min. Slower than Maya's `64k-new` (88 / 87) on the same card:
  Strata's fast kernels target RTX 40 / 50 (sm_89 / sm_120). Hard suite **65.6**, text only (Maya's image-encoder command
  is "unknown" to it, and its own vision pack only works inside the Strata app): coding 81, reasoning 95, instructions 50,
  search 100, agent 83, long context 50; 76.6 over the 6 text categories. That run had reasoning off (the suite's default); Maya with reasoning off scores 74.2
  over the same 6, with reasoning on (its 89.6 / 90.2) 90.6. The V100 was
  not tested (it was busy with another server). `--bench` reads only `.strata` packs, not GGUF.
- **PolyStrata v0.2.20-poly.7 for Inkling-2-Mini** (simplexai-labs/PolyStrata, its prebuilt Windows `strata-poly` 0.1.66,
  CUDA 13, sm_75 / 80 / 86 / 89 / 120, in `kernel/polystrata-0220p7`; no V100). It reads unsloth's `UD-Q4_K_XL` GGUF
  directly and speaks Maya's line protocol, so Maya's server runs it: preset `polystrata` (`start-maya.bat polystrata`),
  A4500 alone, 64k, FP8 KV. All 3,072 experts in VRAM (14.7 GiB), load 125 s. **72-75 tok/s on code, 69-71 on prose**,
  65-67 after a 10.5k-token prompt read at 1,114 tok/s (two runs each, 800 tokens). It has no drafter for Inkling (its
  draft block and DSpark are not used: `draft_n` 0), so it is faster than Strata 0.2.19 (64 / 44) but slower than Maya
  v1.1.84's `512k-fast` (118-162 code, 84-87 prose) on the same card. Not run on the hard suite.
- **DFlash 2 drafter for Inkling-2-Mini** (incoai/Inkling-2-Mini-DFlash2; its own runtime is SGLang with the BF16 model
  on an H200). Maya has no DFlash 2 for Inkling, so it was run on Strata 0.2.23's `strata-inkling` 0.1.71 (CUDA 13, in
  `kernel/strata-inkling-0171`) with strata-engine's 4/8-bit copy of the drafter (`Inkling-2-Mini-DFlash2-mix`, 552 MB,
  SHA-256 checked, saved as `models/inkling-2-mini-maya/dflash2.safetensors`, which the engine picks up by itself):
  preset `strata-dflash2`, SQ-15 pack, A4500 alone, 64k, FP8 KV. The same bench, same day, two runs each, 800 tokens:
  at the model's default sampling (temperature 1.0) **52-59 tok/s on code, 42-47 on prose** (about half the drafted
  tokens accepted); greedy 88-116 on code, 63 on prose (73-87% accepted on code). Maya v1.1.84 `512k-fast` (DSpark
  drafter) on the same prompts: 103-123 code, 75-81 prose at the default sampling, 104-105 / 81-85 greedy. So DFlash 2
  drafts well, but Strata's kernels are slow on the A4500 (sm_86; they target RTX 40 / 50) and Maya stays the fastest.
  A 10.5k-token prompt reads at 1,612 tok/s on Strata. Raw numbers in `results/strata-dflash2-bench-*.txt`.
  **On the V100** (Strata's CUDA 12 build 0.1.71 has sm_70, `kernel/strata-inkling-0171-cu12`; SQ-10 pack, 13.7 GB used,
  preset `v100-dflash2`, port 8900 next to Maya on the A4500): 54-56 code, 43-45 prose at the default sampling, greedy
  97-116 / 72-82, about the same as on the A4500 and well ahead of Maya's `v100` preset (52 code, 20-27 prose). This is
  the fastest Inkling on the V100 here. Raw numbers in `results/v100-dflash2-bench-*.txt`.
  Hard suite (reasoning off, the suite's default, text only): **V100 SQ-10 + DFlash 2 61.0** (coding 69, reasoning 100,
  instructions 25, search 100, agent 83, long context 50; 71.2 over the 6 text categories, 107 tok/s during the suite).
  **SQ-20** (strata-engine's 19.35 GB pack, identical to the original in Strata's tests, SHA-256 checked): it does not fit
  the A4500 alone (20-28 tok/s with experts in RAM, DFlash 2 still on); on both cards (`--gpus 2`, 10 + 12 GB) every expert
  stays on the GPUs but the drafter is off: a flat 31 tok/s. Hard suite on two cards **66.3** (coding 94, reasoning 95,
  instructions 42, search 100, agent 83, long context 50; 77.3 over the 6 text categories), the best Strata score here and
  far below Maya `512k-fast` (91.1 with reasoning low, vision on, 118-162 tok/s on code).
- **Qwen4-35B-A3B** ([unsloth GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF), MoE 35B / 3B active, hybrid
  Gated DeltaNet + sparse attention, MTP, vision, 1M native context, plus a 20B **engram** n-gram table). Needs llama.cpp
  with PR #33626 (merged 2026-12-03): `kernel\bin-qwen4` = master 59b716523 (b12973), built with
  `tools\build-kernel.bat D:\pxa\cuda-12.9 qwen4`. Every quant ships the same 11.5 GB `-00002` engram shard (IQ4_NL,
  SHA-256 419b9385…), downloaded once; it stays in system RAM with unsloth's flags `-ot per_layer_token_embd=CPU
  --load-mode mmap --lazy-mode on`. D: is a hard disk and the engram is read at random, so it lives on the NVMe SSD
  (`C:\ssd-models\qwen4`, junction `models\qwen4-35b-a3b\ssd`; the IQ2_XS / IQ3_XXS weights too, hard links for the
  shard names). The both-cards Q4_K_XL stays on D: and gets the SSD engram with `--ple`. Speed (tune, mean of code / chat):

  | | short context | MTP 2 | max context that fits |
  |---|---|---|---|
  | V100, UD-IQ2_XS (13.0 GB) | 68.0 (64k) | **77.4** (82.4 / 72.4) | **262k** Q4 KV, ub 64, mmproj on CPU: **71.5** |
  | A4500, UD-IQ3_XXS (17.2 GB) | **70.6** (64k) | 70.1 | **512k** Q4 KV, ub 64: **64.9** (262k: 67.3) |
  | both, UD-Q4_K_XL (24.7 GB) | **67.8** (128k) | 64.6 | 512k Q4 KV, ts 55/45: **61.7**; **1M** Q4 KV: 51.7 (both cards full) |

  Long context needs a small ubatch (the compute buffer is 4 GB at 1M with ub 512) and the vision projector on the CPU;
  without that 262k+ runs do not start or spill into shared memory (27-50 tok/s). MTP 3 is slower everywhere. Hard
  suite: reasoning off 84.5 / 85.3 / 88.9 (V100 / A4500 / both), **reasoning on (effort high, 5x budget) 98.2 / 95.2 /
  97.9**: the best scores on this repo, the V100 one at 70.7 tok/s with a 2-bit quant and 262k context. Reasoning off
  loses mainly on instructions (42-58).

  **Trying for 100+ tok/s (2026-12-04).** One chat stream stays at 75-83 tok/s on either card. A decode step is
  5,390 graph nodes, against roughly half that for Qwen3.6-35B-A3B (119 tok/s on the same V100). These come from the
  sparse-attention indexer, the gated residual branches and the engram. The GPU shows 97% busy while reading only about
  75 GB/s of weights, so time goes to thousands of tiny kernels, not to memory bandwidth. Speculation does not get past
  this, because checking k drafted tokens costs almost k times one token (the MoE reads different experts and the
  DeltaNet layers run in sequence).

  What was tried on the V100 (IQ2_XS) and the result:
  - [DFlash2 drafter](https://huggingface.co/foobarbif/Qwen4-35B-A3B-DFlash2-GGUF), n 2-5: 72-75 tok/s, code up to
    89, acceptance 42%.
  - Greedy (temp 0) with MTP 2/3 or DFlash2 n3/n5: code 74-83, prose 55-63.
  - top_k 256 for the indexer: 76.
  - `-t 8` / `-t 20`: 75 / 76.
  - `GGML_CUDA_GRAPH_OPT=1` and the graph chunk sizes: 73-74 (no change). CUDA graphs are on: disabling them gives 43.
  - Engram on the GPU instead of the CPU (both cards): 68.4 against 68.4, no change.
  - The A4500 with IQ2_XS: 70.5.
  - Upstream master has no newer Qwen4 change (4 commits since b12973).

  Over 100 tok/s needs more than one stream:
  - The V100 with `-np 2`: **~100 tok/s in total** (57 per stream).
  - `-np 8`: **116-155** (19-23 per stream).
  - Or one instance per card (V100 + A4500, about 77 + 70). This was not measured together.

  Prefill (llama-bench, 8k prompt) rises with the ubatch size:

  | ub | A4500 IQ3_XXS | V100 IQ2_XS |
  |---|---|---|
  | 512 | 2,466 | 2,076 |
  | 1024 | 3,007 | 2,474 |
  | 2048 | **3,322** | **2,634** |

  The 7k-prompt server number in the tune is lower (1,650-1,880), because the server also has the drafter and mmproj
  loaded.

  **Over 100 tok/s: the Strata engine.** [alesha-pro/Strata](https://github.com/alesha-pro/Strata) (`qwen4-opt`,
  Strata 0.2.25 + PR #7774, built from source, see `kernel\SOURCE.md`) runs Qwen4 at about twice llama.cpp's speed on
  each card. Setup:
  - The same unsloth UD-IQ3_XXS file, split to a 40-layer trunk and packed (`tools\prep-strata-qwen4.bat`).
  - Unsloth's MTP drafter as a Q4_0 runtime pack, `--spec 4`.
  - The engram table in RAM (`--ple-io ram`) and int8 KV.
  - A uniform expert profile filling the VRAM expert cache.

  Start it with `start-strata-qwen4.bat [a4500|v100] [port]`. Images work: Strata's own picture reader
  (`strata-vision.exe`, built for sm_70 + sm_86 by `tools\build-strata-vision.bat`, the unsloth `mmproj-F16.gguf`) runs
  on the **other** card (`"vision": {"cuda_device": N}`), so the engine keeps all of its VRAM for experts and decode
  speed is unchanged (A4500 code 161-164 tok/s with images on). A picture takes about 1.3 s (4.3 s the first time,
  while the reader warms up).
  Greedy bench (800 tokens, decode tok/s; prefill = a 15k-token prompt):

  | card, context | experts in VRAM | code | prose | prefill 15k |
  |---|---|---|---|---|
  | A4500, 64k | 10,024 / 10,240 | **158-172** | 141-146 | 1,736 t/s (`--prefill 8192`) |
  | A4500, **262k** | 8,137 | **140-163** | 128-135 | 1,718 t/s |
  | V100, 64k | 7,992 | **127-147** | 109-114 | **2,363** t/s (`--prefill 4096`) |
  | V100, **262k** | 6,106 | **118-134** | 106-112 | 2,342 t/s |

  Prefill on this machine:
  - `STRATA_PREFILL_CPU_SHARE=0` helps, because the 2.0 GHz Xeon is slower than the GPU.
  - Bigger chunks help: the A4500 at 15k reads 227 t/s with `--prefill 512`, 716 with 2048, 1,169 with 4096 and 1,764
    with 8192.
  - IQ3_XXS experts read prompts on the FP16 path (32 of 40 layers). alesha-pro's IQ4_XS gets 3,006 t/s at 8k on a
    3090, but at 20.5 GB it does not fit our cards whole.

  Hard suite, 262k, images on:

  | | coding | reasoning | ifeval | search | agent | vision | long ctx | overall |
  |---|---|---|---|---|---|---|---|---|
  | A4500, reasoning off | 93.8 | 100 | 50 | 100 | 100 | 75 | 100 | **88.4** |
  | A4500, reasoning on (5x budget) | 87.5 | 100 | 91.7 | 100 | 100 | **100** | 100 | **97.0** |
  | V100, reasoning off | 93.8 | 100 | 41.7 | 87.5 | 100 | 87.5 | 100 | **87.2** |
  | **V100 alone** (reader on the V100 too), reasoning off | 100 | 100 | 41.7 | 87.5 | 83.3 | 87.5 | 100 | **85.7** |

  llama.cpp on the A4500 scored 85.3 with reasoning off. Speed during the suites: 158.5-159.0 tok/s (A4500), 128.2
  (V100), 111.7 (V100 alone).

  **V100 alone, everything on one card** (`start-strata-qwen4.bat v100solo`, `configs/strata/qwen4-v100solo.json`):
  the engine and the picture reader share the 16 GB card, 262k context, int8 KV.
  - VRAM: 14.9 of 16.4 GB in use. The reader takes 1,362 MiB, the engine about 13.4 GB.
  - `--vram-reserve-mib 1400` keeps room for the reader. 4,541 experts fit in VRAM, against 6,106 without the reader.
  - Speed: code 119-124 tok/s, prose 107-109, 8k-prompt answer 97-130, 15k prefill 2,091 t/s.
  - The default reserve of 2,048 MiB left only 4,049 experts on the card: code 95-112 tok/s, prose 99-105.

  **All Strata setups for Qwen4 (2026-12-04)**. Images on in every row. Speed = greedy decode tok/s (code / prose, 800
  tokens). Prefill = a 15k-token prompt. Hard suite = 7 categories with vision, reasoning on at a 5x token budget.
  **Every setup now runs the official Strata 0.2.26 engine** (see the engine notes); rows marked "own build" were
  measured on our earlier build of the same code. The two engines give the same speed: A4500 Q4 512k code 129-146 vs
  129-155, prefill 2,554 vs 2,558; V100 Q4 512k code 101-125 vs 103-128.

  | model, quantization | cards | ctx | decode tok/s | prefill 15k | hard suite, reasoning on | hard suite, reasoning off | engine (code changed?) | config |
  |---|---|---|---|---|---|---|---|---|
  | **Qwen4, UD-Q4_K_XL (default)** | **A4500 (picture reader on the V100)** | **1M** | **118-150 / 122-128** | 2,453 t/s | **99.1** | **88.6** | official 0.2.26: no change | `qwen4-a4500-q4-1m.json` |
  | Qwen4, UD-Q4_K_XL | A4500 (picture reader on the V100) | 512k | 129-155 / 118-132 | 2,558 t/s | 96.4 | 86.2 | own build (sm_86): no code change | `qwen4-a4500-q4.json` |
  | Qwen4, UD-Q4_K_XL | V100 (picture reader on the A4500) | **1M** | 110-123 / 98-107 | 2,101 t/s | | | official 0.2.26: no change | `qwen4-v100-q4-1m.json` |
  | Qwen4, UD-Q4_K_XL | V100 (picture reader on the A4500) | 512k | 101-125 / 101-109 | 2,159 t/s | **99.1** (own build 96.1) | 82.4 (own build) | official 0.2.26: no change | `qwen4-v100-q4.json` |
  | Qwen4, UD-Q4_K_XL | V100 alone (picture reader on the V100) | 512k | 80-110 / 83-100 | 2,090 t/s | 94.6 | 87.5 | own build (sm_70, experimental Volta switch): no code change | `qwen4-v100solo-q4.json` |
  | Qwen4, UD-Q4_K_XL | both cards (layer split, picture reader on the A4500) | 1M | 122-135 / 107-113 | **2,823** t/s | 96.4 (first run 92.6) | 83.5 | own build (sm_70 + sm_86, experimental Volta switch): no code change | `qwen4-both-q4.json` |
  | Qwen4, UD-Q4_K_XL | both cards, **8 requests at once** | 128k each | **150-163 total** (21-23 each) | 2,456 t/s | | | own build: no code change | `qwen4-both-q4-parallel8.json` |
  | **Qwen4 Uncensored, AD-IQ4_XS** | A4500 (picture reader on the V100) | 512k | 130-155 / 119-133 | **2,663** t/s | **98.2** | 80.6 | own build (sm_86): no code change | `qwen4-uncensored-a4500.json` |
  | Qwen4, UD-IQ3_XXS | A4500 (picture reader on the V100) | 262k | 140-163 / 128-135 | 1,718 t/s | 97.0 | 88.4 | own build (sm_86): no code change | `qwen4-a4500.json` |
  | Qwen4, UD-IQ3_XXS | V100 (picture reader on the A4500) | 262k | 118-134 / 106-112 | 2,342 t/s | 91.4 | 87.2 | own build (sm_70, experimental Volta switch): no code change | `qwen4-v100.json` |
  | Qwen4, UD-IQ3_XXS | V100 alone (picture reader on the V100) | 262k | 119-124 / 107-109 | 2,091 t/s | 91.4 | 85.7 | own build (sm_70, experimental Volta switch): no code change | `qwen4-v100solo.json` |

  Notes:
  - **Engine.** The configs now point at the official [Strata v0.2.26](https://github.com/Niko1221/Strata/releases/tag/v0.2.26)
    package `strata-q4-lite-0.1.74-windows-x86_64-cuda-cuda12.tar.gz` (966,723,948 bytes, commit a4b1540cf8b0, CUDA
    12.9, built for sm_60 to sm_120 including the V100's sm_70 and the A4500's sm_86), unpacked unmodified into
    `kernel\strata-q4lite-0174`. Its `strata.exe` is the engine (`strata-q4-lite.exe` is a tool for `.strata` files)
    and its `strata-vision.exe` reads pictures. It is the official release of the same work we built earlier from
    alesha-pro/Strata `qwen4-opt` 3c7556d8 (0.2.25 + PR #7774 + the RTX 3090 speed work), whose V100 build needed the
    unsupported `-DSTRATA_EXPERIMENTAL_SM60=ON` switch. On the V100 the official engine scored 99.1 with reasoning on
    (own build 96.1) at the same speed. Neither engine's source is modified. The OpenAI server is the 0.2.25 one
    (`kernel\src-strata-q4	erminal`).
  - **Context past 262k.** The GGUF says the model was trained to 262,144 tokens and the engine warns above it
    (suggesting YaRN). Without YaRN, a needle (a passphrase at 30% depth) was found at 245k, 340k (prefill 2,008 t/s) and
    **736k tokens** (A4500 1M setup, prefill 1,574 t/s, 470 s).
  - **The Q4 rows reach 512k / 1M by streaming the KV cache** (`--kv-resident 32768`): 32k cells per attention layer
    stay in VRAM and the rest sits in pinned RAM, so the VRAM goes to experts. On the A4500 at 512k this raised the
    experts in VRAM from 3,629 to 6,394 and decode from 97-112 to 118-155 tok/s; at 1M 6,004 experts fit.
  - **Uncensored** is [AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF)
    `AD-IQ4_XS` (35.43 GB, SHA-256 0e8f3fdc... checked), split and packed like the others. Its own engram table is Q4_1,
    which the engine does not read; the uncensoring LoRA does not touch that table (it edits the expert down
    projections, attention / SSM outputs, `token_embd` and `blk.1.ple_value`), so unsloth's base table (IQ4_NL, shard 2
    of UD-IQ2_XS) is used. MTP drafter: unsloth's base one (81% of drafts accepted in the bench). It is its own model in
    the app (`qwen4-35b-a3b-uncensored`).
  - **Scores move by a few points between runs.** The suite samples at temperature 1.0, and each category has few
    items: one coding task is 6.25 points of coding, and one search question is 12.5 points of search. The both-cards
    reasoning-on suite gave 92.6, then 96.4 on a second run with nothing changed.
  - **Parallel requests** (`--batch 8 --batch-mtp`, 128k, 600-token answers, total tok/s for 1 / 4 / 8 requests):
    A4500 Q4_K_XL 94 / 103 / 102; both cards Q4_K_XL 98 / 118 / **163**; both cards IQ3_XXS 89 (8 requests). 300 tok/s
    is out of reach here: the 8 slots leave room for only about 4,000 experts in VRAM, so 15% of expert work falls to
    the 2.0 GHz Xeon (34 ms of each 65 ms batch step on the A4500). At 512k the 8 slots' caches do not fit. PR #7774
    (the Qwen4 support) reports 232-266 tok/s total for 8 requests on 3x V100, and 190.7 tok/s for one request on an
    RTX PRO 6000.
  - **In the app** every setup is a preset (`strata-*`, kernel type `strata-cfg`, the Strata presets first via
    `"strata_first"`), so **`strata-q4-a4500-1m` is Qwen4's default** and `strata-iq4xs-a4500-512k` Uncensored's. Each
    preset's name gives its context, tok/s, prefill and both suite scores.
- **MiniCPM5-15B-A2.5B** ([openbmb](https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B-GGUF), MoE 15B / 2.5B active, 160
  experts, text only, up to 512k context; official Q4_K_M 9.12 GB and Q8_0 15.97 GB plus the
  [DSpark drafter](https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B-DSpark-GGUF) 0.86 GB, SHA-256 checked), llama.cpp
  master `kernel\bin-dfl2`, sampling temp 1.0 / top-p 0.95 / min-p 0 (openbmb). KV is tiny (2 KV heads: 28 KiB/token
  f16), so 262k Q8 KV fits the V100. Speed (tune, mean of code / chat, sets `v100` / `a4500`):

  | | no drafter | DSpark 7 ahead | DSpark 4 ahead | DSpark 2 ahead |
  |---|---|---|---|---|
  | V100, Q4_K_M, 128k | 149.1 | 140.0 | 157.0 | **159.7** (174.8 / 144.6) |
  | A4500, Q4_K_M, 128k | 143.6 | 122.8 | **141.6** (165.3 / 117.8) | 135.5 |
  | A4500, Q8_0, 64k Q8 KV | 113.6 | | **118.9** (132.6 / 105.1) | |

  V100 Q4 at 262k Q8 KV: 155.7. A4500 Q4 at 512k Q8 KV fills the card (20.0 GB) and drops to 81.9. Hard suite (vision
  counted 0): reasoning off Q4 58.9 / Q8 64.1 (68.8 / 74.8 over the 6 text categories); reasoning on (5x budget) Q4
  69.5 / Q8 73.1 (81.1 / 85.3 text only). Tool calling is 100 in every run. With reasoning off it loses on instructions
  (50) and long context (50), and its math answers often end in LaTeX `\boxed{}` that the last-line grader rejects;
  reasoning on fixes those (reasoning 95, long context 100) but long thinking costs code answers (Q4 coding 38: no
  code in the reply). Q8 is clearly better at code than Q4 (81 vs 50 off). The fastest model here per token, not the
  most accurate.
- **Inkling-2-Mini Ora 2.4 / 2.6 bpw** ([oracomputing/Inkling-2-Mini-Ora-GGUF](https://huggingface.co/oracomputing/Inkling-2-Mini-Ora-GGUF),
  7.76 / 8.45 GB, SHA-256 checked), llama.cpp master `kernel\bin-dfl2`, 64k, f16 KV, b/ub 256, reasoning effort minimal,
  vision on (presets `v100-ora*` / `a4500-ora*`, sets `ora-v100` / `ora-a4500`). Speed (tune, code / chat):

  | | no drafter | DFlash 2, 7 ahead | DFlash 2, 5 ahead | DSpark (Ora's drafter), 2 ahead |
  |---|---|---|---|---|
  | V100, 2.6bpw | 48.9 | **73.5** (83.4 / 63.6) | 65.0 | 48.8 |
  | V100, 2.4bpw | 49.8 | 65.8 | 70.7 (80.4 / 61.0) | |
  | A4500, 2.6bpw | 56.8 | 64.3 | **65.5** (76.5 / 54.4) | 58.9 |
  | A4500, 2.4bpw | 57.6 | 60.3 | 62.7 | |

  The V100 beats the A4500 once the drafter is on (more memory bandwidth); both fit in 12-13 GB with vision. Hard suite
  on 2.6bpw: **V100 + DFlash 2 n7 91.4 at 80.5 tok/s** (coding 81, instructions 75), A4500 + DFlash 2 n5 86.6 at
  78.7 tok/s (coding 69, instructions 67, vision 88). The V100 run is the fastest Inkling setup here outside Maya, at
  less than half the file size of the Q3/Q4 files.
- **Inkling-2-Mini UD-Q3_K_XL on the V100, with and without DFlash 2** (unsloth's 13.63 GB file, SHA-256 checked). Without
  a drafter on `bin-inklings` (`v100-q3-*` presets, b/ub 128 or 64, Q8 KV): 39.3 tok/s at 32k and 64k, 38.9 at 128k (Q4
  KV), hard suite **89.3** at 64k (coding 63, vision 88). With the **DFlash 2 drafter** on llama.cpp master (ce94c097b, which
  has PR #33073 "DFlash2: support Inkling-2-Mini DFlash2"; built as `kernel\bin-dfl2` with CUDA 12.9 for sm_70 + sm_86;
  `--spec-type draft-dflash2`, `spec: dflash2` in the presets) and maternion's `Inkling-2-Mini-DFlash2-Draft-Q8_0.gguf`
  (538 MB): 7 ahead **50.1 tok/s** (code 55.5, chat 44.8, 42% accepted), 5 ahead 46.5, 3 ahead 48.8 (57% accepted); the
  same build without a drafter 35.2. 64k with 7 ahead: 49.7 tok/s, 15.9 GB of the V100, and hard suite **93.7** at 52.6
  tok/s (coding 81, instructions 92, vision 100). Start: `start.bat inkling-2-mini v100-q3-dfl2n7-64k-q8-min 8900`, next
  to Maya on the A4500.
- **Inkling kernel `bin-inklings`** (realugbun's `inkling2-speed` fork of llama.cpp: upstream `e50c254a` + fused CUDA
  kernels for Inkling 2's small op chains): every Inkling preset runs on it. Against `bin-inklingm` with the same files and
  settings: A4500 base 36.3 -> 58.1 tok/s, uncensored 37.5 -> 54.6, V100 IQ3_S 33.0 -> 48.3, 128k 36.9 -> 52.8; 7k prompts
  1.4-1.9x. Q4_K split 4/44 18.3 -> 34.3 (still below one card). Hard suite on the fork: base 90.8 (92.0 upstream),
  uncensored 91.7 (93.4): one or two tasks apart, inside the 89.9-94.9 spread of the Inkling runs.
- **Inkling-2-Mini** (Thinking Machines; new looped architecture: 24 layers of weights, the middle 12 run three times = 48
  layer passes per token, MoE 8 of 128 experts, local + global attention, vision). Kernel `bin-inklingm` = llama.cpp master
  `e50c254a` (2026-11-21, Inkling-2-Mini merged in #32694 + #32704) with ggml-org's `IQ4_NL` (17.6 GB, merged layout): 36-38
  tok/s on **one A4500**. First run (2026-11-21 night): unsloth's `UD-Q4_K_M` on `bin-inkling` (master `91979450` + the then
  unmerged PR #32695, whose GGUF layout master does not load) made 29.7; its results are kept as `*-unsloth-pr32695`.
  Over both cards it stays slow on either kernel (4.7-9.4 tok/s): each looped layer's weights sit on the card of its first
  pass and the later passes hop cards (~400 graph splits per token); `-sm row` / `-sm tensor` are not supported for it. Its
  compute buffer grows with context x ubatch (3.3 GB at 32k x 512), and the IQ4_NL fills the A4500 at 32k f16 / ub 256
  (20.2 GB, 30.7 tok/s), so 32k runs with q8 KV, 64k with ub 128 + q8 KV, 128k with ub 64 + q4 KV (slower prompts, ~295
  t/s). The chat template ignores `enable_thinking` and defaults to reasoning effort 0.9 (high); the `-min` configs set
  `reasoning_effort: minimal` as the server default (`--chat-template-kwargs`; `Start-Srv` now quotes arguments so JSON
  values survive). DSpark (unsloth's drafter) did not load (vocabulary padding; DSpark for Inkling is PR #32218, open).
  unsloth UD-Q4_K_M, first run: hard suite 89.9 (effort minimal) / 83.0 (effort high: coding 56, search 63, a coding task
  took 48 min).
  IQ4_NL on `bin-inklingm`: hard suite **92.0** on `32k` (effort minimal; instructions 92, the best on the board, coding 81).
- **Inkling-2-Mini Uncensored** (AtomicChat: rank-1 LoRA removing each layer's refusal direction, baked into their AD-Q4_K
  16.5 GB; their numbers: 0 refusals on the harmful test sets, XSTest over-refusal 0, MMLU 79.15 vs 80.65). Merged layout,
  kernel `bin-inklingm`, A4500 only: 37.5 tok/s at 32k f16 (fits at 19.8 GB), 128k q4 36.9. Hard suite **93.4** on `32k`
  (effort minimal; coding 88, vision 100), the top of the board without reasoning on; one run each, so the 1.4 points over
  the base model are within run-to-run noise (temperature 0, but a few tasks flip).
  **V100 only**: AtomicChat's AD-IQ3_S (13.3 GB) on the Tesla V100 alone, 33.0 tok/s at 32k (q8 KV, ub 128), 32.8 at 128k
  (q4 KV, ub 32); 32k with f16 KV / ub 256 runs out of memory on the image test. New config field `gpu` ("V100"/"A4500"):
  llama-server sees only that card (`CUDA_VISIBLE_DEVICES`), so the other card stays empty, and `start.bat <model> <preset>
  <port>` leaves servers on other ports running. Both at once, tested: `start.bat inkling-2-mini` (A4500, port 8899) at
  37.4 tok/s and `start.bat inkling-2-mini-uncensored v100 8900` (V100) at 32.6 tok/s, answering at the same time. (The GUI
  runs one server at a time; there the v100 presets use `-sm none -mg 1` with both cards visible.)
  Hard suite on `v100` (IQ3_S, V100 alone): **94.9** (instructions 100, vision 100, coding 81) - above the Q4_K on the A4500
  (93.4), so the difference between these runs is noise, not the quant. Q4_K split with most layers on the V100 (`-ts`
  over the 48 looped slots): 4/44 18.3 tok/s (A4500 4.9 GB, V100 15.7 GB), 5/43 14.9, 6/42 12.7, 8/40 9.8; 2/46 and 3/45
  run the V100 out of memory. Half the speed of one card at best, so the one-card presets stay.
- **Inkling-2-Mini abliterated** (orcarouter: refusal direction removed; their numbers: harmful-prompt refusals 11.9%
  against 82.5% for the base). Gated repo (accept the terms on Hugging Face first). Two mixed-precision imatrix builds,
  Mix-16G (15.7 GB) and Mix-12G (11.6 GB), checksums verified; vision from unsloth's base `mmproj-BF16`. **Maya cannot run
  it**: the files use llama.cpp's merged `inkling2_loop` layout and Q6_K / Q5_K / IQ4_NL / IQ4_XS tensors, while Maya's
  engine reads only unsloth's `inkling2` layout with Q8_0 / NVFP4 / BF16 experts ("no key inkling2.block_count"), so it
  runs on `bin-inklings`. A4500 alone (Mix-16G) **61.5** tok/s at 32k, 59.5 at 64k, 59.1 at 128k; **V100 alone** (Mix-12G)
  **53.9** at 32k, 53.8 at 64k, 53.3 at 128k (Mix-16G does not fit the V100); both cards, layers 4 / 44: 36.3 (auto split
  at 128k and 262k run out of memory: the compute buffer, 17.6 / 25.4 GB, sits on the A4500). Hard suite (reasoning effort
  minimal): A4500 **90.2** (instructions 92, long context 100, coding 69), V100 87.8, both cards 89.9. Faster than
  the Uncensored AD-Q4_K (54.6) on the same card.
- **WeMM-Ecom-35B-A3B** (Tencent WeChat Vision: Qwen3.5-35B-A3B post-trained for e-commerce image understanding -
  product attributes, moderation, OCR, retrieval, grounding - with hybrid thinking, 262k context). bartowski's imatrix
  `Q5_K_M` (27.0 GB) + `mmproj-f16`, checksums verified. The release has no MTP head, so no drafting. Every config passes
  (image, 7k prompt), A4500 + V100 layer split: 32k **89.6** tok/s, 128k **89.2**, 262k 86.4 (f16 cache; q8_0 78.3),
  prompts ~1,000 tok/s. Hard suite at 128k: **87.2** with reasoning off (reasoning 100, search 100, agent 100, long
  context 100, instructions 42) and **90.8** with reasoning on (instructions 67).
- **Phai-A1-35B-1M** (PhaiModelLab: Qwen3.6-35B-A3B with SFT and GRPO reinforcement learning in 4,000 code / tool
  sandboxes, trained on Huawei Ascend NPUs, YaRN x4 for a 1M context; MTP head and vision). mradermacher's imatrix
  `i1-Q5_K_M` of prithivMLmods' MTP repack (25.3 GB) + `mmproj-f16`, checksums verified. Every config passes (image, 7k
  prompt), A4500 + V100 layer split: 32k 50/50 MTP3 **93.7** tok/s (110 code / 77 prose), no draft 91.4, MTP2 91.2;
  128k 60/40 MTP3 **86.1**; 262k 82.0 (f16 cache) / 83.8 (q8_0). About 10% slower than Surogate on the same base and
  size. Hard suite at 128k: **82.0** with reasoning off (agent 100, long context 100, vision 88, instructions 42) and
  **91.4** with reasoning on (third on the reasoning-on board, +9.4); Surogate scores 88.1 / 94.3.
- **Surogate3.7-35B-A3B** (surogate: Qwen3.5-35B-A3B-Base with agentic post-training, MTP head, vision; their numbers
  SWE-bench Verified 78.0, IFEval 94.1, GPQA 91.4). No GGUF was published, so it was converted here from the BF16
  weights (13 shards, sha256-checked; `kernel/src` `convert_hf_to_gguf.py`, MTP kept as `nextn`, the vision projector with
  `--mmproj`) and quantized to **Q5_K_M** (25.3 GB, no imatrix; `llama-quantize` is now built in `kernel/bin`). Same
  architecture and settings as Qwen3.6-35B-A3B: 98.6 tok/s at 32k (60/40, MTP 3), 94.9 at 128k, 90.6 at 262k q8; MTP
  accepts 59-75%. Hard suite **88.1** on `128k` with thinking off (coding 100, agent 100, long context 100, instructions
  42); with reasoning on (`eval_thinking`, 5x tokens) **94.3** (instructions 92, vision 100, coding 81). Both runs in
  `results/hard/`. The GGUF and mmproj are uploaded to
  [abdelhayali91/Surogate3.7-35B-A3B-GGUF](https://huggingface.co/abdelhayali91/Surogate3.7-35B-A3B-GGUF), where the GUI's
  Download fetches them.
- **Kintsugi-27B** (CaryPalmer / professorpalmer: Qwen3.8-27B at 2.47 bits per weight, 10.5 GB, Escha W2 / EXL3 trellis
  weights; only its own engine loads it: kernel `bin-kintsugi`, their llama.cpp fork built from the release source for
  sm_86, see `kernel/SOURCE.md`). RTX A4500 only (no V100 kernels). Engine switches from their `start-server.ps1` as the
  config's `env` (new: per-model environment variables in configs, tools and the GUI), their fixed chat template
  (new config field `chat_template`), and Qwen3.8-27B's own vision projector (the Kintsugi repo has none). On 20 GB the
  whole K/V cache fits in VRAM up to 262k (q4 KV), so their RAM-tiered cache is not needed: 91-92 tok/s at 32k, 128k and
  262k with MTP 3 + lookup or the DFlash2 drafter (the same here), 1,400-1,450 t/s on the 7k prompt. Drafting matters: a
  600-token code answer without it 31 tok/s, with it 91. Hard suite **76.1** on `128k` (coding 88, reasoning 95, vision
  88, search 88, but instructions 42 and long context 50, like the Qwen3.8-27B Q5 runs).
- **Qwen2.5-Coder-32B PCB GRPO** (Simonssb: LoRA r=32, QLoRA SFT + GRPO on 254 KiCad boards; from a netlist/footprint
  summary it writes `groups.json` + `routing_strategy.json` for drandyhaas/KiCadRoutingTools). The HF repo only has the PEFT
  adapter, so it was converted here (llama.cpp `convert_lora_to_gguf.py --outtype f16`, 537 MB, in the repo release
  `lora-qwen2.5-coder-32b-pcb`) and runs with `--lora` on Qwen's official Q4_K_M (it was trained on a 4-bit base). Dense
  32B, no MTP: 20.9 tok/s, all splits within 0.2. Speculative decoding with Qwen2.5-Coder-0.5B as draft (new `spec: draft`)
  helps code (27.9 at 8 tokens, 30.6 at 16) but halves chat (8.6-12.7; only 14-26% accepted with p-min 0, 73-88% with
  p-min 0.6-0.8 but still slower), so the default runs without it; n-gram lookup (new `spec: ngram`) changes nothing.
  Native context 32k; f16 KV does not fit 64k, 64k q8 (20.4) and 128k q4 (20.4) run with YaRN.
  Hard suite 48.5 on `32k` (text 6 average 56.5): the PCB training shows - it answers reasoning questions with a bare
  number at once, no working (60), and does not finish the agent tasks with tool calls (50). Not a general model; use it
  for its KiCad planning prompts.
- **Qwen3.8-27B pi-adapted** (harness-hub: a LoRA adapter, RL-trained with GRPO, that tunes Qwen3.8-27B for the pi
  coding agent; their numbers on BF16, thinking off: Terminal-Bench 2.1 39.5 -> 55.8, SWE-bench Pro hard-51 29.4 -> 62.7).
  Their 319 MB `Qwen3.8-27B-pi-lora-F16.gguf` is loaded with `--lora` (new `"lora"` field in the model config) on the
  2026-11-12 UD-Q5_K_XL base (hardlinked, no second copy; the authors suggest a Q8_0 base). The LoRA costs ~15% speed
  against the plain Q5 (128k 40.3 vs 47.2, MTP 4 32k 43.6 vs 48.9); MTP still 1.9x (23.0 without), 67-77% accepted, so
  the untouched MTP head still matches. All 7 configs pass, including 262k with q4 KV (40.4).
  Hard suite 81.2 on `128k` (coding 81, instructions 50, long context 50), the same as its base (80.4): their gains are
  for agent work inside the pi harness (100-step tasks), which this suite does not test.
- **Qwen3.8-27B UD-Q4_K_M** (same repo, 16.6 GB; hard suite 90.8 on `128k`, the top of the leaderboard, with instruction following at 42, the lowest of the top models): about 13% faster than Q5 (53.5 vs 47.2 at 128k). 262k q8 fits at 60/40
  (51.7). Its 128k run with the 45/55 split crashed the CUDA process (the V100 was full); the 60/40 split works.
  GPU log (1 s) for the Q5 tune: V100 peaks 265 W over its 230 W limit at 84 C; A4500 167 W / 66 C. No crash.
- **Apex-35B-V1.0** (Apex Intelligence fine-tune of Qwen3.6-35B-A3B for coding, tools and agent work; their GGUF Q4_K_M
  21.7 GB, MoE, text only - the GGUF repo has no vision projector; main kernel): no draft is fastest, ~100 tok/s on the
  60/40 split at every context (32k 99.3, 128k 100.4, 262k f16 100.6; auto split 93-96, 50/50 95.5). The GGUF keeps the MTP
  head: MTP 3 gives 110.8 on code but 74.3 on chat (60% accepted), MTP 2 85.8 mean, so MTP is only the `code` preset.
  Hard suite 60.4 on `262k` (70.4 over the 6 text categories), far below its base Qwen3.6-35B-A3B (88.4): real misses
  (code missing `import re` / `import heapq`, wrong arithmetic, wrong word counts, failed search lookups). With reasoning on
  (`eval_thinking`, 5x tokens) 67.4: reasoning 95, instructions 58, search 88, but coding 31 (it reasons until the token
  budget runs out and never writes the function). Both runs in `results/hard/`.
- **Qwen3.8-40B Ultimate Heretic Turbo-Brilliance** (DavidAU: Qwen3.8-27B heretic fine-tune expanded to 40B and trained
  again; `MTP-Q4_K_M` 24.2 GB, dense, MTP built in, vision; main kernel): MTP gives 1.65x (MTP 2 35.6, 3 35.3, 4 34.9 tok/s
  vs 21.5 without, 58-74% accepted). Splits within 0.3 tok/s (auto, 50/50, 55/45, 60/40). Its KV is large (128k f16 needs
  ~14 GB), so 64k f16 is the default; 128k runs with q4 KV (34.5) or q8 KV at 60/40 (32.3, A4500 full at 20.2 GB);
  128k q8 at 55/45 crashed on the image test; 262k does not fit even with q4. Hard suite 93.1 on `64k` with reasoning
  on (see the leaderboard note); misses: 3 coding (2 type bugs, roman numerals), 2 instruction tasks, 1 chart value. No crash.
- **Muse Glimmer 30B** (Meta, unsloth UD-Q5_K_XL 21.8 GB, dense, vision; runs on the main kernel): 52 layers, 39 of them
  sliding (2048) and only 2 KV heads, so 128k f16 KV is cheap. Meta's DFlash drafter (`dflash-kquant.gguf`, 1.63 GB, block
  16) gives 1.5x: no draft 26.6, DFlash 7 31.0, 10 40.1, 12 41.3, 15 40.9 at 32k (15-23% accepted), 128k 40.6; q8 KV is
  slower (35.2); auto split beats 50/50 (36.5) and 60/40 (36.8). DFlash costs prompt speed (7k prompt 800 vs 1165 t/s).
  It always reasons first (`reasoning_strength` low..xhigh, default high; `enable_thinking=false` has no effect), so the
  tune image test now allows 1500 tokens (200 was used up by its reasoning; vision itself works).
  Hard suite: the PC went down twice at the same point (the `search` category, ~5 min in, `128k` preset): first a
  bugcheck 0x133 (DPC watchdog, corrected PCIe errors on the A4500's root port), then a freeze. Before that it had coding
  87.5, reasoning 100, instruction following 91.7. Not rerun; every other model passes the suite.
- **Huihui Gemma-4-26B-A4B-it QAT abliterated** (Q4_K, 16.8 GB, separate MTP drafter `mtp-ggml-model-bf16.gguf`,
  arch `gemma4-assistant`; runs on the main kernel): ~4B active, fastest prompt processing here (1700-1900 t/s). The MTP
  drafter barely pays off (no draft 86-89, MTP 1 84.2, MTP 2 86.8, MTP 4 82.6, MTP 6 74.4 at 32k): MTP 2 helps code
  (95-97) but costs chat (76-82 vs 86-89), so the default is no draft and `code` uses MTP 2. Most layers use sliding
  windows, so 262k f16 KV with vision costs nothing (87.5 vs 86.1 at 32k, 14.4 + 12.2 GB); q8 KV is slower (69.9).
  Hard suite on `262k`: **90.5**, the top score here (instruction following 83, tied best; vision 75).
- **MiniCPM-V 4.7**: MoE with ~3B active, so the DSpark draft is a loss here (n8 66.0, n15 54.2 vs 91.6 without, 18-32%
  accepted). 40/60 split and 262k f16 KV do not fit.
- **Kimi-Linear**: 20 linear-attention (KDA) + 7 MLA layers, so 512k context costs little. 1M does not fit (needs a 4.6 GB
  more buffer on the A4500); q8_0 KV is impossible (V head dim 72), and mixed K/V types are not supported for this model.
- **Nanbeige4.3-33B**: dense Llama (runs on the main kernel). ~23 tok/s whatever the split (50/50 23.8, auto 23.5,
  60/40 23.0). Every one of its 52 layers keeps a full KV cache (~210 KB/token f16), so context is the limit: 64k needs q8
  KV, 128k q4, 262k does not fit; with a 50/50 split the 64k/128k configs crash on the 7k prompt (V100 full).
  Hard suite: only the coding category was run (stopped on request): **81.2** on `64k` (Ripple 75, the top models 94).
- **Ripple-65B Preview**: 65B dense, so every token reads all 28 GB: ~15 tok/s whatever the split (auto 15.0, 50/50 15.2,
  60/40 14.5). Only 16 of 80 layers keep a full KV cache (the rest slide over 1024 tokens), so 262k fits with q4 KV at the
  same speed. New `ricursive` architecture: it runs on `kernel\bin-ripple`, the tested source plus AtomicChat's port
  (`kernel/patches/0002-ricursive-port-applied.patch`), built with `tools\build-kernel.bat <cuda> ripple`.

### Qwen3.8-27B presets in detail

| preset | config | ctx | KV | split A4500/V100 | tok/s (code / chat) | 7k prompt |
|---|---|---|---|---|---|---|
| **128k** (default) | `l60-mtp3-128k` | 128k | f16 | 60/40 | **48.3** (54.2 / 42.3) | 917 t/s |
| fast | `layer-auto-mtp3-32k` | 32k | f16 | auto | **50.2** (55.9 / 44.4) | 952 t/s |
| 262k | `l65-mtp3-262k-q4-ub256` | 262k | q4_0 | 65/35 | **46.0** (51.8 / 40.2) | 846 t/s |

All three use `-sm layer`, MTP 3 (built-in draft head), `-b 2048 -ub 512` (262k: ub 256), flash attention, vision on.

## Qwen3.8-27B results

Model: `unsloth/Qwen3.8-27B-GGUF` UD-Q5_K_XL (20.9 GB) + mmproj-F16. Speed = mean of a code and a chat reply
(300 tokens, temperature 0, thinking off). Every config must also read the test image and answer a ~7k-token prompt.
Power limits during these runs: V100 300 W, A4500 170-200 W.

### Hard suite (same tasks and scoring as the V100-only setup)

| setup | overall | coding | reasoning | ifeval | search | agent | vision | longctx | gen tok/s | prompt tok/s |
|---|---|---|---|---|---|---|---|---|---|---|
| **this: Q5_K_XL, A4500 + V100, 128k** | **82.6** | 87.5 | 95.0 | 58.3 | 100 | 100 | 87.5 | 50 | 51.3 | 884 |
| ref: unsloth UD-IQ3_S, V100 only, 32k | 88.4 | 93.8 | 100 | 50.0 | 100 | 100 | 75.0 | 100 | 52.1 | 460 |
| ref: ByteShape IQ4_XS, V100 only, 32k | 84.2 | 93.8 | 100 | 58.3 | 100 | 100 | 87.5 | 50 | 53.7 | 531 |

The suite is small: longctx is 2 questions (one miss = -7 overall), coding 16 tasks. The gap to IQ3_S is one long-context
question (Teo's daughter's birth year) plus two coding tasks, so quality is about the same; the bigger quant did not buy points
here. What two GPUs do buy: the same generation speed with a 5-6 GB larger quant, 4-8x the context (128k-262k vs 32k),
and ~1.9x faster prompt processing.

### Launch-config tuning (`results/tune-qwen3.8-27b.jsonl`, `python tools/report.py`)

| what | result |
|---|---|
| split ratio (32k, MTP 3) | auto 50.2, 45/55 49.7, 60/40 49.2, 50/50 49.1, 40/60 47.0 tok/s: flat within ~1 tok/s |
| speculative decoding | none 26.7, MTP 2 45.9, **MTP 3 49.7**, MTP 4 49.1 (code 59.6, chat 38.6), DFlash2 n4 46.7, n6 47.9 |
| DFlash draft on the A4500 | does not start (draft shares `output.weight`, which lives on the V100) |
| KV cache (32k) | f16 49.7, q8_0 47.5 |
| ubatch (b 2048) | ub 256 49.2 / 800 t/s prefill, **ub 512** 49.7 / 896, ub 1024 48.9 / 904 |
| b = ub = 256 (no pipelined prefill) | 34.7 tok/s, 405 t/s prefill (measured with both cards capped at 100 W) |
| 128k | 45/55: V100 out of memory; **60/40 f16 48.3**, 60/40 q8 47.3 |
| 262k | q8 does not fit (or crashes on the image); **q4 60/40 47.0** (V100 at 16.1 GB, too tight), **q4 65/35 ub 256 46.0** |
| `-sm row` | does not start in this build ("CUDA0 does not support split buffers") |
| `-sm tensor` | ~55 tok/s on code, then **cut the power** of the PC (both GPUs at full load together). Do not use. |

## Power notes (read this before you try heavy configs)

- With the original **500 W PSU** the PC shut off hard (Kernel-Power 41, no BSOD) four times: three times in pipelined prefill
  (`-b 2048 -ub 512`, both GPUs computing at once) and once even with b = ub. Cause: the PSU, not PCIe bandwidth
  (layer split moves ~40 MB per ubatch).
- After the PSU was replaced, all layer-split configs pass at full power limits. `-sm tensor` still cut the power, because
  it runs both cards at full load for every token.
- On a weak PSU: set `"b"` equal to `"ub"` in a config (the cards take turns), lower the power limits, and avoid tensor split.

## Layout

```
START-GUI.bat           the GUI (gui/launcher.py + ui.html, from V100-LLM, adapted to two GPUs) on :7860
catalog.json            what the GUI shows: generated by tools\make-catalog.ps1 (do not edit by hand)
start.bat               start a preset:  start.bat <model> [preset]
presets.json            tested presets per model
configs/<model>.json    model files, sampling, every launch config and named sets
tools/tune.ps1          run configs: tools\tune.ps1 <model> [names] | -Set <set>   -> results/tune-<model>.jsonl/.log
tools/eval.ps1          hard suite:  tools\eval.ps1 <model> <config>               -> results/hard/
tools/report.py         markdown tables from the results
tools/fill-hashes.py    sizes + sha256 of model files from Hugging Face -> configs/files.json (GUI downloads)
tools/make-catalog.ps1  configs + presets + results -> catalog.json (same launch args as start.bat)
tools/build-kernel.bat  build llama.cpp (CUDA 12.9, sm_70 + sm_86) into kernel/bin; [cuda] <x>: kernel/src-x -> bin-x
kernel/                 SOURCE.md + patches (source and binaries are not in git); bin-ripple = + Ripple port
models/<model>/         GGUF files (not in git)
```

Kernel: llama.cpp `f336359` + V100 MMVQ tuning (`kernel/patches/0001-*.patch`), built with CUDA 12.9 (CUDA 13 dropped Volta).
Prebuilt Windows binaries: GitHub release `kernel-da8fd08` (unzip into `kernel\bin`). See `kernel/SOURCE.md`.

## Add a model

1. Put the GGUF (+ mmproj / draft) in `models/<id>/`.
2. Write `configs/<id>.json` (copy `qwen3.8-27b.json`: `gguf`, `mmproj`, `sampling`, `configs`, `sets`).
3. `tools\tune.ps1 <id> -Set <set>`, then `tools\eval.ps1 <id> <best config>`.
4. Add presets to `presets.json` and a section here.
5. `python tools\fill-hashes.py <id>` and `tools\make-catalog.ps1`: the model shows up in the GUI.

The GUI runs one model at a time and kills any other `llama-server` when it loads one, so don't use it while `tune.ps1` or
`eval.ps1` is running.
