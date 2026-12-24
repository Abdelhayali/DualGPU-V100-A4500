# The A4500 default preset in long conversations (2026-12-24)

Question: the V100 engine wrote 2-3x slower in long conversations until its attention moved to the tensor cores
(`results/v100-attention-tc-20261224`). Does the default preset on the RTX A4500 have the same problem, and would the same fix help?

Answer: it slows down, but less, and the same fix does not apply. The official Strata engine already runs this step on the
A4500's tensor cores. What is left is the real cost of looking at every earlier token.

## Setup

- Model: Muse Glimmer 1.5 30B, Meta's INT4 file (`Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf`) with its drafter, all on the RTX A4500 20 GB.
- Engine: Strata 0.2.41, our build `strata-glimmer-0241-vis` (exe sha256 `81268d54ab1e888554e7fd4bd63a1b273186c80980e9e045e59dfe5077eb40c5`).
- Preset: `glimmer15-int4-a4500-strata0241-exact-300k` (config `configs/strata/muse15-int4-a4500-0241-exact-300k.json`): 307,200 tokens
  of context, exact drafting, `--kv auto` (the 13 global layers keep a Q4_1 cache, the 39 window layers an FP16 ring), `--prefill-chunk 2048`.
- Measured on the model as the Launcher was running it; nothing was restarted. `ctxspeed_live.py`: engine source code cut to the length,
  then a fixed code task; 300 tokens written, temperature 0, effort low. Each longer prompt extends the one before, so only the new part
  is read. Raw output: `ctxspeed-live-a4500.txt`.
- Card: capped at 170 W (its default is 200 W) and at that cap whenever it works: 166-169 W, clock 1,245-1,590 of 2,100 MHz
  (`a4500-power-during-reading.txt`). 41 C at the start, 74 C at the end.

## Result

| Conversation length | Writing | One round | Tokens per round | Writing at 3.7 tokens per round (computed) | Reading the new part |
|---|---|---|---|---|---|
| 1.2K tokens | 89.6 tok/s | 41.3 ms | 3.7 | 89.6 tok/s | (first read, warm-up) |
| 18.6K | 80.2 tok/s | 43.5 ms | 3.5 | 85.1 tok/s | 982 tok/s |
| 72.2K | 89.0 tok/s | 51.1 ms | 4.5 | 72.4 tok/s | 815 tok/s |
| 140.7K | 59.2 tok/s | 58.3 ms | 3.4 | 63.5 tok/s | 604 tok/s |
| 200.3K | 59.3 tok/s | 65.7 ms | 3.9 | 56.3 tok/s | 488 tok/s |
| 245.1K | 59.9 tok/s | 70.5 ms | 4.2 | 52.5 tok/s | 423 tok/s |

A round is one step of writing: the drafter proposes 15 tokens and the model checks 16 positions at once; how many it keeps (3.4 to 4.5
here) depends on the text, so the measured tok/s jumps around. The round time is the steady number: it grows by about 0.12 ms for every
1,000 tokens of conversation, from 41.3 ms to 70.5 ms at 245K (+71%). With the same text the writing speed at 245K is about 59% of a
short chat, and reading is 43% of its best.

For comparison, the V100 engine after its fix: 55.6 ms per round at 1.2K and 72.3 ms at 72K
(`results/v100-attention-tc-20261224`); before the fix 183.6 ms at 72K.

## Why it slows down

The 13 global layers compare every new position with every earlier token. For one round that is 16 positions x 32 heads against
N earlier tokens of 128 numbers each, twice (scores, then mixing the values): 262,144 x N operations per layer. At 245K tokens that is
835 billion operations per round for the 13 layers. The round grew by 29.2 ms, so the card does this at about 29 TFLOPS
(million million operations per second). Reading a 2,048-token chunk at 200-245K needs about 97,000 billion; the chunk takes 2.75 s
longer than in a short chat: about 35 TFLOPS.

The engine already uses the A4500's tensor cores for both (official Strata code for Ampere and newer cards,
`engine/src/glimmer/glimmer_flash_attn_tc.cuh`: `launch_gqa16_splitk_tc` for writing rounds, `launch_flash_prefill_gqa16_tc` for
reading; both accept the Q4_1 cache). Our V100 kernel reaches 32-45 TFLOPS on the V100, the same range. So moving our V100 kernel to
the A4500 would not give the 2-3x it gave on the V100, where the old code used no tensor cores for this step. At the clock the card
runs at under its power cap, the tensor cores could do roughly 2-3 times this in theory; a hand-tuned kernel might get a part of that,
which would be about 10-20% more writing speed above 150K tokens and almost nothing below 50K. Not measured.

## What is left (not done, not measured)

1. Shorter rounds when the conversation is long. The attention work is proportional to the positions checked per round, and only
   3.4-4.5 of the 16 are kept. The engine has a switch for it (`--draft-k 4|7|8|15`, default 15). Testing it needs the model reloaded
   with the switch.
2. The power cap. The A4500 is held at 170 W and sits at that cap the whole time it works. Its default is 200 W. `docs/HISTORY.md`
   has the story of the old power supply, which is why this is the owner's decision.
