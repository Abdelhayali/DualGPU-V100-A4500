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

## All experts on the card: the zero-doorbell graph (Q3_K_XXS)

`--kv-resident 16384 --expert-cache 10240 --vram-reserve-mib 450` fits all 10,240 experts (9.82 GiB), and the engine then runs
the verify window with no host wait per layer ("100% VRAM resident: zero-doorbell graph"). 424-478 MiB of the card stay free.

| Q3_K_XXS, V100 | code | prose | technical | 15K | 61K | 244K |
|---|---|---|---|---|---|---|
| kv 32768, 9,561 slots | 264 | 124 | 202 | 225 | 213 | 176 |
| kv 24576, 10,132 slots | | | | 224 | 213 | 176 |
| kv 16384, 10,217 slots | 272 | 126 | 205 | 221 | 215 | 177 |
| kv 12288, 10,240 slots (zero-doorbell) | 287 | 152 | 228 | 245 | 225 | 188 |
| **kv 16384 + reserve 450, 10,240 slots (zero-doorbell)** | **287** | **154** | **229** | **261** | **235** | **200** |
| same, from the launcher (pictures on the A4500) | 293-297 | 150-155 | 230-233 | 259 | 233 | 195 |

Hard suite from the launcher, reasoning on: **97.0** (coding 87.5: knapsack, rle; instructions 91.7; search 100; rest 100),
204 tok/s avg. With 10,203 slots (doorbell graph) the same preset scored 94.4 (coding 93.8: regex; search 75).

## IQ3_XXS and Q4_K_S on the V100 (pictures off the V100, timers off)

| Setup | code | prose | technical | slots |
|---|---|---|---|---|
| IQ3_XXS, kv 32768 | 225 | 115 | 182 | 8,747 |
| IQ3_XXS, kv 16384, cache max | 242 | 119 | 192 | 9,328 |
| IQ3_XXS, kv 8192, cache max | 245 | 119 | 194 | 9,400 |
| IQ3_XXS, kv 16384, reserve 450 (197 MiB free: too tight) | 247 | 120 | 197 | 9,550 |
| Q4_K_S (BF16 table), kv 32768 | 148 | 88 | 124 | 5,898 |
| Q4_K_S, kv 16384, cache max | 161 | 90 | 122 | 6,312 |
| Q4_K_S, kv 8192, cache max | 163 | 90 | 135 | 6,364 |

IQ3_XXS at 9,550 slots fetches only 0.06 experts per layer-window over PCIe; it is 690 slots short of the zero-doorbell graph.
Q4_K_S fetches 2.35 experts per layer-window and waits 14.5 of 35.3 ms per window for them (PCIe).

## Single card: pictures on the CPU (the Reddit post's setup, `reddit-post.md`)

`var/q3k-maxspeed-cpuvision.json` (the MAX SPEED config with a vision section without "gpu"): 295-297 code / 150-155 prose /
231-235 technical tok/s, zero-doorbell graph. Hard suite without long context: coding 87.5, reasoning 100, instructions 91.7,
search 100, agent 100, vision 100 (50 s on the CPU, 14 threads, against 24 s on the A4500): the same as from the launcher.

## Q4_K_S: missed experts on the CPU (no --deterministic), IQ3_XXS: more tries

| Setup (pictures off the V100, timers off) | code | prose | technical | slots |
|---|---|---|---|---|
| Q4_K_S, kv 16384, reserve 600, deterministic | 162 | 93 | 125 | 6,376 |
| + learned expert profile (16 mixed prompts) | 162 | 93 | 125 | 6,376 |
| **Q4_K_S, no --deterministic (PCIe share chosen by the engine)** | **210** | 98 | 176 | 6,376 |
| Q4_K_S, no --deterministic, --pcie-frac 0 | 210 | 103 | 165 | 6,376 |
| Q4_K_S, no --deterministic, --pcie-frac 0.5 | 190 | 100 | 161 | 6,376 |
| IQ3_XXS, kv 16384, reserve 600 (348 MiB free) | 244 | 119 | 195 | 9,417 |
| IQ3_XXS, same + STRATA_VERIFY_DEVICE_PLAN=1 (two runs) | 233 / 235 | 117 / 116 | 188 / 206 | 9,417 |

With --deterministic every missed expert is uploaded to the GPU over PCIe; without it the CPU computes them from RAM.

## The three V100 MAX SPEED launcher presets (text on the V100, pictures on the A4500, 1M), measured from the launcher

