# Sparse reading of long chats (KVQSA) for Muse Glimmer 1.5 INT4 on the A4500 (2026-12-26)

Paper: arXiv 2612.38596. In a long chat every written word reads the whole conversation again in the 13 global layers. KVQSA adds a
small index per layer (222 MB, made by the authors for this model) that picks the blocks of 4 tokens worth reading.
Our own code: `kernel/patches/glimmer_kvqsa.cuh` + `strata-0241-glimmer-kvqsa-hook.patch` for the Strata 0.2.41 Muse engine
(`GLIMMER_KVQSA_DIR`, `GLIMMER_KVQSA_TOPK` chosen tokens, `GLIMMER_KVQSA_PIN` recent tokens). The authors' files are not in this repo.
Differences from the paper: one choice of blocks per writing round, and reading a prompt stays full.
Below about 16K tokens (4,096 chosen + 12,288 recent) everything is read, so the answers are the normal ones.

**Result: about 29% faster at 248K, no gain at 75K, and not shown to be as accurate as full reading. Not in the Launcher.**

## Speed

Same engine, same text, one answer of 300 tokens (`normal.txt`, `sparse.txt`; 4,096 chosen; without the length rule of our default):

| Chat | Normal | Sparse | One step |
|---|---|---|---|
| 18K | 80.8 tok/s | 83.1 tok/s | 42.2 -> 43.0 ms |
| 72K | 66.5 tok/s | 86.1 tok/s | 48.5 -> 44.1 ms |
| 141K | 65.2 tok/s | 75.9 tok/s | 55.4 -> 44.9 ms |
| 245K | 50.7 tok/s | 65.9 tok/s | 65.7 -> 45.1 ms |

Against the Launcher's current default (`muse15-int4-a4500-0241-auto-300k`), through the real server, eight answers per length,
8,192 chosen (`live-*.progress.txt`):

| Chat | Default | Sparse | One step | Reading |
|---|---|---|---|---|
| 75K | 71.5 tok/s | 72.9 tok/s | 48.9 -> 47.9 ms | 898 / 897 tok/s |
| 248K | 61.0 tok/s | **78.4 tok/s** | 60.7 -> 47.7 ms | 540 / 538 tok/s |

Card memory 19.9 GB of 20.5 at 300K (default 19.6).

## Accuracy

| Check | Normal | Sparse 4,096 | Sparse 8,192 | Sparse 16,384 |
|---|---|---|---|---|
| 12 hidden codes in 200K | 12 of 12 | 12 of 12 | - | - |
| Same best word as normal, 18K / 72K / 141K | - | 98.0 / 97.3 / 98.4% | - | - |
| 6 questions that need 10-18 notes together, 72K | 6 of 6 | **4 of 6** | 6 of 6 | 2 of 2 (only the two missed) |
| 6 such questions over 88 notes in 200K, one chat | 5 of 6 (default) | - | 4 of 6 | - |

- The two misses at 4,096: one of 14 notes not seen, and 14 similar notes put in the wrong order.
- At 200K the default missed one (a sum), sparse missed two others (an order and a count) that the default got right.
  Six questions are too few to call that a real difference, or to call sparse safe.
- `unit.txt`: the chosen blocks against a plain CPU calculation, 12 of 12 cases equal.

Scripts: `make_jobs.py`, `make_hard.py`, `run_jobs.py`, `hard_check.py`, `facts.py`, `compare.py`, `hard_live.py`, `strata_try.py`.
