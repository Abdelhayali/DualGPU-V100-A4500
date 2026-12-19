# NemoChonk-Nano-95B-A7B on Strata 0.2.35 — both cards with our hybrid engine build

- Model: `strata-engine/NemoChonk-Nano-95B-A7B-Preview-Strata` → Compact pack (35.53 GiB), DMTP-5 draft layer (1.0 GiB), Vision (1.6 GiB, not used yet).
- Official engines: `strata-nemochonk-0.1.85` CUDA 13 (A4500) and CUDA 12 (V100 + A4500), Control 0.1.85 server (`kernel/strata-control-0185`).
- Our engine: Strata v0.2.35 `engine/src/nemochonk` built with CUDA 12.9 for sm_70 + sm_86 (`kernel/build-nemochonk-hybrid.bat`) with `kernel/patches/strata-0235-nemochonk-peer-hybrid.patch`.

## The engine change

The official two-card mode (`--peer-device 1`) refuses to start when the experts (30.72 GiB) do not fit on both cards (room 26 GiB). The patch:

1. **Hybrid plan**: the coldest experts stay in host RAM (owner 2) until the rest fits; the two-card planner places the rest by heat.
2. **CPU experts on the direct path**: a host thread reads the cards' pinned mailbox, computes the RAM experts' pairs with the engine's own CPU kernels (AVX2) and publishes them; the combine kernel waits for it. The graph-captured two-card decode stays on.
3. **Real-use profile** (`NCX_PEER_HEAT=<file>`): the engine counts every routed pick and saves it; the next start ranks coldness by these counts instead of the pack's prior (CPU picks per token 20-28 → 1.4).
4. Room for `--dmtp5` in the hybrid memory plan; draft counters in the log; an optional acceptance margin for DMTP-5 drafts (`NCX_SPEC_LENIENT`, with a cooldown and a 4-token repeat guard).

## Speed (64K context, temperature 0, nc_speed.py, tok/s)

| Setup | Code | Prose | Reasoning | Short |
|---|---|---|---|---|
| Official engine, A4500 alone (69% of experts in RAM) | 20.0 | 20.2-20.7 | 21.9-22.4 | 20.2-20.8 |
| Official engine, both cards | does not start (experts 30.72 GiB, room 26.0) | | | |
| Hybrid v1, both cards, slow path | 18.7-21.4 | 14.3-21.6 | 15.1-23.3 | 17.0-27.6 |
| Hybrid v3, fast path, pack's prior | 56.7-57.8 | 49.0-49.7 | 61.5-62.7 | 71.7-73.6 |
| + real-use profile | 63.6-69.5 | 66.2-68.9 | 81.7-87.8 | 77.3-81.1 |
| **+ `--tmax 128` and 1.5% margin (launcher entry)** | **69-77** | **70-73** | **87-96** | **80-84** |
| + DMTP-5, exact (forced on every cycle) | 71.5-74.5 | 69.2-70.1 | 88.6-90.3 | 86.8-92.5 |
| + DMTP-5, margin 2 + guards | 80.5-81.5 | 76.4-76.9 | 94.1-95.6 | 96.4-103.4 |
| + DMTP-5, margin 3 + guards | 79.3-80.6 | 77.8-78.7 | 97.8-104.6 | 95.3-98.0 |

Split of the hot experts between the cards (`--peer-share0`, A4500 share): 0.15 → code 76.5-76.9 / reasoning 87.5-88.1; 0.25 (default) → 73 / 87-88; 0.5 → 73.5 / 81.5; 0.7 → 74.2 / 91.9. No clear winner; the default is kept.

DMTP-5 drafts one token per cycle here; exact acceptance 48-69%, margin 3 lets 45-87% through. The official engine leaves DMTP-5 off on this card class and drafts only at temperature 0.

Hard suite: not run yet (planned at 300K: no draft layer, and DMTP-5 with a margin).

