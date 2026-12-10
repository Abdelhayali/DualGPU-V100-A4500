# 2026-12-10: Uncensored AD-IQ4_XS (A4500) and GSQ-RCO IQ3_XXS (V100 alone, 256K) on Strata

Short chats: 3 rounds, medians. Sweep: fresh prompt per size (sweep-20261209-v100/run.py), 512 out. Hard suite reasoning on, 5x tokens.

| | Uncensored AD-IQ4_XS, strata-iq4xs-a4500-512k | GSQ-RCO IQ3_XXS, V100 alone, 256K |
|---|---|---|
| code / prose / technical | 84 / 68 / 82 (best 108) | 160 / 101 / 135 (best 162) |
| 1K prompt (prefill / gen) | 1,102 / 82.5 | 874 / 142.2 |
| 4K | 2,152 / 105.9 | 1,583 / 155.9 |
| 16K | 2,544 / 116.7 | 2,160 / 161.0 |
| 32K | 2,562 / 111.9 | 2,216 / 152.0 |
| 64K | 2,522 / 117.8 | 2,178 / 140.0 |
| 128K | 2,456 / 112.7 | 2,118 / 143.1 |
| 256K / 250K | 2,212 / 109.7 | 1,954 / 139.0 |
| 500K | 1,850 / 101.9 | - |
| hard suite (on) | **95.2** (coding 87.5, ifeval 91.7, search 87.5, rest 100), gen 110.7 | **91.4** (coding 68.8, ifeval 83.3, search 87.5, rest 100), gen 150.2 |

Catalog before: uncensored 119-155 tok/s, 2,663 t/s, 98.2 on; GSQ V100 alone at 1M: 88.4 on.
