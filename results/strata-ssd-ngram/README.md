# N-gram table in RAM vs on the SSD (--ple-io direct)

Qwen4 GSQ-RCO IQ3_XXS, V100 alone, 1M context, deterministic. Same prompts, server restarted between runs.

| case | RAM: prefill t/s | RAM: gen t/s | SSD: prefill t/s | SSD: gen t/s |
|---|---|---|---|---|
| short-gen-1 (32 tok in) | 142.2 | 117.9 | 108.0 | 109.3 |
| short-gen-2 (42 tok in) | 194.8 | 163.1 | 165.4 | 158.0 |
| prefill-4k (2912 tok in) | 1514.4 | 118.5 | 1849.7 | 119.7 |
| prefill-16k (11553 tok in) | 2303.2 | 149.1 | 2323.9 | 146.3 |

System RAM used: 57.0 GiB (RAM) vs 37.9 GiB (SSD). Strata working set 45.9 vs 26.1 GiB.
