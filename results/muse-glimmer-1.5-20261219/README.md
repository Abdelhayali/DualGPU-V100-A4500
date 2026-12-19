# Muse Glimmer 1.5 30B (Meta, dense) on the RTX A4500 alone — llama.cpp

- Model: `meta-models/Muse-Glimmer-1.5-30B-GGUF` → `Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf` (15.69 GB, QAD-trained INT4) + `dflash-Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf` (1.88 GB DFlash-2 drafter)
- Engine: llama.cpp master 630552e (kernel/llama-pr35028, build-llama-pr35028.bat), sm 70+86
- GPU: A4500 only (`CUDA_VISIBLE_DEVICES=1`, PCI order); Qwen4 was loaded on the V100 and left running
- Context 64K, KV q8_0, text only (no mmproj). VRAM: 15.0 GB without drafter, 17.3 GB with it (plus display)

Command (drafter):
```
llama-server -m Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf --model-draft dflash-Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf --spec-type draft-dflash --spec-draft-n-max 15 -ngld 999 -ngl 999 -fa on -c 65536 -np 1 --jinja -ctk q8_0 -ctv q8_0 --port 8910
```

| Setup | Code 1,500 tok | Prose 1,500 tok | Short answer (64 tok) | Read 1.5K prompt | 8 short questions |
|---|---|---|---|---|---|
| No drafter | 28.8–29.8 tok/s | 28.7–29.2 tok/s | 28.0–28.4 tok/s | 823 tok/s | 8/8, ~29 tok/s |
| DFlash, draft 15 | 52.9–55.6 tok/s | 47.3–79.0 tok/s | 87–130 tok/s | 788 tok/s | 8/8, 54–84 tok/s |
| DFlash, draft 8 | 51.6–57.6 tok/s | 64.2–65.0 tok/s | 77–109 tok/s | — | — |

Draft acceptance 18–33% on long answers (84% on the short one). Both draft lengths are about 2x the plain speed.

Files: speed.py / short.py (port 8910), speed-*.json, short-*.json, server-*.log.
