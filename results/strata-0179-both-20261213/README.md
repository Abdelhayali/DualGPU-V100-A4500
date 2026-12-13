# Strata 0.1.79 (Niko1221/Strata v0.2.30) on both cards, GSQ-RCO IQ3_XXS, speed only (2026-12-13)

Layer split A4500 + V100 (`configs/strata/qwen4-both-gsq-0179-1m.json`), 1M int8 KV, MTP 3, pictures on the A4500.
Short chats 3 runs, 512 tokens out.

| tok/s (writing / reading) | Both cards 0.1.79 | A4500 alone 0.1.79 | V100 alone 0.1.79 |
|---|---|---|---|
| Code chat | 131-140 | 239-243 | 141-152 |
| Prose chat | 84-94 | 158-159 | 103-111 |
| Technical chat | 123-125 | 222-224 | 135-139 |
| 16K prompt | 133 / 1,465 | 221 / 3,493 | 145 / 2,310 |
| 256K prompt | 101 / 1,403 | 181 / 2,687 | 73 / 1,880 |

The same two-card setup on the 0.1.77 engine did not start (its kv_stream kernel has no V100 image in this mode).
Splitting over both cards is slower than the A4500 alone. Not added.
