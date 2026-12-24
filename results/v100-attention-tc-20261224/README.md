# V100 engine: attention on the tensor cores (writing and reading), 2026-12-24

Card: Tesla V100 SXM2 16 GB alone. Model: Muse Glimmer 1.5 30B GSQ-RCO IQ3_XXS (3-bit) + DFlash-2 Q4_K drafter, context 512K.
Engine: strata-glimmer 0.1.90 (Strata v0.2.38) with our V100 changes, patch `kernel/patches/strata-0238-glimmer-volta-tc-margin-vision.patch`,
new file `glimmer_volta_attn.cuh`.

## What changed

The weights already ran on the V100's FP16 tensor cores (our kernel of 12-22). Attention did not: while writing, every layer compared the
16 positions of a round with all earlier positions in plain FP32 code, about 20 instructions per (position, head, earlier position).
Its time grows with the conversation: 11 ms per global layer at 100,000 tokens, and the model has 13 global layers (plus 39 layers with a
2,048-token window). In a long conversation that was most of the time of a round. Reading a prompt went through cuBLAS and also slowed
down with length.

The new kernel does both products of attention on the tensor cores (scores = queries x keys, output = weights x values), for

- the 1 to 16 positions of a writing round,
- wide checks of copied text (17 to 64 positions),
- prompt chunks while reading (any length; 2,048 here).

One thread block takes one key/value head, one part of the earlier positions and 16 positions; the 4-bit key/value cache is unpacked
once per tile for all 16. Things that mattered on this card: each warp computes two positions so an operand read from shared memory
serves two multiplies; the shared-memory layout has no bank conflicts (the plain layout made the reads 2 to 4 times slower); the next
tile's cache words are fetched before the current tile's multiplies. `GLIMMER_VOLTA_TC_ATTN=0` switches back to the old kernels,
`=2` runs both and prints the difference.

## Same results

`GLIMMER_VOLTA_TC_ATTN=2 GLIMMER_PROFILE_OPS=1` in the real engine (a 15,420-token prompt read, then code written): 9,761 layer calls
compared with the FP32 kernels (`tc-check-summary.txt`).

| Kind of call | Calls compared | Relative difference (rms), median | Worst |
|---|---|---|---|
| Writing rounds, window layers | 6,318 | 0.012% | 0.026% |
| Writing rounds, global layers | 2,106 | 0.028% | 0.081% |
| Wide checks (32 to 64 positions) | 520 | 0.013% | 0.027% |
| Prompt chunks, window layers | 624 | 0.013% | 0.024% |
| Prompt chunks, global layers | 193 | 0.020% | 0.034% |

## Hard suite on the new engine (V100, 512K, thinking on, effort xhigh, temperature 0, pictures on the A4500)

| Mode | Engine | Score | Right | tok/s over all tokens | Mean tok/s per question |
|---|---|---|---|---|---|
| Exact | 12-23 (before) | 100 | 72/72 | 74.2 | 60.4 |
| **Exact** | **12-24 (attention on tensor cores)** | **100** | **72/72** | **89.6** | **73.3** |
| Margin 3 | 12-23 (before) | 100 | 72/72 | 93.7 | 79.2 |
| **Margin 3** | **12-24** | **99.1** | **71/72** | **110.6** | **92.1** |

| Section, mean tok/s per question | Coding | Reasoning | Instructions | Search | Agent | Vision | Long context |
|---|---|---|---|---|---|---|---|
| Exact, before | 61 | 67 | 63 | 52 | 27 | 74 | 51 |
| Exact, after | 74 | 77 | 75 | 65 | 40 | 89 | 91 |
| Margin 3, before | 76 | 90 | 84 | 61 | 37 | 104 | 66 |
| Margin 3, after | 90 | 97 | 101 | 74 | 47 | 120 | 106 |

The loop breaker acted once in the exact run (`loop-breaker-exact.txt`; engine of 12-23: never) and the answer was right. For the
margin 3 run its count was not kept: the retry run that followed wrote over that engine log.

The card was hotter in the new runs (81 C, clock held near 1,000 to 1,050 MHz of 1,530 by `sw_thermal_slowdown`) than a cool card would be,
so the gain from the kernel alone is larger than these numbers show. Per question: `cmpq-exact.md`, `cmpq-margin3.md` (`cmpq.py`).

