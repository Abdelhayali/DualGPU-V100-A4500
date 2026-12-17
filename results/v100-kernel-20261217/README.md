# V100 kernel work: where a decode window's time goes, and the first speed-ups (2026-12-17)

Goal: Qwen4-35B-A3B on the V100 16 GB at 250+ tok/s with high accuracy. Engine: Strata lab-8860 (our CUDA 12.9 build), DFlash2
drafter, KV int8, 1M context. Scripts: `prof.py` (starts the engine directly on the V100 with its timers), `mkcfg.py` (variants).
Speeds are the second run of each prompt (512 tokens, short prompt).

## Profile (engine timers on: STRATA_DECODE_TIMING, STRATA_VERIFY_PROFILE)

| | Q3_K_XXS | IQ3_XXS |
|---|---|---|
| ms per window (code) | 25.5 | 29.5 |
| of that: drafter | 1.4 | 1.4 |
| of that: verify (GPU) | 21.5 | 25.3 |
| tokens kept per window (code / prose) | 5.39 / 1.73 | 5.17 / 1.67 |
| 1-token window / 8-token window | 22 / 37 ms | 25 / 44 ms |

The fixed cost of a verify window dominates: one token costs 16-25 ms, each extra token about 1.5-2.5 ms. Prose keeps only
1.7 tokens per window (216 of 425 drafts accepted), which is why prose is half the speed of code.

## Settings (no kernel change), tok/s code / prose / technical

| Setup | Q3_K_XXS | IQ3_XXS |
|---|---|---|
| launcher preset today, pictures on the V100, timers on | 211 / 101 / 162 | 176 / 86 / 142 |
| pictures off the V100, timers on | 239 / 108 / 181 | 205 / 100 / 165 |
| pictures off, --kv-resident 16384, timers on | | 210 / 101 / 169 (8,895 slots) |
| pictures off, timers off (n-base) | 263 / 123 / 203 | |
| + STRATA_VERIFY_DEVICE_PLAN=1 | 132-236 / 115 / 200 (unstable, dropped) | |
| + STRATA_VERIFY_DEVICE_HITS=1, --pcie-frac 0 | 252 / 123 / 202 | |
| + STRATA_FUSE_WAIT=2 | 268 / 125 / 205 | |
| + STRATA_QFUSE=1 | 266 / 128 / 208 | |
| + STRATA_QIL=1 | 264 / 125 / 205 | |
| **+ --kv-resident 16384 --expert-cache 10240 (10,217 of 10,240 experts on the card)** | **272 / 126 / 205** | |
| --spec 12, --draft-conf 0.25, no --deterministic | no change | |

A picture model on the V100 costs ~6 ms per window (1-token window 22 -> 16 ms) and 1,400 expert slots.

## Launcher: `strata-lab-dflash2-q3kxxs-v100-maxspeed-1m` (V100 MAX SPEED)

`configs/strata/qwen4-v100-lab8860-dflash2-q3-k-xxs-maxspeed-1m.json`: text on the V100, pictures on the A4500,
--kv-resident 16384 --expert-cache 10240 (10,203 slots from the launcher). From the launcher: 273-275 code / 122-126 prose /
208 technical tok/s.
