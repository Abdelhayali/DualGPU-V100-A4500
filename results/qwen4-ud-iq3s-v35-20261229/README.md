# Qwen4-35B-A3B UD-IQ3_S (unsloth Dynamic v3.5, 28 Dec 2026): Strata against llama.cpp, RTX A4500 20 GB

Same model file, same Q8 n-gram table, temperature 0. Strata 0.2.37 (engine 0.1.89, the 12 newer speed switches off, MTP drafter, int8 KV, pictures on the V100);
llama.cpp 79513e8 (19 Dec 2026, our patches, no drafter, pictures on the CPU for the suite).

| Engine, setup | Context | code / prose / reasoning, tok/s | Reading a 32K chat, tok/s |
|---|---|---|---|
| Strata | 1M | 176 / 161 / 224 | 3,624 |
| llama.cpp, whole model on the card, q8_0 KV | 131K | 81 / 82 / 82 | 1,102 |
| llama.cpp, whole model on the card, q4_0 KV | 262K | 79 / 78 / 78 | 829 |
| llama.cpp, 3 layers' experts in RAM, q4_0 KV | 512K | 37 / 37 / 37 (one round) | not measured |
| llama.cpp, 12 layers' experts in RAM, q4_0 KV | 1M | 21 / 20 / 21 (one round) | not measured |
| llama.cpp, automatic --fit, q8_0 KV | 1M | 10 / 10 / 11 | 166 |

Strata at 1M with a long chat: 250K read 2,974 / write 132 tok/s; 900K read 1,713 / write 98 tok/s. llama.cpp (262K setup) with a 230K chat: read 771 / write 58 tok/s.

| Hard suite (thinking on, xhigh, 50x room, one run each) | Score | Right | Writing, tok/s | coding | instructions | search | reasoning, agent, pictures, long text |
|---|---|---|---|---|---|---|---|
| Strata, 1M, int8 KV | 93.8 | 68 of 72 | 195 | 93.8 | 100 | 62.5 | 100 |
| llama.cpp, 131K, q8_0 KV | 89.6 | 64 of 72 | 76 | 81.2 | 83.3 | 62.5 | 100 |

Wrong in both: regex, Zentrolite, directeur sportif. Only Strata: Tour de Volta winner. Only llama.cpp: edit (looped to the 102,400-token limit; Strata needed 42,383 tokens),
rle, cat in 25 words, river sentence, Aurora X9. One run per engine: a few questions' difference does not prove one engine more accurate.

Scripts: `run.sh` (convert, load, speed), `llama.sh`, `llama-sweep.sh`, `llama-hard.sh`, `hard.sh`. Config: `configs/strata/qwen4-a4500-ud-iq3s-v35-0237-exact-1m.json`.
