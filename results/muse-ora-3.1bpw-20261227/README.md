# Muse Glimmer 1.5 30B, Ora 3.1-bit file (oracomputing/Muse-Glimmer-1.5-30B-Ora-GGUF, 10.7 GB), 2026-12-27

Tesla V100 SXM2 16 GB and RTX A4500 20 GB. DFlash-2 drafter (INT4 file), temperature 0. Speeds in tok/s, one answer per text unless noted.

## Result

| Setup | Context | Pictures | Hard suite | Suite speed | Code | Reasoning | Story | Copy | Reading |
|---|---|---|---|---|---|---|---|---|---|
| **V100 alone, exact, loop off (Launcher default for this file)** | 448K | V100 | **100 (72 of 72)** | 62.1 | 100.0 | 147.3 | 38.5 | 184.7 | 873 |
| V100, exact, loop off | 600K | A4500 | not run in full; 8 pictures + `intervals` 9 of 9 | - | same engine and settings | | | | |
| V100 alone, margin 2, loop off | 448K | V100 | not run | - | 102.5 | 152.8 | 84.9 | 196.3 | 886 |
| A4500, exact | 512K | V100 | 100 (72 of 72), current engine; 99.1 (71 of 72) before the loop breaker | 103.7; 104.3 before | 106.0 | 163.3 | 50.7 | 212.3 | 1034 |
| A4500, exact | 1M | V100 | not run | - | 83.6 | 123.8 | 34.9 | 178.7 | 979 |
| **A4500 alone, exact** | 1M | A4500 | **100 (72 of 72)** | 79.4 | 76.1 | 162.8 | 37.0 | 178.4 | 973 |
| GSQ IQ3_XXS on the V100 (before), exact | 512K | A4500 | 100 | 72.2 | 76-79 | 160-164 | 38 | 235-240 | 903-912 |

Suite speed = all tokens written / writing time over the finished requests, 116 to 118 per run (`suite_speed.py`). The mean per section (the suite's own figure) is 79.2 for this file and
89.6 for GSQ IQ3_XXS. In the suite this file is slower than GSQ IQ3_XXS; the V100 ran at 82 C and 945-990 of 1,530 MHz.

## Engine changes

- V100: Q5_K weights on the FP16 tensor cores; an IQ3_XXS word table read by the card (27,262,976 values compared with the host code: 0 different);
  streamed picture reader with shared buffers (about 600 MB less at its peak).
- A4500: 2-bit matrices unpacked in place (`GLIMMER_IQ2_INPLACE=1`), reserve set with `GLIMMER_IQ_RESERVE_MIB`, the same word table reader.
- Patches against Strata v0.2.38 and v0.2.41: `kernel/patches/strata-0238-glimmer-ora-3.1bpw.patch`, `kernel/patches/strata-0241-glimmer-ora-3.1bpw.patch`.

V100 code speed 77 -> 104 tok/s with the on-card round loop, 98-100 with it off. A4500 at 300K 77 -> 117.

## The question that failed with the round loop on (`intervals`)

The word table reader lets the engine's on-card round loop run with this file. With it on, `intervals` was wrong 3 of 3 times (the sort key is
missing in the final code); with it off right 4 of 4 times, and right in the first run of the day (15 of 15 before it was stopped).

- Wrong answer read back word by word on the V100: 2 of 1,413 words were not the best word (at most 0.05 below). Right answer (loop off): 17 of 1,492
  (at most 0.37 below).
- The two answers split at word 201, a near tie; both cards prefer the word the loop chose. On the wrong line both cards give the wrong code 77-78%.

So no fault was found in the loop, and loop off is not more accurate in general; it lands on the other side of near ties. The source of the small
differences with the loop off was not found. The 100 above belongs to the loop-off setup only.

## The question the A4500 missed (`roman_parse`) and the loop breaker, 2026-12-28

While thinking, the model listed test numerals and then repeated the same 630 or so tokens until the 102,400-token limit. The 0.2.41 engine had no
loop breaker; our V100 engine has one, but it only watched cycles up to 512 tokens. It is now in the 0.2.41 build too, and the limit is 2,048 in both
sources (the V100 engine in use was not rebuilt; its score of 100 was measured without this change).

