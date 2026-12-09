# Clean prefill / generation sweep, 1K to 1M (2026-12-09)

Model: Qwen4-35B-A3B, preset `strata-gsq-iq3-xxs-a4500-1m` (kernel strata-q4-0177), RTX A4500.
Every prompt starts with a fresh random id, so nothing is reused from cache:
prefill covers the whole prompt. 512 generated tokens each (MTP speculation on, as in normal use).
Script: `sweep.py`; raw rows: `metrics.jsonl`.

| Prompt | Tokens | Prefill tok/s | Generation tok/s | Time to first token |
|---|---|---|---|---|
| 1K | 1,011 | 1,021 | 229.6 | 1.1 s |
| 4K | 4,085 | 2,582 | 228.1 | 1.7 s |
| 16K | 16,354 | 3,357 | 216.7 | 5.0 s |
| 32K | 32,739 | 3,322 | 213.9 | 10.0 s |
| 64K | 65,509 | 3,230 | 203.8 | 20.5 s |
| 128K | 131,047 | 3,091 | 186.8 | 42.8 s |
| 256K | 262,128 | 2,647 | 176.3 | 99.8 s |
| 512K | 524,258 | 2,070 | 151.8 | 254.9 s |
| 768K | 786,417 | 1,678 | 133.4 | 471.6 s |
| 1M | 1,023,986 | 1,459 | 111.0 | 704.9 s |

The 1K row is low because each request has about 0.5 s of fixed overhead.
