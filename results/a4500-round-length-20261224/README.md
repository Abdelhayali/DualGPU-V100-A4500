# Muse Glimmer 1.5 INT4 on the A4500: long chats, round length and reuse (2026-12-24)

Setup: the Launcher's default preset `glimmer15-int4-a4500-strata0241-exact-300k` (Meta INT4 Q4_K, exact DFlash-2 drafting,
300K context, the A4500 alone, held at 170 W), Strata 0.2.41 engine with our changes. Temperature 0, effort low unless noted.
It follows `../a4500-long-conversation-20261224`: a round of 16 positions takes 41 ms in a short chat and 70 ms at 245K.

Three things came out of it:

1. **Round length by itself** (`GLIMMER_ADAPT_K=1`): in a long chat the engine checks 7 proposals a round instead of 15 while the
   text is hard to draft. Over eight answers per length: +8% at 72K, +12% at 245K, nothing changes below 32K.
2. **A repeated or edited turn is not read again** (`GLIMMER_REWIND`): at 72K the same turn asked again took 88 s of reading,
   now 0 s.
3. Fixed short rounds (`--draft-k 7`) are not a setting to use: they give up the easy text.

## 1. Fixed short rounds: `--draft-k 7` against the default 15

One answer of 300 tokens per length (`progress.txt`, script `roundlen.py`; the 15 column is the run in
`../a4500-long-conversation-20261224`).

| Conversation | 15 per round | 7 per round | Round, 15 | Round, 7 |
|---|---|---|---|---|
| 1.2K | 89.6 tok/s | 96.3 tok/s | 41.3 ms | 41.0 ms |
| 18.6K | 80.2 tok/s | 88.8 tok/s | 43.5 ms | 46.3 ms |
| 72K | 89.0 tok/s | 76.6 tok/s | 51.1 ms | 45.5 ms |
| 141K | 59.2 tok/s | 65.3 tok/s | 58.3 ms | 48.8 ms |
| 200K | 59.3 tok/s | 61.3 tok/s | 65.7 ms | 52.7 ms |
| 245K | 59.9 tok/s | 84.6 tok/s | 70.5 ms | 55.4 ms |

- The round gets cheaper as expected: the cost that grows with the conversation halves (0.06 ms per 1,000 tokens instead of 0.12).
- The tok/s columns of one 300-token answer are noise: the same setting gave 89.6 and 100.6 tok/s at 1.2K in two runs, because
  the text changes with tiny rounding differences and the number of proposals kept per round changes with the text.
  Section 2 uses eight answers per length for that reason.
