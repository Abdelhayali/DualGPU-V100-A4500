# Maya v1.2.15 on the V100 alone, speed only (2026-12-13)

Built from mw00/project-maya v1.2.15 (18d61f4) for sm_70 (`kernel/build-maya7.bat`). GSQ-RCO IQ3_XXS GGUF, 300K context,
q8 KV, n-gram table from the SSD, drafting auto (no external MTP file: the Q8_0 drafter was deleted). Same tests as
maya-1.2.10/gguf.py: 400-token answers twice, then an 8K prompt. v1.2.10 rerun with identical settings.

| tok/s | Maya 1.2.15 | Maya 1.2.10 | Strata on the V100 (in use) |
|---|---|---|---|
| Code, 1st / 2nd run | 62.5 / 83.8 | 60.1 / 64.4 | 163-194 |
| Prose, 1st / 2nd run | 60.3 / 82.9 | 42.1 / 56.3 | 95-103 |
| 8K prompt reading | 691 | 146 | ~2,300 |

Faster than 1.2.10 (prompt reading 4.7x), still 2-3x slower than Strata. Not added.