The margin 3 miss is `calc`: the answer's inner functions assign to `pos` without `nonlocal pos`, so the code fails when run. Exact mode
on the same engine got it right. Asked again with margin 3 (`wrong-retry.sh`): as in the suite (temperature 0) wrong again, the
same text; at temperature 1.0, three times at each effort level, right in 10 of 12 (`retry-muse15-...-margin3-v100-512k`). The same 13
runs with margin 3 and the old attention kernels (`GLIMMER_VOLTA_TC_ATTN=0`, `retry-oldattn-margin3-calc`): right at temperature 0 and in
11 of 12 at temperature 1.0. So margin drafting slips on this question about one time in ten with either kernel; at temperature 0 the
tiny numeric difference decides on which side one fixed answer falls. Exact drafting is the default preset, margin 3 the second choice.

Quick tests of the new engine (`vq.py`, 512K, card at 75 to 76 C): exact code 69.1, reasoning 128.5, prose 37.1, copy 166.9 tok/s;
margin 3 code 85.4, reasoning 188.7, prose 47.8, copy 189.6 tok/s.

## Speed in the real engine, before and after (same binary, old kernels by switch)

`ctxspeed.py`: the prompt is engine source code of the given length, then a fixed code task; 300 tokens written, temperature 0, effort
low, exact drafting. The card was hot in all runs (78 to 80 C, clock 1,312 to 1,507 MHz instead of 1,530).

| Conversation length | Writing before | Writing after | Round before | Round after |
|---|---|---|---|---|
| 1.2K tokens | 53.6 tok/s | 58.7 tok/s | 60.2 ms | 55.6 ms |
| 4.5K | 51.6 tok/s | 62.8 tok/s | 74.6 ms | 58.3 ms |
| 18.6K | 42.9 tok/s | 75.2 tok/s | 109.3 ms | 66.5 ms |
| 36K | 27.0 tok/s | 65.7 tok/s | 135.5 ms | 71.4 ms |
| 72K | 16.8 tok/s | 49.4 tok/s | 183.6 ms | 72.3 ms |
| 110K | not measured | 51.8 tok/s | not measured | 79.4 ms |

Tokens per second also depend on how many drafted tokens the text lets through per round (3.2 to 5.0 here); the round time is the
engine's own number.

| Part of the prompt being read | Reading before | Reading after |
|---|---|---|
| first 1.2K tokens | 963 tok/s | 994 tok/s |
| 1.2K to 4.5K | 936 tok/s | 1,020 tok/s |
| 4.5K to 18.6K | 768 tok/s | 944 tok/s |
| 18.6K to 36K | 564 tok/s | 808 tok/s |
| 36K to 72K | 403 tok/s | 651 tok/s |

Reading a 15.5K-token prompt in 256-token chunks (`vq.py` default, runs `r-new1`, `r-old1`, `r-new2`, `r-old2`, one after the other, card
at 74 to 76 C): new kernel 597 and 593 tok/s, old (cuBLAS) 546 and 548 tok/s. (The 908 tok/s of 12-22 was taken on a cooler card.)

Files: `ctxspeed-old.txt` (old kernels), `ctxspeed-new.txt` (new kernel for writing only, first build), `ctxspeed-new2.txt` (writing and
reading), `ctxspeed-prof36k.txt` and `ctxspeed-prof36k.profile.txt` (its engine profile lines).

Per-step profile of a writing round with the new kernel (`GLIMMER_PROFILE_OPS=1`, ms per round of 16 positions):

| Step | at 1.2K tokens | at 72K tokens |
|---|---|---|
| Attention (52 layers) | 4.7 | 12.4 |
| Weights: q/k/v/gate | 7.9 | 8.9 |
| Weights: attention output | 3.0 | 3.3 |
| Weights: feed-forward in | 17.8 | 20.4 |
| Weights: feed-forward out | 9.2 | 10.6 |
| Output layer | 1.7 | 1.9 |
| Sum | 44.3 | 57.5 |

