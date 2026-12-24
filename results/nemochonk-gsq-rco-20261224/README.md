# NemoChonk Nano 95B: ISTA GSQ-RCO IQ3_XXS GGUF on both cards (2026-12-24)

File: `ISTA-DASLab/NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-GGUF`, `NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-IQ3_XXS.gguf`
(37.0 GB; 28 expert layers x 512 experts = 30.49 GiB of experts). Cards: RTX A4500 20 GB (main) + Tesla V100 16 GB (peer),
64 GB RAM. Drafts from the Strata `DMTP5` pack, pictures on the CPU from the Strata `Vision` pack.

## Engine

Our hybrid two-card engine (experts on both cards, the least-used ones in RAM) was built on Strata 0.2.36, which reads only
`.strata` packs. The GGUF reader with the i-quant types came after 0.2.38. So the hybrid changes were ported to the 0.2.41
NemoChonk engine: `kernel/patches/strata-0241-nemochonk-peer-hybrid.patch` (11 files), built by
`kernel/build-nemochonk-0241-hybrid.bat`. The new part: a GGUF expert is stored as two slices, so every place where the
two-card code read an expert as one range now goes through the engine's GGUF-aware reader. The unmodified 0.2.41 engine
(`kernel/build-nemochonk-0241.bat`) reads the file on one card with the rest in RAM; its own two-card switches read one
range and were not used.

Start log of the ported engine at 512K: experts 8.18 GiB on the A4500, 14.82 GiB on the V100, the 3,488 least-used (7.50
GiB) in RAM on 14 CPU threads; A4500 19.0 GiB, V100 15.4 GiB used; loads in about 7.5 minutes. The use counts started from
a copy of the Compact pack's (`compact-use.bin`): the routers of the two files are identical.

## Speed (nc_speed.py, nc_prefill.py from `../nemochonk-speed-20261220`, temperature 0, 400 tokens, two runs)

| Setup | Reading 1.5K / 8K / 30K | Code | Prose | Reasoning | Short |
|---|---|---|---|---|---|
| GSQ IQ3_XXS, 512K, no margin (`gsq-both-exact-speed.txt`) | - | 96.6 / 96.7 | 86.5 / 89.6 | 129.4 / 122.9 | 117.2 / 113.9 |
| GSQ IQ3_XXS, 512K, margin 1 (`gsq-both-speed.txt`) | 909 / 1,314 / 1,313 | 98.1 / 101.1 | 89.1 / 88.6 | 123.8 / 124.6 | 115.1 / 114.5 |
| GSQ IQ3_XXS, 256K, no margin (`gsq-both-256k-speed.txt`) | 767 / 1,341 / 1,348 | 93.4 / 90.8 | 84.9 / 87.9 | 119.9 / 120.6 | 112.8 / 115.1 |
| Compact pack, 512K, margin 1, 0.2.36 engine (the default before; its catalog numbers) | 749 / 1,631 / 1,614 | 94-106 | 93-95 | 126-135 | 117 |

tok/s. The margin adds nothing on this file, and 256K (5.0 GiB of experts in RAM instead of 7.5) is not faster.

## Accuracy test (thinking on, reasoning medium, temperature 0, EVAL_TOKEN_SCALE=50, no answer cut off)

| Setup | Right | tok/s per question | tok/s over all tokens |
|---|---|---|---|
| **GSQ IQ3_XXS, both cards, 512K, no margin** (`hard-...-exact-medium.log`) | **72 of 72 = 100** | 95.0 | 95.0 |
| GSQ IQ3_XXS, margin 1: stopped after 5 questions (`...-margin1-stopped.log`) | 4 of 5 | - | - |
| Compact pack, 256K, margin 1 (`../nemochonk-strata-0236-20261221`) | 70 of 72 = 97.0 | 113.8 | 113.9 |
| Ultra pack, 512K (`../nemochonk-strata-0236-20261221`) | 71 of 72 = 98.2 | 85.2 | 83.2 |

Per section, tok/s per question: coding 98.9, reasoning 98.7, instructions 99.3, search 98.0, agent 90.1, pictures 71.9,
long text 97.2. The miss with margin 1 was coding `bigmul` (the digits joined without reversing them); asked again without
margin it was right (`retry-bigmul/`), and right in the full run.

## In the Launcher

Kernel `strata-nemochonk-0241-hybrid`, preset `nemochonk-gsq-iq3xxs-0241-exact-512k`
(`configs/strata/nemochonk-gsq-iq3xxs-0241-exact-512k.json`), the first preset of NemoChonk; the Compact and Ultra presets stay.
Loaded through the Launcher it was ready after 451 s and answered a test question.

## Not done

The ported engine was not compared token by token with the unmodified one-card engine, and the Compact pack was not run on
it; the accuracy test is the check that the port computes the model correctly.

## Files

`base-gsq-iq3xxs-both.json` (two cards) and `base-gsq-iq3xxs-a4500.json` (one card, not run), `strata_try.py`,
`gsq-both*.progress.txt` / `*.config.json` / `*.engine.log`, `gsq-both*-speed.txt`, `hard/`, `hard-*.log`, `hard-*.live.txt`,
`retry-bigmul/`.
