# Mistral 5 Nano (NemoChonk-Nano-95B-A7B) Maya-M on V100 16 GB + A4500 20 GB, Maya 1.2.24 (2026-12-18)

Model: `peasantsmith/NemoChonk-Nano-95B-A7B-Preview-Maya-GGUF` Maya-M (IQ3_S experts, 42.8 GiB, built-in MTP), rev 967c2a7.
Engine: mw00/project-maya v1.2.24 (9cd7aec), `maya-nemochonk` only, sm_70 + sm_86 (`kernel/build-maya8-nemochonk.bat`).
Setup: both cards, auto layer split (V100 17 layers / A4500 23 layers), 262K context, q8 KV, drafting auto (MTP),
thinking high. Config: `maya-nemochonk-maya-m.json`. 64 GB RAM, Windows 11.

Experts: 9,900 of 14,336 in VRAM, 4,436 on the CPU (AVX2, 14 threads).

| Run | RAM setting | Lowest free RAM | Result |
|---|---|---|---|
| 1 | default (pinned RAM tier) | 0.4 GB after load | stopped before any test (freeze risk) |
| 2 | `--ram-gb 14` | under 4 GB while loading | stopped by the RAM guard |
| 3 | `MAYA_NC_MMAP_EXPERTS=1 MAYA_NC_CPU_MOE=1` (file cache) | 11 GB after load, 0.9 GB during answers | two answers, then stopped |

| Test (run 3) | Speed (tok/s) | Prompt reading | Draft accepted | Expert cache hit |
|---|---|---|---|---|
| Code, 1,119 tokens | 7.5 | 1.9 tok/s (43 tokens) | 319 / 473 | |
| Prose, 2,000 tokens | 12.5 | 4.0 tok/s | 1,011 / 1,743 | 72.1% |
| Code, second time | about 4 (stopped at 805 tokens) | | | |

8K prompt reading and the 40-question benchmark were not run. For comparison: Qwen4 Q3_K_XXS on the V100 alone (Strata lab) 297 tok/s.

Not usable on this PC: the 4,436 experts outside the cards run on the CPU, and RAM runs out.