Same questions, same order, one fresh start each (tokens per answer):

| Engine | calc | regex | intervals | topo | roman_parse |
|---|---|---|---|---|---|
| Before | 2,264 | 2,863 | 4,603 | 922 | stuck, stopped at 57,777 |
| With the loop breaker | 2,264 | 2,863 | 4,603 | 922 | **right**, 6,462 (the breaker acted twice) |

Asked as the first question after loading, `roman_parse` is right without the breaker acting. The suite's 104.3 tok/s leaves the runaway answer out
(157.5 with it, because repeated text is written fast). 

The full suite was then repeated with the new engine: **72 of 72**, 103.7 tok/s over all 102,778 tokens. The loop breaker did not act once in that run:
the model did not start repeating itself, and `roman_parse` took 2,102 tokens. So that run gives the score of the engine in use; the evidence that the
breaker works is the table above.

The A4500's answers can differ between two starts (calc: 2,835 tokens in the suite, 2,264 in both later starts).

## Context limits

- V100 alone with pictures: 464K works (99 MiB free at the lowest), set to 448K. From 480K the largest pictures fall back to the CPU (about 104 s).
- Pictures on the A4500: 600K; 640K loads but code drops to 76-81 tok/s.
- Longest prompts tried: 41K tokens on the V100, 81K on the A4500. A filled context was not tested.

- A4500 alone with pictures (2026-12-28, `ctxmax-a45solo.txt`): the model's full 1M works. 940 MiB free after loading, 510 at the lowest with the largest
  picture. The picture reader is streamed (`GLIMMER_VISION_GPU_RESIDENT=0`): 4.5-5.6 s a picture. Code 78.8 and 80.1 tok/s, writing after 47K 55.2.

## Chats with pictures (2026-12-28)

Before: any picture in a chat switched the prefix reuse off, so every step read the whole chat again (V100, a real 193K-token chat: about 390 s a step).
Now a picture is compared by its file's hash and its positions, and only new text and new pictures are read. `picture_reuse.py`, A4500 alone 1M, 18K-token
chat (`picture_reuse-a4500.txt`): 8 of 8 right; the two requests repeated from the start gave the same answers; a swapped picture was read again.

| Step | Read again | Reading | Writing tok/s |
|---|---|---|---|
| First text, 17,855 tokens | all | 17.3 s | 129.8 |
| First picture added | the picture and the new text | 5.3 s | 114.1 |
| Text after the picture | 17 tokens | 0.1 s | 48.9 |
| Second picture added | the picture and the new text | 4.3 s | 159.3 |
| The same first-picture request read from the start | nearly all | 18.1 s | 110.9 |

Patches: `kernel/patches/strata-0238-glimmer-picture-chat-reuse.patch` and `strata-0241-...`, on top of the Ora patches. In the V100 engine and the
A4500-alone engine; the A4500 options with pictures on the V100 (512K, 1M) still use the engine before it.

## Model on the A4500, context on the V100

The engine keeps the context of a layer on the card that computes the layer, so the context alone cannot move. Tried at 1M instead (`ctxmax-both.txt`):

| Layout at 1M | Code (two answers) | Writing after 41K | Reading 41K |
|---|---|---|---|
| Drafter + 1 layer on the V100 (V100 first) | 43.5 / 55.7 | 48.4 | 987 |
| Drafter + 4 layers on the V100 (V100 first) | 65.5 / 58.1 | 59.9 | 976 |
| Drafter + 1 layer on the V100 (A4500 first, all weights unpacked) | 63.9 / 77.3 | 63.1 | 858 |
| Drafter + 4 layers on the V100 (A4500 first) | 59.8 / 75.9 | 62.2 | 858 |
| **All on the A4500, pictures on the V100** | 77.9-84.1 / 60.1-78.8 | 71.4 | 927 |

Configs: `configs/strata/muse15-ora31-*.json`. Scripts: `vq.py` (speed), `ctxmax.py` (context and pictures), `strata-hard.sh` (suite), `tie/` (word check).