| Preset | Model | code / prose / technical | 15K / 61K / 244K | Hard suite | Failed |
|---|---|---|---|---|---|
| `strata-lab-dflash2-q3kxxs-v100-maxspeed-1m` | Q3_K_XXS | 295 / 153 / 231 | 259 / 233 / 195 | **97.0** (coding 87.5) | knapsack, rle; 1 instruction |
| `strata-lab-dflash2-iq3xxs-v100-maxspeed-1m` | IQ3_XXS | 243 / 119 / 196 | 208 / 197 / 174 | 94.4 (coding 93.8) | sudoku; 1 instruction; 1 search; 1 vision |
| `strata-lab-dflash2-q4ks-v100-maxspeed-1m` | Q4_K_S + BF16 table, not deterministic | 204 / 104 / 164 | 186 / 186 / 150 | 92.6 (coding 81.2) | bigmul, sudoku, rle; 1 instruction; 2 search |

IQ3_XXS memory tries that did not help: kv 4096 + reserve 450 (9,660 slots, 197 MiB free) 244-247 code; kv 2048 + reserve 350 +
--prefill 1024 (9,748 slots, 97 MiB free) 190 code. All 10,240 IQ3_XXS experts (11.28 GiB) do not fit beside the rest.
Script: `finalize.py` (loads a preset through the launcher, speed, long prompts, hard suite).

## Where the card's memory goes, and IQ3_XXS with all experts on the card at 512K

`vram_map.py` stamps each engine log line with the card's used memory (`M-iq3.vram.txt`). IQ3_XXS, 1M, kv-resident 16384:
context + dense weights + HC 2.4 GiB, **the session (K/V slots + per-cell tables for 1M cells) 1.8 GiB**, head 0.65 GiB,
expert cache 10.4 GiB, the rest 0.5 GiB. The per-cell tables scale with --max-context: the QSA index is
(max_cells / 4) rows x idx_dim floats per QSA layer (about 1.3 GiB at 1M) and the RoPE table 256 MiB at 1M.

| IQ3_XXS, V100, pictures off, kv 16384 | code | prose | technical | slots | graph |
|---|---|---|---|---|---|
| 1M, reserve 600 | 244 | 119 | 195 | 9,417 | doorbell |
| 1M, STRATA_ROPE_TABLE_SKIP=1 | 247 | 120 | 197 | 9,644 | doorbell |
| 512K | 249 | 119 | 197 | 10,112 | doorbell |
| 256K | 268 | 141 | 223 | 10,240 | zero-doorbell |
| **512K, STRATA_ROPE_TABLE_SKIP=1, reserve 540** | **266-276** | **137-141** | **223-226** | **10,240** | **zero-doorbell** |

Launcher preset `strata-lab-dflash2-iq3xxs-v100-maxspeed-512k`: 266 / 141 / 224 tok/s, 15K 242, 61K 221, 244K 184; hard suite
94.9 (coding 93.8: roman_parse; instructions 83.3; search 87.5; rest 100).

## Smaller per-cell tables on Q4_K_S and Q3_K_XXS (STRATA_ROPE_TABLE_SKIP=1, kv 16384)

| Setup (pictures off the V100, timers off) | code | prose | technical | slots | free |
|---|---|---|---|---|---|
| Q4_K_S, no --deterministic, 1M | 206 | 104 | 166 | 6,538 | 341 MiB |
| Q4_K_S, no --deterministic, 512K | 211 | 111 | 174 | 6,954 | 342 MiB |
| Q4_K_S, no --deterministic, 256K | 211 | 101 | 157 | 7,163 | 345 MiB |
| Q3_K_XXS, 1M, reserve 450 | 292 | 155 | 236 | 10,240 | 694 MiB |
| Q3_K_XXS, 1M, kv 32768 | 287 | 153 | 230 | 10,240 | 528 MiB |
| Q3_K_XXS, 512K, reserve 600 | 284 | 152 | 229 | 10,240 | 1,354 MiB |

Q4_K_S at 256K with timers: 27.1 ms per window, of it 5.4 ms CPU experts (1.36 per layer-window) and 0.30 experts per
layer-window over PCIe. Its experts (about 15.8 GiB) cannot all fit, so a smaller context gains little.
Q3_K_XXS long prompts (15K / 61K / 244K): 260 / 239 / 199 at 1M with the table skipped, 245 / 232 / 188 with kv 32768,
249 / 221 / 199 at 512K: no gain from a smaller context, the table skip only frees 256 MiB of the card.

Public package for other V100 owners: https://github.com/Abdelhayali/v100_qwen4_35 (engine bundle as a release, prepare.py, run.py).

## Old hard suite at xhigh, no answer cut off, pictures on the second card (2026-12-17)

Speed is the best code-prompt run. Reasoning, agent, vision and long context are 100 in every run; no answer was cut off.

