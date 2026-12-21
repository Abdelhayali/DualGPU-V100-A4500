# NemoChonk Compact on Strata 0.2.36 (engine 0.1.87): stock, and our hybrid two-card patch ported (2026-12-21)

A4500 20 GB + V100 16 GB, temperature 0, nc_speed.py (400 tokens) and nc_prefill.py (results/nemochonk-speed-20261220).
Stock 0.2.36 refuses two cards for this model (experts 30.7 GB do not fit both) and runs on the A4500 + RAM alone.
Our hybrid patch ported to 0.2.36: kernel/patches/strata-0236-nemochonk-peer-hybrid.patch, build-nemochonk-hybrid-0236.bat.
DMTP-5 = Fast Partial-MTP draft head (NemoChonk-Nano-95B-A7B-DMTP5.strata via "nemochonk_dmtp5" in the config).
"fixed KV" = NCX_ELASTIC_KV=0 (the promotion cache for RAM experts needs the unused context rows; elastic KV leaves none).
"lenient N" = NCX_SPEC_LENIENT=N (draft acceptance margin, with cooldown and repeat guard).

| Setup | Reading 1.5K / 8K / 30K | Code | Prose | Reasoning | Short |
|---|---|---|---|---|---|
| **Before: hybrid 0.2.35, 512K (launcher default)** | 887 / 1,214 / 1,171 | 71.6 | 68.7 | 82.3 | 79.0 |
| Stock 0.2.36, 512K (A4500 + RAM) | 744 / 2,157 / 2,187 | 48-52 | 55 | 57-60 | 56-57 |
| Stock + DMTP-5 | 798 / 2,129 / 2,164 | 49-55 | 52-54 | 47 | 49-51 |
| Stock + DMTP-5 + --peer-pool | - | 51-52 | 33-34 | 58-60 | 53-67 |
| Hybrid 0.2.36, 512K | 696 / 1,193 / 1,117 | 64-67 | 58 | 77-79 | 70-73 |
| Hybrid 0.2.36 + DMTP-5, 512K | 723 / 1,145 / 1,110 | 83 | 74 | 108-116 | 102-116 |
| + fixed KV | 565 / 1,378 / 1,314 | 77-81 | 72-73 | 103-108 | 94-129 |
| + fixed KV + lenient 3 | 586 / 1,379 / 1,313 | 80-84 | 72-84 | 118-127 | 102-105 |
| + fixed KV + lenient 3 + MTP depth 2 | 572 / 1,382 / 1,349 | 88-90 | 75-77 | 111-123 | 110-112 |
| same, depth 3 | 581 / 1,380 / 1,350 | 80-82 | 75-77 | 121-127 | 106 |
| same (depth 2), 256K | 679 / 1,345 / 1,228 | 94-96 | 79-83 | 121 | 103-108 |
| same, lenient 4 | 564 / 1,360 / 1,336 | 84-92 | 80-82 | 117-122 | 123-127 |
| **256K, lenient 4, depth 2 (fastest balanced)** | 624 / 1,291 / 1,239 | 94-95 | 87-89 | 125-127 | 133-134 |
| 128K, lenient 4, depth 2 | 674 / 1,200 / 1,141 | 94 | 90-100 | 123-125 | 117-127 |
| 256K, lenient 4, depth 3 | 680 / 1,330 / 1,246 | 95-107 | 86-89 | 120 | 117-134 |
| 256K, lenient 4, --tmax 128 | 524 / 899 / 842 | 88-92 | 90-92 | 127-131 | 115-123 |
| 256K, lenient 5 | 649 / 1,303 / 1,249 | 96 | 84-89 | 106-123 | 132 |
| 256K, lenient 4, NCX_PEER_PROMOTE_MIB=1536 | 663 / 1,326 / 1,253 | 88-99 | 83-90 | 119-122 | 124-126 |

tok/s. Writing is limited by the RAM experts the CPU computes (4-8 pairs per token with drafting).

## Correction: thinking was off in the first quality runs

tools/eval/run_eval.py turns thinking OFF unless EVAL_THINKING=1. The first hard-suite run here (45/52, lenient 4) and the first
reruns (roman_parse "loop" at lenient 3, format questions 0/13 even on the old default) ran without it. They are kept in
thinking-off-invalid/ and do not count. The old default's 100 (results/nemochonk-speed-20261220) had thinking on.

## Lenient margin, thinking on (EVAL_THINKING=1 EVAL_EFFORT=medium), 7 questions x 3 runs (wrongq.sh, wrongq-thinking.txt)

Questions: roman_parse and the six exact-format instructions missed in the invalid run. Right out of 3:

