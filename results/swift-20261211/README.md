# Swift Qwen4-35B-A3B (ukisai) GSQ-RCO IQ3_XXS — V100 16 GB alone, 1M, YaRN off

Model: https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B-GSQ-RCO-GGUF (`Swift-Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf`, sha256 f16bc2bd… matches SHA256SUMS).
Config: `configs/strata/qwen4-v100only-swift-iq3-xxs-1m.json` (Strata 0.1.77, base Q8_0 n-gram table on the SSD, base GSQ MTP drafter, pictures on).

## Hard suite, reasoning on (5x tokens) — run2.py, fresh server

| Coding | Reasoning | IFEval | Search | Agent | Vision | Long ctx | **Total** |
|---|---|---|---|---|---|---|---|
| 87.5 | 100 | 83.3 | 87.5 | 100 | 100 | 100 | **94.0** |

Failed: coding regex, sudoku; IFEval "cat in exactly 25 words", "numbers 1 to 20"; search "Zentrolite".

## Speed (tok/s)

Short chats (median of 3): code 157.5, prose 107.1, technical 139.4.

| Prompt | Writing | Reading |
|---|---|---|
| 1K | 153.5 | 879 |
| 4K | 167.1 | 1,888 |
| 16K | 163.5 | 2,285 |
| 32K | 154.2 | 2,345 |
| 64K | 153.6 | 2,303 |
| 128K | 148.8 | 2,234 |
| 256K | 143.4 | 2,037 |
| 512K | 135.5 | 1,742 |
| 1M | **server crashed (twice)** | — |

The 1M-token prompt crashed the server both times, ~12 minutes in, with no error in the log. RAM was not the cause: engine 27.7 GB, PC peak 47.8 GB of 64 GB. Up to 512K works. The first hard-suite run (run.py) hit the dead server and scored 0; run2.py restarted the server and reran it.
