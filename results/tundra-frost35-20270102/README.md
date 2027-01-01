# Qwen4-35B-A3B FROST3.5 in Tundra 0.3.1 (Windows, CUDA 12.8), RTX A4500 20 GB (2 Jan 2027)

Result: 93.7 on the hard suite at 88.9 tok/s; not kept as an option. Another model stayed loaded (idle) on the V100. Word (n-gram) table IQ4_NL read directly from a SATA SSD, DFlash-2 drafter, pictures on the CPU, uncensoring vector off.

| Setup | Experts on the card (of 10,240) | Code / prose / reasoning, first time, tok/s | Same prompts again | 33K chat: read cold / again, write | Long chat: read, write |
|---|---|---|---|---|---|
| 262K, int8 KV | 8,681 | 142 / 112 / 283 | 200 / 167 / 311 | 2,356 / -, 103 | |
| 262K, int8 KV, 32K cells on the card | 8,680 | 144 / 111 / 284 | 204 / 168 / 285 | 2,323 / 2,929, 114 | 200K: 3,699, 103 |
| 1M, int8 KV, 32K cells on the card (suite setup) | 7,906 | 135 / 108 / 267 | 194 / 164 / 294 | 2,459 / 3,379, 110 | 250K: 3,506, 97 |
| 262K, 8-bit keys + 4-bit values | 8,728 | 130 / 119 / 284 | 193 / 175 / 317 | 2,077 / 2,977, 123 | 200K: 3,023, 104 |

| Hard suite (thinking on, xhigh, temperature 0, 50x room, one run) | Score | Right | Writing, tok/s | coding | search | the rest |
|---|---|---|---|---|---|---|
| FROST3.5, 1M | 93.7 | 67 of 72 | 88.9 | 81.2 | 75.0 | 100 |
| UD-IQ3_S (Strata 0.2.37, 1M, 29 Dec 2026, for comparison) | 93.8 | 68 of 72 | 195 | 93.8 | 62.5 | 100 |

Wrong: bigmul, trie, rle, Tour de Volta, Zentrolite.

- In the suite each verify step took about 40 ms, in the short tests about 20 ms, with similar or better draft acceptance. Not explained. The engine warns that random reads of the word table are slow here (about 11,000 rows/s);
  the table in RAM was not tried (too little free RAM with a second model loaded).
- Start trap: with too little free RAM at start (23.2 GiB wanted, 8 of them kept free) the engine reads the experts from the disk ("experts via mmap"): 13-37 tok/s. The first 7 suite questions ran like that (`slow-start/`) and were repeated.
  `hard.sh` now waits for 34 GB of free RAM and stops if this happens.

Config: `configs/strata/qwen4-a4500-frost35-tundra031-1m.json`. Scripts: `mk.py`, `run.sh`, `hard.sh`.
