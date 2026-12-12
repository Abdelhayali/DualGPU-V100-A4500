# Strata engine 0.1.79 (Niko1221/Strata v0.2.30), speed test

CUDA 12 Windows build (archs include sm_70), GSQ-RCO IQ3_XXS, same settings as our 0.1.77 configs (MTP, KV int8, 1M, pictures on). Short chats: 3 runs each, 512 tokens out.

| Test (tok/s writing / reading) | V100 alone 0.1.79 | V100 old 0.1.77 | A4500 0.1.79 | A4500 old 0.1.77 | A4500 lab-8860 |
|---|---|---|---|---|---|
| Code chat | 141-152 | ~150 | 239-243 | 227-235 | 241-242 |
| Prose chat | 103-111 | ~105 | 158-159 | 148-155 | 156-160 |
| Technical chat | 135-139 | ~140 | 222-224 | 214-219 | 220-228 |
| 16K prompt | 145 / 2,310 | - | 221 / 3,493 | 211 / 3,220 | 219 / 3,479 |
| 256K prompt | 73 / 1,880 | 143 / 1,966 | 181 / 2,687 | 178 / 2,611 | 173 / 2,736 |

V100: no faster than 0.1.77, and the 256K writing speed halved (one run). A4500: same as the lab-8860 engine we use. Not added to the launcher.
