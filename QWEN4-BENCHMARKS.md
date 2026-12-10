# Qwen4-35B-A3B on Strata 0.1.77: benchmark table

All runs: Strata v0.2.29 / Qwen4 engine 0.1.77, **1M context (1,048,576)**, int8 KV (32K cells in VRAM), MTP `--spec 3`,
**YaRN off** (Qwen4 is native 1M; `--rope-scaling yarn --rope-scale 4` cut coding, see [Niko1221/Strata#9264](https://github.com/Niko1221/Strata/issues/9264)).
Hard suite: reasoning on, 5x token budget, temperature 0. Each row links its exact config.

## Scores (reasoning on)

| GPU | Quantization | Context | Coding | Reasoning | IFEval | Search | Agent | Vision | Longctx | **Total** |
|---|---|---|---|---|---|---|---|---|---|---|
| RTX A4500 20 GB (pictures on V100) | [UD-Q4_K_XL](configs/strata/qwen4-a4500-ud-q4kxl-0177-1m.json) | 1M | running | running | running | running | running | running | running | running |
| RTX A4500 20 GB (pictures on V100) | [GSQ-RCO IQ3_XXS](configs/strata/qwen4-a4500-gsq-rco-iq3-xxs-1m.json) | 1M | running | running | running | running | running | running | running | running |
| Tesla V100 16 GB alone | [UD-Q4_K_XL](configs/strata/qwen4-v100only-ud-q4kxl-0177-1m.json) | 1M | running | running | running | running | running | running | running | running |
| Tesla V100 16 GB alone | [GSQ-RCO IQ3_XXS](configs/strata/qwen4-v100only-gsq-rco-iq3-xxs-1m.json) | 1M | running | running | running | running | running | running | running | running |

## Speed

Short chats: median generation tok/s (code / prose / technical). Prompt sweep: prefill t/s / generation tok/s at each prompt size.

| GPU | Quantization | Context | Short chats code / prose / tech | 1K | 16K | 128K | 512K | 1000K |
|---|---|---|---|---|---|---|---|---|
| RTX A4500 20 GB (pictures on V100) | [UD-Q4_K_XL](configs/strata/qwen4-a4500-ud-q4kxl-0177-1m.json) | 1M | running | running | running | running | running | running |
| RTX A4500 20 GB (pictures on V100) | [GSQ-RCO IQ3_XXS](configs/strata/qwen4-a4500-gsq-rco-iq3-xxs-1m.json) | 1M | running | running | running | running | running | running |
| Tesla V100 16 GB alone | [UD-Q4_K_XL](configs/strata/qwen4-v100only-ud-q4kxl-0177-1m.json) | 1M | running | running | running | running | running | running |
| Tesla V100 16 GB alone | [GSQ-RCO IQ3_XXS](configs/strata/qwen4-v100only-gsq-rco-iq3-xxs-1m.json) | 1M | 149 / 106 / 135 | 816 / 131 | 2,166 / 154 | 2,170 / 145 | 1,695 / 131 | running |

Raw data: [results/noyarn-1m-20261210](results/noyarn-1m-20261210) (metrics.jsonl per setup, hard/*.json per suite run).