## The two-card preset (Strata 0.2.41 engine: Muse INT4 on the A4500, 4 layers and the drafter on the V100, 1M context)

The same file was added to our 0.2.41 build (`kernel/patches/strata-0241-glimmer-vision-card.patch`); it then serves the four layers that
run on the V100. `ctxspeed.py --config configs/strata/muse15-int4-draftv100-0241-exact-1m.json`, exact, 300 tokens written:

| Conversation length | Writing before | Writing after | Round before | Round after | Reading that part before | after |
|---|---|---|---|---|---|---|
| 1.2K tokens | 67.0 tok/s | 69.5 tok/s | 54.6 ms | 55.4 ms | (first read, warm-up) | |
| 18.6K | 63.2 tok/s | 60.6 tok/s | 55.8 ms | 57.6 ms | 970 tok/s | 1,051 tok/s |
| 72K | 58.3 tok/s | 56.9 tok/s | 71.5 ms | 65.1 ms | 686 tok/s | 867 tok/s |

With only 4 of the 52 layers on the V100 the round time changes little below about 50K tokens (differences there are within the
clock swings of the card: 1,312 to 1,530 MHz between runs); at 72K a round is 9% shorter and reading 26% faster. Tokens per second
differ by the text (3.5 to 4.2 tokens per round). The hard suite was not rerun on this build; a sanity check of 8 suite questions is in
`two-card-check.log`. The default 300K preset keeps the whole model on the A4500 and is not affected.

## The kernel alone (`kernel-test/attn_cmp.cu`, output `kernel-test/attn_cmp.txt`; synthetic caches, one layer)

| Case | FP32 kernel | Tensor-core kernel | Faster | tok/s equivalent (16 positions per call) |
|---|---|---|---|---|
| Round, global layer, 1,000 earlier tokens | 0.138 ms | 0.046 ms | 3.0x | 348,000 |
| Round, global layer, 4,096 | 0.474 ms | 0.077 ms | 6.2x | 208,000 |
| Round, global layer, 32,000 | 3.49 ms | 0.262 ms | 13.3x | 61,000 |
| Round, global layer, 100,000 | 11.03 ms | 0.707 ms | 15.6x | 22,600 |
| Round, global layer, 300,000 | 29.41 ms | 1.826 ms | 16.1x | 8,800 |
| Round, window layer (2,048), full window | 0.268 ms | 0.057 ms | 4.7x | 281,000 |
| Round, global layer, under 150 tokens | 0.017 ms | 0.032 ms | 0.5x | 500,000 |
| Prompt chunk of 2,048, global layer, 16,000 before it | 229.8 ms | 16.4 ms | 14.0x | 124,900 |
| Prompt chunk of 2,048, global layer, 100,000 before it | 1,469 ms | 91.9 ms | 16.0x | 22,300 |
| Prompt chunk of 2,048, window layer | 26.9 ms | 2.03 ms | 13.2x | 1,009,000 |

(tok/s equivalent = positions per second through that one layer alone; a round or chunk passes 52 layers plus all the weights.)
Below about 150 tokens of conversation the new kernel is slower (0.015 ms per layer, about 1 ms per round).

## What limits the card now

- **Temperature.** During these runs the V100 sat at 78 to 81 C with its memory at 84 C (limit 85 C); the driver then lowers the clock
  (`sw_thermal_slowdown`): 1,040 to 1,310 MHz instead of 1,530, at only 150 W of the 230 W limit. Better cooling of the card is worth up
  to about 45% on every number above; a higher power limit would not help while it is this hot.
- **Weights.** 40 of the 44 ms of a short-conversation round. The kernel streams them at about 300 GB/s of the 880 GB/s the card can
  read; unpacking the 3-bit codes is the largest part of the gap (tested: bank conflicts of the table reads are 7% of it).

## Published

Public repo `Abdelhayali/strata-v100`, folder `muse`, release `muse-v1.2` (engine download `v100-muse-engine-win64.zip`, 631,650,719 bytes,
sha256 8f400c451aa64149712f4cf9c2f3f848984869c18df498026eb2030a50094be3; the engine inside is the one tested here, sha256 b0163ce5...).
`mkpub.py` writes that repo's accuracy-test pages from the logs of this folder.