| Card | File | Drafter, engine | Context | Code tok/s | Coding | Instructions | Search | Overall |
|---|---|---|---|---|---|---|---|---|
| A4500 | IQ3_XXS | DFlash2 0.7, 0.2.33 + RTX 30 switch | 1M | 324 | 81.2 | 83.3 | 87.5 | 93.1 |
| A4500 | Q3_K_XXS | DFlash2 0.7, 0.2.33 + RTX 30 switch | 1M | 306 | 87.5 | 91.7 | 87.5 | 95.2 |
| A4500 | IQ3_XXS | MTP 4 + 4-bit, 0.2.33 + RTX 30 switch | 1M | 295 | 87.5 | 83.3 | 87.5 | 94.0 |
| A4500 | IQ3_XXS | MTP 4 + 4-bit, lab | 1M | 276 | 87.5 | 83.3 | 87.5 | 94.0 |
| A4500 | Q4_K_S | DFlash2 0.7, 0.2.33 + RTX 30 switch | 1M | 220 | 81.2 | 100 | 75.0 | 93.7 |
| V100 | Q3_K_XXS | DFlash2, lab | 1M | 294 | 75.0 | 91.7 | 87.5 | 93.5 |
| V100 | Q3_K_XXS | DFlash2, 0.2.33 | 1M | 295 | 75.0 | 91.7 | 87.5 | 93.5 |
| V100 | IQ3_XXS | DFlash2, lab | 512K | 274 | 75.0 | 75.0 | 75.0 | 89.3 |
| V100 | IQ3_XXS | DFlash2, lab | 1M | 237 | 93.8 | 83.3 | 87.5 | 94.9 |
| V100 | Q4_K_S | DFlash2, lab, not deterministic | 1M | 196 | 75.0 | 100 | 75.0 | 92.9 |

Notes:
- IQ3_XXS at 512K and at 1M are the same weights and scored 89.3 and 94.9, so about 5 points is spread on this suite. It does not rank these setups.
- Coding is 16 tasks, one attempt each (6.25 points per task). At xhigh the V100 Q3_K_XXS run fails regex, intervals, edit and rle; at the default effort the same setup failed one or two (87.5-93.8). On `edit` it reasoned for 77,186 tokens and still returned a wrong answer. 12/16 against 15/16 is not a significant difference.
- The lab engine and 0.2.33 give the same answers on the V100 (same failed tasks, same token counts).
- Launcher option "Qwen4 A4500" (`configs/qwen4-a4500.json`): first entry loaded from the launcher wrote 320-327 code / 140-153 prose / 267-278 technical tok/s.

Files: `hard/hard-X-*.json`, `batchX.log`.

## 40-question benchmark (tools/eval/bench3, items40.jsonl), xhigh, no time or token limit (2026-12-17/18)

Used as an engine check: the same file should score the same on every setup. No answer was cut off.

| Setup | Context | Code tok/s | tok/s in the run | Score | 95% interval | Minutes |
|---|---|---|---|---|---|---|
| V100 IQ3_XXS, DFlash2, lab | 1M | 237 | 206 | 77.5 | 62.5-87.7 | 12.8 |
| V100 IQ3_XXS, DFlash2, lab | 512K | 274 | 208 | 77.5 | 62.5-87.7 | 12.7 |
| V100 Q4_K_S, DFlash2, lab, not deterministic | 1M | 202 | 195 | 75.0 | 59.8-85.8 | 14.6 |
| V100 Q3_K_XXS, DFlash2, 0.2.33 | 1M | 295 | 231 | 72.5 | 57.2-83.9 | 14.3 |
| A4500 IQ3_XXS, MTP 4 + 4-bit, lab | 1M | 272 | 234 | 75.0 | 59.8-85.8 | 12.2 |
| A4500 IQ3_XXS, MTP 4 + 4-bit, 0.2.33 + RTX 30 switch | 1M | 295 | 255 | 75.0 | 59.8-85.8 | 11.3 |
| A4500 Q4_K_S, DFlash2 0.7, 0.2.33 + RTX 30 switch | 1M | 237 | 234 | 70.0 | 54.6-81.9 | 11.3 |
| A4500 IQ3_XXS, DFlash2 0.7, 0.2.33 + RTX 30 switch | 1M | 324 | 295 | 65.0 | 49.5-77.9 | 8.9 |

- V100: IQ3_XXS at 512K and 1M give the same 31 right answers. Three files land at 72.5-77.5.
- A4500 with MTP: the lab engine and 0.2.33 + RTX 30 switch give the same answers on all 40 questions and the same token count
  (160,705). The new engine and the switch change nothing but speed (+8% on code).
- A4500 with DFlash2 at --draft-conf 0.7: both files score 20% on state tracking (60-80% everywhere else). IQ3_XXS: 65.0 against
  75.0 with MTP on the same engine (6 questions lost, 2 won, p = 0.29) and 77.5 on the V100 (6 lost, 1 won, p = 0.125). Not proven
  with 40 questions, but the same direction on both files; DFlash2 on the A4500 also changed coding answers on 2026-12-12.

Files: `tools/eval/bench3/results/T40-*.jsonl`, `batchT.log`, `batchT2.log`.
