# Muse Glimmer 1.5 30B Q8_0 on both cards: a two-card engine with our V100 kernels (2026-12-24)

File: Unsloth `Muse-Glimmer-1.5-30B-Q8_0.gguf` (27.6 GiB: 52 layers of 0.479 GiB, token table 1.33 GiB, output 1.33 GiB),
drafter: Meta's `dflash-...-INT4-Q4_K.gguf`. Cards: Tesla V100 16 GB + RTX A4500 20 GB (held at 170 W).
Before today Q8 ran only on our llama.cpp build with margin 3 (`../muse-glimmer15-q8-20261223`).

## What limits Q8

Every round reads all the weights once: 28 GiB over two cards. The A4500 half (32 layers + output, 16.7 GiB) takes about
45 ms whatever the engine; the V100 half is where the engines differ. One Q8 layer on the V100, 16 positions
(`volta_tc_test` on the tensors of layer 0): our FP16 tensor-core kernels 0.76 ms for its nine matrices (600-757 GB/s),
the INT8 path without tensor cores 3.1 ms. In a full run the official Strata 0.2.41 Volta path comes to about 1.8 ms a layer.

## Speed by conversation length

Same code task after engine source code of the given length, 300 tokens, temperature 0, effort low
(`ctxspeed_live.py` in `../a4500-long-conversation-20261224`; files `q8-*.progress.txt`).

| Conversation | llama.cpp, margin 3, 224K (the preset before) | Strata 0.2.41 official, exact, 300K | Our two-card engine, exact, 300K | Our two-card engine, margin 3, 300K |
|---|---|---|---|---|
| 1.2K | 60.3 tok/s, 93.5 ms a round | 43.1 tok/s, 85.0 ms | 57.1 tok/s, 72.0 ms | 74.3 tok/s, 74.8 ms |
| 18.6K | 59.9 tok/s, 90.7 ms | 36.4 tok/s, 80.8 ms | 55.4 tok/s, 69.5 ms | 79.8 tok/s, 80.0 ms |
| 72K | 37.3 tok/s, 97.7 ms | 35.5 tok/s, 87.9 ms | 49.1 tok/s, 77.3 ms | 60.0 tok/s, 83.4 ms |
| 141K | 59.2 tok/s, 107.5 ms | - | - | 69.1 tok/s, 90.4 ms |
| 200K | 63.2 tok/s, 115.4 ms | - | - | 43.7 tok/s, 116.3 ms |

Reading the new part of the prompt, tok/s at 18.6K / 72K / 141K / 200K: llama.cpp 1,134 / 988 / 783 / 643; Strata official
944 / 786; ours 912 / 762 (exact) and 910 / 756 / 589 / 476 (margin 3).

- A round is 15-20% shorter than with llama.cpp up to about 140K and the same at 200K.
- One 300-token answer is a noisy measure of tok/s (the tokens kept per round change with the text: 3.7 to 7.3 here);
  the round time is the steadier column.
- Reading is 20-25% slower than with llama.cpp at every length.
- The automatic split of the engine ran out of memory; `--split-layer 20` (20 layers and the drafter on the V100, 32 layers
  and the output on the A4500) is the largest V100 share that fits at 300K: V100 14.7 GiB, A4500 18.9 GiB after loading.

## Setup of the two-card engine

`kernel/build-strata-0238-both.bat`: the Strata 0.2.38 Muse engine with our V100 work
(`kernel/patches/strata-0238-glimmer-volta-tc-margin-vision-adapt-rewind.patch`) built for sm_70 and sm_86, so the layers
on the V100 run on its FP16 tensor cores (weights and attention) and the layers on the A4500 on the engine's own paths.
Config: `--gpus 2 --split-layer 20 --kv q4_1 --ctx 307200 --host-selector 0 --prefill-chunk 2048`, the V100 as the first
card, `GLIMMER_REWIND=3072`, `--vision-mode cpu`. Launcher kernel `strata-glimmer-0238-both`, presets
`glimmer15-q8-both-strata0238tc-exact-300k` and `...-margin3-300k`.

## Pictures

Both cards are full (about 1 GiB free on each), and the picture reader takes about 7.7 GB when it runs on a card, so with
Q8 it runs on the CPU. This engine is built on Strata 0.2.38, whose CPU reader is the slow one: a picture took 5 to 10
minutes in the accuracy test. The llama.cpp preset reads a picture on the CPU in about 30 s, the 4-bit preset on the V100
in about 2 s. For pictures use one of those.

## Accuracy test (thinking on, xhigh, temperature 0, EVAL_TOKEN_SCALE=50, no answer cut off)

| Setup | Right | tok/s per question | tok/s over all tokens |
|---|---|---|---|
| Our two-card engine, exact, 300K (`hard-muse15-q8-both-0238b2-exact-300k.log`) | **72 of 72 = 100** | 68.3 | 78.4 |
| llama.cpp, margin 3, 224K (`../muse-glimmer15-q8-20261223`) | 71 of 72 = 99.1 | 77.4 | 87.3 |
| Our two-card engine, margin 3, 300K: stopped by the owner after 7 questions | 6 of 7 | 79.1 over those 7 (exact on the same 7: 65.0) | - |

Per section, tok/s per question, ours exact / llama.cpp margin 3: coding 68.6 / 73.0, reasoning 70.0 / 83.5, instructions
69.5 / 78.1, search 65.2 / 67.3, agent 34.5 / 63.4, pictures 81.8 / 85.7 (writing speed; reading each picture took 5 to 12
minutes here, the section 2,702 s against 523 s), long text 103.0 / 96.0. The speed of every question is in
`speed-per-question.png`.

- Without margin the new engine is about 12% slower per question than the old preset with margin, and exact.
- The agent section is the weak spot (35 against 63 tok/s): many short turns, where the slower reading counts.
- The margin run's miss was coding `bigmul`: `res[i + j]` where `res[i + j + 1]` is needed in the multiply loop. Asked again
  without margin on the same engine it was right (2,903 tokens, 71.4 tok/s; `retry-bigmul/`), and right in the full exact run.
- A first start of the margin run failed because the script waited 5 minutes for a model that takes 6 to load from the disk
  (`failed-start/`); the script now waits up to 20 minutes.

## Files

`strata_try.py` (starts a Strata setup from a Launcher run file with changed switches and measures it), `launcher_load.py`,
`q8-llama-margin3.progress.txt`, `q8-strata-auto.*` (the automatic split: out of memory), `q8-strata-s20.*` (official 0.2.41),
`q8-ours-s20.*`, `q8-ours-s20-m3.*`, `strata-hard.sh` + `strata-hard-q8-both-*.json`, `hard/`, `hard-*.log`, `hard-*.live.txt`,
`before-after-20261224.png`, `speed-per-question.png`.