| Question | Old default 0.2.35 | 0.2.36 exact | 0.2.36 margin 2 | 0.2.36 margin 1 |
|---|---|---|---|---|
| roman_parse | 3 | 3 | 3 | 3 |
| exactly 3 sentences | 3 | 3 | 3 | 3 |
| haiku, 3 lines, no 'e' | 2 | 3 | 1 | 3 |
| cat in exactly 25 words | 3 | 3 | 3 | 3 |
| three bullet points | 3 | 3 | 3 | 3 |
| strawberry backwards | 3 | 3 | 2 | 3 |
| numbers 1 to 20 | 3 | 3 | 3 | 3 |
| **total** | **20/21** | **21/21** | **18/21** | **21/21** |
| code / prose / reasoning / short tok/s | 65-71 / 68-69 / 82-84 / 76-81 | 98-104 / 85-91 / 145 / 114-149 | 99-102 / 96-104 / 146-152 / 133-137 | 100-110 / 99-103 / 143-147 / 116-121 |

All 0.2.36 rows: 256K, fixed KV, DMTP-5, depth 2. No loops with thinking on.

## Fast hybrid prefill (kernel/patches/strata-0236-nemochonk-hybrid-fast-prefill.patch, build-nemochonk-hybrid-0236-pf.bat)

Prompt chunks of >= 16 rows: the RAM experts of the chunk are staged (pinned copy, 5.75 GiB of host RAM) to the A4500 on a copy
stream behind the mixer and computed there; the V100 returns partial sums [T,768]. Generation path unchanged.
Switches: NCX_HYBRID_FAST_PREFILL=0 (off), NCX_HYBRID_PIN_RAM=0, NCX_HYBRID_PEER_PSUM. About 2.6 RAM experts per chunk layer remain;
the rest of the gap to stock's 2,180 is the V100 (FP16 grouped kernels).

| Margin 1, 256K | Reading 1.5K / 8K / 30K | Code | Prose | Reasoning | Short |
|---|---|---|---|---|---|
| 0.2.36 hybrid | 644 / 1,400 / 1,395 | 104-106 | 102-105 | 141 | 113-118 |
| + fast prefill | 608 / 1,667 / 1,635 | 101-105 | 99-104 | 140-145 | 117 |

## Hard suite, fast setup (0.2.36 + fast prefill, margin 1, 256K), thinking on, effort medium: 97.0 (70/72), 113.9 tok/s

hard-pf-len1-medium.log, hard/nemochonk-0236-hybrid-pf-256k-dmtp5-len1-medium.json. Coding 100, reasoning 100, ifeval 91.7, search 100,
agent 100, vision 87.5, long context 100; no answer cut off. Misses: haiku used the letter 'e'; chart bar read 38 (is 37).
Rerun 3x each (rerun-fast-2.*): haiku 3/3, chart 2/3. Old default for comparison: 100 (72/72) at 71.4 tok/s.

Launcher: preset nemochonk-0236-fast-256k (configs/strata/nemochonk-hybrid-0236-fast-256k.json) is the new default; the 0.2.35
512K preset stays as "OLD DEFAULT".

## Fast setup at 512K (speed-pf-512k.txt, test-0236-pf-len1-512k.json)

| Fast setup, margin 1 | Reading 1.5K / 8K / 30K | Code | Prose | Reasoning | Short |
|---|---|---|---|---|---|
| 256K | 608 / 1,667 / 1,635 | 101-105 | 99-104 | 140-145 | 117 |
| 512K | 749 / 1,631 / 1,614 | 94-106 | 93-95 | 126-135 | 117 |

Launcher default is now nemochonk-0236-fast-512k (configs/strata/nemochonk-hybrid-0236-fast-512k.json); the 256K fast preset and
the old 0.2.35 presets stay. Hard suite was run at 256K only (97).

## Ultra pack (NemoChonk-Nano-95B-A7B-Ultra.strata, 47.2 GiB, sha256 ee07f145...eb1c), fast setup, margin 1

speed-ultra.txt, speed-ultra-ram1.txt, test-0236-ultra-*.json. 256K: 6,124 experts (17.24 GiB) in RAM; 512K: 6,947 (19.71 GiB).

| Setup | Reading 1.5K / 8K / 30K | Code | Prose | Reasoning | Short |
|---|---|---|---|---|---|
| Ultra 256K | 608 / 1,202 / 1,103 | 70-77 | 65-68 | 111-125 | 86-87 |
| Ultra 512K | 595 / 1,327 / 1,290 | 67-68 | 74 | 109-124 | 89-92 |
| Ultra 512K, RAM held once (fix below) | 592 / 1,346 / 1,241 | 70 | 63-81 | 120-121 | 93-102 |
| Compact 512K (default) | 749 / 1,631 / 1,614 | 94-106 | 93-95 | 126-135 | 117 |

## Fix: RAM experts held once (kernel/patches/strata-0236-nemochonk-hybrid-ram-once.patch, engine strata-nemochonk-0187-hybrid-pf-ram1)

The fast-prefill pinned copy was filled from the file view and the CPU decode kept reading the view, so the RAM experts were in memory twice.
Now the pinned memory is filled with ReadFile and the CPU path reads it (ram_src). Ultra 512K: RAM available after load 5.8 -> 25.2 GB,
engine working set 42.9 -> 23.5 GB, pinned fill 88 s -> 26 s, load 376 -> 310 s; speed unchanged (table above).

