# NemoChonk Compact on Strata 0.2.36 (engine 0.1.87): stock, and our hybrid two-card patch ported (2026-12-21)

A4500 20 GB + V100 16 GB, temperature 0, nc_speed.py (400 tokens) and nc_prefill.py (results/nemochonk-speed-20261220).
Stock 0.2.36 refuses two cards for this model (experts 30.7 GB do not fit both) and runs on the A4500 + RAM alone.
Our hybrid patch ported to 0.2.36: kernel/patches/strata-0236-nemochonk-peer-hybrid.patch, build-nemochonk-hybrid-0236.bat.
DMTP-5 = Fast Partial-MTP draft head (NemoChonk-Nano-95B-A7B-DMTP5.strata via "nemochonk_dmtp5" in the config).
"fixed KV" = NCX_ELASTIC_KV=0 (the promotion cache for RAM experts needs the unused context rows; elastic KV leaves none).
"lenient N" = NCX_SPEC_LENIENT=N (draft acceptance margin, with cooldown and repeat guard).

| Setup | Reading 1.5K / 8K / 30K | Code | Prose | Reasoning | Short |
|---|---|---|---|---|---|
| **Before: hybrid 0.2.35, 512K (launcher default)** | 887 / 1,214 / 1,171 | 71.6 | 68.7 | 82.3 | 79.0 |
| Stock 0.2.36, 512K (A4500 + RAM) | 744 / 2,157 / 2,187 | 48-52 | 55 | 57-60 | 56-57 |
| Stock + DMTP-5 | 798 / 2,129 / 2,164 | 49-55 | 52-54 | 47 | 49-51 |
| Stock + DMTP-5 + --peer-pool | - | 51-52 | 33-34 | 58-60 | 53-67 |
| Hybrid 0.2.36, 512K | 696 / 1,193 / 1,117 | 64-67 | 58 | 77-79 | 70-73 |
| Hybrid 0.2.36 + DMTP-5, 512K | 723 / 1,145 / 1,110 | 83 | 74 | 108-116 | 102-116 |
| + fixed KV | 565 / 1,378 / 1,314 | 77-81 | 72-73 | 103-108 | 94-129 |
| + fixed KV + lenient 3 | 586 / 1,379 / 1,313 | 80-84 | 72-84 | 118-127 | 102-105 |
| + fixed KV + lenient 3 + MTP depth 2 | 572 / 1,382 / 1,349 | 88-90 | 75-77 | 111-123 | 110-112 |
| same, depth 3 | 581 / 1,380 / 1,350 | 80-82 | 75-77 | 121-127 | 106 |
| same (depth 2), 256K | 679 / 1,345 / 1,228 | 94-96 | 79-83 | 121 | 103-108 |
| same, lenient 4 | 564 / 1,360 / 1,336 | 84-92 | 80-82 | 117-122 | 123-127 |
| **256K, lenient 4, depth 2 (fastest balanced)** | 624 / 1,291 / 1,239 | 94-95 | 87-89 | 125-127 | 133-134 |
| 128K, lenient 4, depth 2 | 674 / 1,200 / 1,141 | 94 | 90-100 | 123-125 | 117-127 |
| 256K, lenient 4, depth 3 | 680 / 1,330 / 1,246 | 95-107 | 86-89 | 120 | 117-134 |
| 256K, lenient 4, --tmax 128 | 524 / 899 / 842 | 88-92 | 90-92 | 127-131 | 115-123 |
| 256K, lenient 5 | 649 / 1,303 / 1,249 | 96 | 84-89 | 106-123 | 132 |
| 256K, lenient 4, NCX_PEER_PROMOTE_MIB=1536 | 663 / 1,326 / 1,253 | 88-99 | 83-90 | 119-122 | 124-126 |

tok/s. Writing is limited by the RAM experts the CPU computes (4-8 pairs per token with drafting).

Hard suite (reasoning medium, no expert section) on "256K, lenient 4, depth 2": 45 of 52 right when the PC crashed
(WHEA 0x124, PCIe, during question 53; V100 needed a full power-off). Wrong: roman_parse and six exact-format
instructions (exactly N words / lines / items). The 0.2.35 default scored 100 (72/72). Lenient 4 is too loose:
not made the default. Logs: hard-256k-len4-medium.log; configs test-0236-*.json; raw output nc-*.txt.