## Context: 300K and 512K (temperature 0, tok/s)

| Setup | Context | Code | Prose | Reasoning | Short | Experts in RAM |
|---|---|---|---|---|---|---|
| No draft layer | 64K | 69-77 | 70-73 | 87-96 | 80-84 | 3.3 GiB |
| No draft layer | 300K | 75.0 | 71.3 | 86.6 | 84.1 | 5.6 GiB |
| **No draft layer (launcher default)** | **512K** | **71.9** | **70.7** | **84.9** | **75.4** | 7.6 GiB |
| DMTP-5, margin 3 + guards | 300K | 78.3 | 77.2 | 98.4 | 71.1 | 6.8 GiB |
| DMTP-5, margin 3 + guards | 512K | 71.1 | 65.2 | 87.9 | 83.1 | 8.9 GiB |

At 512K the draft layer's 1.25 GiB pushes another 1.2 GiB of experts to RAM and cancels its gain, so the launcher entries have no draft layer.

Hard suite at 512K (no draft layer, vision on the CPU): stopped. At `xhigh` (the server maps it to NemoChonk's `max`) the coding answers took 6,941 / 13,577 / 31,139+ tokens at 57 / 58 / 49 tok/s; a rerun at `medium` (mapped to `high`) was stopped before its first answer.

Launcher: `nemochonk-compact-hybrid-both-512k` (default, pictures on the CPU) and `nemochonk-compact-hybrid-both-64k`.

## Prompt reading (prefill) and pictures in tool results

The hybrid engine computed the RAM experts on the CPU for prompt chunks too; in a HomeAI agent chat it read prompts at 76-128 tok/s. Now chunks of >= 16 rows copy the RAM experts they route to into a 192 MiB staging buffer on the A4500 (`NCX_PEER_STAGE_MIB`) and run them with the same expert kernels. 512K, tok/s (nc_prefill.py, nc_speed.py, pf-test-512k.txt):

| Prefill batch (`--tmax`) | 1.5K prompt | 8K prompt | 30K prompt | Code | Prose | Reasoning | Short |
|---|---|---|---|---|---|---|---|
| 128 | 164 | 189 | 165 | 28.8 | 35.4 | 39.2 | 23.2 |
| **512 (launcher)** | **208** | **256** | **238** | **61.1** | **60.2** | **75.1** | **62.1** |

Writing is lower than the earlier 512K test (code 71.9) and much lower with batch 128; not explained yet (the A4500 has about 0.3 GiB free with the staging buffer).

A picture a tool returned (HomeAI reading a screenshot) failed with HTTP 400 "prompt (833,439 tokens) leaves no room": the NemoChonk template wrote a tool result with parts as `tojson`, base64 included. The template (`serve-tokenizer/chat_template.jinja` and the Control's bundled `data/nemochonk-chat_template.jinja`, copy in `kernel/patches/strata-control-0185/`) now writes text and one `[IMG]` per picture, as for a user message.

## Pictures in chats (2026-12-20)

The engine now expands the one `[IMG]` per picture that the server writes into the picture's full layout (rows of `[IMG]`, `[IMG_BREAK]`, `[IMG_END]`), and it keeps the prompt cache for chats with pictures: each picture token is keyed by the picture's bytes and its place, so a cached prefix only matches the same pictures in the same places. Encoded pictures are kept too (32, by file bytes), so a later step does not encode them again on the CPU.

`pic_cache_test.py` (picture in a tool result, then two follow-ups, 512K launcher entry, temperature 0):

| Step | Time | Writing tok/s | Answer |
|---|---|---|---|
| 1 (picture encoded on the CPU) | 14.2 s | 46.4 | red square left, blue circle right |
| 2 | 1.0 s | 50.0 | red square |
| 3 | 1.2 s | 49.0 | blue |

Before: the picture failed (`image_token_count 2 placeholders vs 2668`), and every step of a chat with a picture read the whole chat again.