## Hard suite, Ultra 512K (fixed engine), thinking on, effort medium: 98.2 (71/72), 83.2 tok/s

hard-ultra-512k-medium.log, hard/nemochonk-0236-ultra-512k-ram1-dmtp5-len1-medium.json. Coding 100, reasoning 100, ifeval 100, search 87.5,
agent 100, vision 100, long context 100; no answer cut off. Compact's two misses (haiku, chart) were right here.
The miss: "In which city is the band that released 'Glass Rivers'?" - empty reply. Trace: Ultra found "Echo Harbor ... from Galway" in
round 3, then searched 13 more times for another band of that album name and to re-confirm Galway, until the 6 rounds ran out.
Rerun 3x (rerun-ultra-glass.json): 1 of 3 right.
Same question by effort (3 runs each, rerun-ultra-glass*.json): low 3/3 (2 searches each), medium 1/3, high 2/3 (5-17 searches).
More thinking makes Ultra re-check a found answer until the 6 search rounds run out.

## Prefill chunk size (`--tmax`): Ultra 512K reading doubles at 2048

In a real coding chat, Ultra read prompts at about 600 tok/s from the first token on, where the speed test
had shown 1,300. The limit was not the context length but the RAM experts copied to the card for every chunk
of the prompt: about 74-84 experts per layer (about 220 MiB per layer) per chunk. Code and tool output use far more
experts than the speed test's plain words, so more of them come from RAM. Bigger chunks copy each expert once for
more tokens. Measured on Ultra 512K, one cold prompt each (`chunks/chunk-test.py`, `chunks/t4096.py`; the code text is
random 40-line slices of real source files, a new **Code** choice in the Launcher's speed test):

| Prefill chunk (`--tmax`) | Words 32K | Code 8K | Code 32K | Code 114-117K | Experts on A4500 / V100 |
|---|---|---|---|---|---|
| 512 (old default) | 760 tok/s | 544 tok/s | 554 tok/s | 536 tok/s | 7.66 / 14.84 GiB |
| 1024 | 1,075 tok/s | 767 tok/s | 796 tok/s | 773 tok/s | 7.47 / 14.63 GiB |
| **2048 (new default)** | **1,436 tok/s** | **1,099 tok/s** | **1,106 tok/s** | **1,057 tok/s** | 7.11 / 14.19 GiB |
| 4096 | 1,723 tok/s | 1,333 tok/s | 1,413 tok/s | 1,343 tok/s | 6.37 / 13.34 GiB |

Writing (`nc_speed.py`, 400 tokens, 2 runs; `chunks/write-t*.txt`) — bigger chunks leave less room for experts on the cards:

| Prefill chunk | Code | Prose | Reasoning | Short |
|---|---|---|---|---|
| 512 (earlier today) | 70 tok/s | 63-81 tok/s | 120-121 tok/s | 93-102 tok/s |
| 2048 | 66-71 tok/s | 71-72 tok/s | 111-118 tok/s | 90-107 tok/s |
| 4096 | 64-66 tok/s | 70 tok/s | 94-106 tok/s | 83-91 tok/s |

2048 is the new Ultra 512K default (`configs/strata/nemochonk-hybrid-0236-ultra-512k.json`): reading about doubles,
writing within run-to-run noise. 4096 reads another 25% faster but writes 5-12% slower. Loads take the same time (about 7.5 min
after a fresh start). The hard suite was not rerun (the chunk size changes only how prompt rows are grouped, not the model).

### Compact 512K: chunks of 512 vs 2048 (Compact stays on 512)

Same tests, same session (`chunks/compact-test.py`, `chunks/compact-512.py`, `chunks/compact*-results.jsonl`, `chunks/write-compact-t*.txt`):

| Compact 512K | chunks 512 | chunks 2048 | change |
|---|---|---|---|
| Reading words 28K | 1,435 tok/s | 1,870 tok/s | +30% |
| Reading code 10K | 1,154 tok/s | 1,659 tok/s | +44% |
| Reading code 38K | 1,123 tok/s | 1,682 tok/s | +50% |
| Reading code 114K | 1,099 tok/s | 1,554 tok/s | +41% |
| Writing code | 95-103 tok/s | 86-93 tok/s | -9% |
| Writing prose | 90-95 tok/s | 79-85 tok/s | -11% |
| Writing reasoning | 136-142 tok/s | 131-133 tok/s | -5% |
| Writing short | 110-113 tok/s | 109 tok/s | same |

A normal coding turn reads a few thousand new tokens (the rest comes from the prompt cache) and writes 1,000+:
3K read + 1,500 written is 17.9 s at 512 and 18.7 s at 2048. Compact already reads code at about 1,100 tok/s, so it stays on 512;
Ultra (536 tok/s at 512) moves to 2048.
