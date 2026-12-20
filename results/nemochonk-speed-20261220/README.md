# NemoChonk-Nano-95B-A7B hybrid engine: reading 5x faster, writing +10-27% (2026-12-20)

Engine: Strata v0.2.35 `engine/src/nemochonk/ncx` + `kernel/patches/strata-0235-nemochonk-peer-hybrid.patch` (build: `kernel/build-nemochonk-hybrid.bat`), Compact pack, A4500 (trunk + experts) + V100 (experts) + RAM experts, 512K context, `--tmax 512`, no draft layer. Scripts: `run.sh` (start), `t2.sh` (checks + speed), `sanity.py`, `nc_prefill.py`, `nc_speed.py`; raw output `out-v*.txt`.

## Result (launcher entry `nemochonk-compact-hybrid-both-512k`)

| | Before (2026-12-19) | Now |
|---|---|---|
| Reading, 1.5K / 8K / 30K prompt, tok/s | 208 / 256 / 238 | 887 / 1,214 / 1,171 |
| Code, temperature 0, tok/s | 60.8 | 71.6 |
| Prose, temperature 0, tok/s | 59.7-61.2 | 68.7 |
| Reasoning, temperature 0, tok/s | 75.1-76.7 | 82.3 |
| Short answer, temperature 0, tok/s | 58.5-59.1 | 79.0 |
| Code / prose / reasoning, temperature 0.7, tok/s | not measured | 67-70 / 62-64 / 80-91 |
| CPU expert pairs per token | 9.3 | 1.8 |

`sanity.py` (capital, arithmetic, a function that runs, a hidden number in 3K and 12K prompts, 3-turn recall; temperature 0 and 0.7): all pass.

## What changed in the engine

1. **V100 prefill experts on the FP16 grouped kernels.** The peer card ran prefill chunks with the per-pair float kernels (no grouped scratch; PR Niko1221/Strata#10369 adds it, but its TF32 kernels do not exist below sm_80). The peer scratch is allocated and a peer below sm_80 is routed to the engine's FP16 wmma grouped kernels (`ncx_oldtc_experts.cuh`), with per-device scratch. Reading 208-256 -> 388-601 tok/s.
2. **Promotion cache for the RAM experts.** A RAM expert in use is copied to a slot on the A4500 and stays there: a decode step asks for it after the CPU answered its first use (2 per token), a prefill chunk installs the ones it routes to instead of staging them again for every chunk (that was about 1.7 GiB per 512 tokens). Slots are the tails of the KV buffers the context has not reached (5 GiB at 512K when a chat starts) plus a small dedicated block; a slot is given back before the context grows into it, least recently used first otherwise. `NCX_PEER_PROMOTE_MIB=0` turns it off, `NCX_PEER_PROMOTE_KV=0` keeps only the dedicated block. Reading -> 890-1,210 tok/s; wait for the CPU per layer 64-255 us -> 3-57 us.
3. **Sampling without copying the logits.** At temperature > 0 the engine copied 262,144 logits to the host and partial-sorted them for every token; a kernel now returns the entries within 20 x temperature of the best (same draw; a flat row falls back). Lookup / draft-layer drafts are now verified at any temperature (a draft is kept when the model's own draw is that token; before, drafting ran only at temperature 0). `NCX_SAMPLE_CPU=1`, `NCX_SPEC_GREEDY_ONLY=1` turn these off.
4. `NCX_PEER_TIME=1` prints the per-layer handshake times while serving.

## Measured and not adopted

| Test (512K) | Code | Prose | Reasoning | Note |
|---|---|---|---|---|
| Draft layer DMTP-5, every cycle, temperature 0 | 62.0 | 60.5 | 85.0 | a draft costs 6.3 ms (plain token 15-18 ms), 31-48% accepted at 0.7; takes 1.25 GiB from the experts |
| `--peer-share0 0.08` (V100 serves more of the hot experts) | 71.2 | 67.2 | 84.3 | same as 0.25 |

Per layer (us): A4500 own work 274-386, V100 experts 117-258 then idle; the A4500 trunk is the limit. Verify windows cost T1 15.3, T2 17.0, T3 19.0, T4 23.5 ms.

Others' numbers for this model (web, 2026-12-20): 2x V100 32 GB 70-74 tok/s plain, 108-117 with MTP depth 2; 2x RTX 3090 100-108 plain, 141-156 with MTP depth 2 (all experts in VRAM, another engine branch).

## Hard suite (2026-12-20, launcher entry, reasoning medium, no token limit)

| Section | Questions | Score |
|---|---|---|
| Coding | 16 | 100 |
| Reasoning | 20 | 100 |
| Instructions | 12 | 100 |
| Search | 8 | 100 |
| Agent | 6 | 100 |
| Pictures (CPU) | 8 | 100 |
| Long context | 2 | 100 |
| **Overall** | **72** | **100**, writing 71.4 tok/s, 0 cut off |

Answers ran from 590 to 48,408 tokens (coding `dijkstra_path`: 48K tokens of thinking on the tie-break rule, then right). Coding section 25 min, whole suite about 35 min. Result: `hard/nemochonk-compact-512k-v2-medium.json`, log `hard-512k-medium.log`. Leaderboard of all models: `results/leaderboard/`.
