# Agnes 3.1 Flash, IQ4_XS (Preyazz GGUF), on the V100 16 GB + RTX A4500 20 GB, llama.cpp 79513e8 (31 Dec 2026)

Result: 88.2 on the hard suite at 59.7 tok/s; not kept. No drafter unless named, 8-bit KV, 20B word table in PC RAM, one run each.

| Setup | Code / prose / reasoning, tok/s | Reading a 33K chat, tok/s |
|---|---|---|
| 128K | 62.5 / 63.8 / 63.8 | 2,020 |
| 128K, built-in MTP drafter, 2 tokens | 58.1 / 55.9 / 70.1 | 1,566 |
| 128K, built-in MTP drafter, 1 token | 56.5 / 52.8 / 61.2 | 1,564 |
| 128K, more layers on the V100 | 61.6 / 61.8 / 62.2 | 1,836 |
| 128K, more layers on the A4500 | 61.7 / 62.2 / 62.3 | 2,092 |
| 256K, pictures on the V100 (suite setup) | 60.9 / 61.0 / 61.3 | 1,993 |
| 512K | 57.0 / 57.5 / 58.0 | 1,984 (200K chat: read 1,171, write 42) |
| 1M | did not fit | |

| Hard suite (thinking on, xhigh, 50x room, one run) | Score | Right | Writing, tok/s | coding | reasoning | instructions | search | agent | pictures | long text |
|---|---|---|---|---|---|---|---|---|---|---|
| Agnes, 256K, temperature 1.0, top-p 0.95, top-k 20 | 88.2 | 61 of 72 | 59.7 | 68.8 | 90 | 83.3 | 100 | 100 | 75 | 100 |

- Temperature 0 (our usual) looped on question 1: one line more than 440 times, stopped at about 13,700 tokens. With the publisher's sampling the same question finished 3 of 3 times.
- The 11 wrong questions, 3 more times each: 23 of 33 right. Two of the 10 misses, and one of the first 11, are the right value (3/28) in LaTeX that the checker does not accept.
- `lru_ttl` failed 4 of 4 times with the same syntax error (`class TTLCache(capacity: int):`, copied from the wording of the task). The other misses change from run to run.
- The full-precision model (127 GB) was not run, so the 4-bit file is not ruled out as part of the cause. Speeds in the repeat run are not valid: an engine build was using the CPU for part of it.
- In samples of the weights Agnes is close to Qwen4-35B-A3B (cosine 0.998-1.000 in the text layers sampled, one vision tensor identical); layers 16-27 are one 4-layer block used three times.
- A 48-layer Strata build was started and dropped before any run (`strata_try.py` is untested).

Scripts: `llama.sh`, `sweep.sh`, `sweep2.sh`, `serve-final.sh`, `hard.sh`, `loopcheck.py`.