- With 15 the whole round loop runs on the card (the engine's on-card loop, fixed at 16 positions). Any other number uses the
  host loop. 8 positions (7 proposals) is the only shorter width that has its own CUDA graph; 4 and 8 proposals run without one.
- Easy text loses with 7: a round keeps at most 8 tokens instead of 16 (reasoning runs at 247 tok/s with 15).

## 2. Round length by itself (`GLIMMER_ADAPT_K=1`)

The rule, per round: with `p` the recent share of proposals that were kept (a decayed count over about the last 7 rounds),
`a` the fixed cost of a round (41 ms) and `g` the cost of one more position at this conversation length (0.0074 ms per 1,000
tokens), check 8 positions instead of 16 while `p^8 < 8g / (a + 8g)`: the second half of the block is then not expected to pay
for itself. Below 32K tokens (`GLIMMER_ADAPT_MIN_POS`) the rule is off and the engine takes exactly the path it took before.
Wide rounds still use the on-card loop, in bursts of at most 4 rounds so the engine can look at the acceptance.

Eight answers per length (Python, C, an explanation, a story, a word problem, SQL, a list, JavaScript; up to 500 tokens each)
as turns of one chat after engine source code of the given length. Both runs with `GLIMMER_REWIND=4096`
(`b3.progress.txt`, script `tasks_live.py`).

| Conversation | Off | On | Round, off | Round, on | Tokens kept per round, off / on |
|---|---|---|---|---|---|
| 1-4K | 79.9 tok/s | 83.3 tok/s | 48.6 ms | 46.6 ms | 3.88 / 3.88 (same text; the card was hotter in the off run) |
| 72-75K | 67.0 tok/s | **72.6 tok/s** | 56.2 ms | 52.1 ms | 3.77 / 3.79 |
| 245-248K | 48.5 tok/s | **54.4 tok/s** | 73.7 ms | 65.1 ms | 3.58 / 3.54 |

Per answer at 245K, tok/s off -> on: Python 56.9 -> 60.7, C 65.2 -> 64.2, explanation 35.6 -> 44.1, story 28.8 -> 34.4,
word problem 83.2 -> 84.0, SQL 70.2 -> 68.2, list 32.7 -> 39.0, JavaScript 66.0 -> 84.1 (a different text).
Prose gains about 20%; text that is easy to draft stays on wide rounds and is unchanged. The engine's own count for these
answers (`adapt_k` lines in `b3-on.engine.log`): the story at 245K ran 223 short rounds and 8 wide ones, the word problem 9 short
and 26 wide.

## 3. Reuse of a long conversation (`GLIMMER_REWIND=N`)

The engine keeps the conversation of the last request and reads only what is new. It can do that only if the new prompt is
nearly as long as where the last answer ended: the sliding-window layers keep the last 4,096 positions and the drafter the last
2,080, so a prompt that is more than about 32 tokens shorter than the end of the last answer makes it read everything again.
In an ordinary chat this does not happen, because the Strata server keeps the earlier thinking in the prompt and the chat only
grows. It happens when the same turn is asked again, or the last message is edited or replaced.

`GLIMMER_REWIND=N` keeps N more positions in both rings (and builds the drafter's cache for N more positions of the prompt).
72K-token chat, effort medium (`reuse.progress.txt` before, `b3.progress.txt` after, script `reuse_check.py`):

| Next request | Had to read, before | Had to read, with `GLIMMER_REWIND=4096` |
|---|---|---|
| Normal next turn (answer sent back, short question) | 290 tokens, 0.7 s | 90 tokens, 0.4 s |
| Next turn, thinking sent back too | 13 tokens, 0.0 s | 13 tokens, 0.0 s |
| Next turn with a 1,900-token question | 2,153 tokens, 3.5 s | 1,900 tokens, 3.1 s |
| The same turn asked again | **72,164 tokens, 88 s** | **1 token, 0.0 s** |
| The last message replaced by another task | **72,151 tokens, 89 s** | **15 tokens, 0.0 s** |

The same turn asked twice after such a reuse gave the same answer both times, and the replaced task gave the answer it gave
after a full read. A reuse covers a previous answer of up to about N tokens; a longer one still reads everything.

Cost: N x 40 KiB for the 39 sliding-window layers plus N x 20 KiB for the drafter, 245 MB at N = 4,096. At 300K that fills the
A4500 and costs speed; a smaller size or a little less context does not (same eight short answers, `rewind-cost*.progress.txt`):

| Setting | tok/s | Round |
|---|---|---|
| 300K, off | 87.6 / 87.2 / 87.3 | 44.3 / 44.5 / 44.5 ms |
| 300K, N = 4,096 | 83.9 / 84.0 | 46.3 / 46.2 ms |
| 300K, N = 3,072 | 87.0 | 44.7 ms |
| 280K, N = 4,096 | 87.1 | 44.6 ms |

The preset uses 300K with N = 3,072.

## 4. Accuracy test (thinking on, xhigh, temperature 0, EVAL_TOKEN_SCALE=50, no answer cut off)

| Setup | Right | tok/s per question | tok/s over all tokens |
|---|---|---|---|
| New engine, `GLIMMER_ADAPT_K=1` + `GLIMMER_REWIND=4096` (`hard-muse15-int4-a4500-0241b3-auto-300k.log`) | **72 of 72 = 100** | 110.8 | 127.8 |
| The default before (`../muse-glimmer15-int4-strata0241-20261224`) | 72 of 72 = 100 | 114.6 | 132.7 |

Per section, tok/s per question, new / before: coding 110.7 / 114.9, reasoning 123.7 / 124.2, instructions 115.8 / 120.0,
search 88.8 / 89.9, agent 42.7 / 47.3, pictures 138.1 / 148.5, long text 136.0 / 149.3.
The run used the 4,096 reuse size, which at 300K costs about 4% (section 3); the preset uses 3,072, which measured the same
speed as off. A full accuracy run with 3,072 was not made: the ring size does not change what the model computes.

## In the Launcher

Kernel `strata-glimmer-0241-auto` (`kernel/patches/strata-0241-glimmer-vision-adapt-rewind.patch`,
`kernel/build-strata-0241.bat`), preset `glimmer15-int4-a4500-strata0241-auto-300k`
(`configs/strata/muse15-int4-a4500-0241-auto-300k.json`: the default preset's settings plus `GLIMMER_ADAPT_K=1` and
`GLIMMER_REWIND=3072`). It is the first preset of the model; the default before stays as the second.
The same two switches are in the two-card engine for Q8 (`../muse-glimmer15-q8-both-20261224`).

## Files

`roundlen.py` + `progress.txt` (fixed 7 proposals), `tasks_live.py` (eight answers per length in one chat), `reuse_check.py`,
`seq_live.py`, `strata_try.py` (starts a setup from a Launcher run file with changed switches and measures it),
`b3.progress.txt` (reuse check, then round length off and on), `reuse.progress.txt` (reuse before the change),
`rewind-cost.progress.txt` + `rewind-cost2.progress.txt` (cost of the reuse size), `tasks.progress.txt` and
`auto-off-6len-partial.txt` (first tries: every answer made the engine read the whole conversation again, which led to
section 3), `strata-hard.sh` + `strata-hard-int4-a4500-auto*.json`, `hard/`, `hard-*.log`, `hard-*.live.txt`,
`*.config.json` (the exact settings of every run), `*-text-*.txt` / `*-task-*.txt` (the answers).
