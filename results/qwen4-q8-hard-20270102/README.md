# Qwen4-35B-A3B Q8_0 (unsloth), Strata 0.2.37, V100 16 GB + RTX A4500 20 GB, 1M context (2 Jan 2027)

DFlash-2 drafter, int8 KV, Q8 n-gram table from the SSD, 12 newer sm_86 speed switches off, rest of the experts in PC RAM. Config: `configs/strata/qwen4-both-q8-0237-exact-dflash2-1m.json`.

| Hard suite (thinking on, temperature 0, 50x room, one run each) | Score | Right | Writing, tok/s | coding | instructions | search | reasoning, agent, pictures, long text |
|---|---|---|---|---|---|---|---|
| reasoning effort xhigh | 91.4 | 65 of 72 | 135.3 | 81.2 | 83.3 | 75.0 | 100 |
| default effort (none sent) | 97.3 | 69 of 72 | 134.4 | 81.2 | 100 | 100 | 100 |
| UD-Q4_K_XL, both cards, default effort, 5x room (22 Dec 2026, for comparison) | 95.2 | 69 of 72 | 167.6 | 100 | 91.7 | 75.0 | 100 |

Wrong: xhigh - sudoku, knapsack, json_min, cat in 25 words, river sentence, Zentrolite, directeur sportif; default - bigmul, sudoku, rle.
Only sudoku failed in both, with the same bug (digit bits 1-9 tested with a mask for bits 0-8). The coding misses are bugs in the written code; knapsack loops forever
(a list extended from a generator over itself). knapsack was right in all 67 earlier Qwen4 runs, bigmul in 58, rle in 53, sudoku in 45 of 67.
One run per setting, and answers change between runs on this setup: a difference of 4 questions does not prove that the default effort is better.

Default effort, Zentrolite: marked right because the reply names 213 °C, but the reply refuses to trust it; counted strictly that run is 68 of 72.

Short tests (xhigh load), 400 tokens, first / second time: code 33 / 100, prose 62 / 96, reasoning 90 / 154 tok/s. Chats: 33K read 623 (cold), write 81; 200K read 1,978, write 69 tok/s.
Loading takes about 13 minutes from the hard disk; 14.4 GB of 64 GB RAM free when loaded.

Scripts: `run.sh` (xhigh + speed), `run-default.sh`.
