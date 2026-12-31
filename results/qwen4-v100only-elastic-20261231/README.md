# Pictures on the V100 alone: our engines against Strata v0.2.47 (2026-12-31)

Tesla V100 16 GB alone, Windows, temperature 0, 500 tokens per text. Writing = average of the four rounds after the first pictures
(Qwen4) or of all six rounds (Muse). Picture questions: the eight of `pics.json`, one answer each.

## Qwen4-35B-A3B GSQ-RCO IQ3_XXS, 1M context, DFlash2, KV int8 (thinking off)

| | Pictures always on the V100 (current option) | Same engine, picture reader started on demand on the CPU | v0.2.47, pictures always on the V100 | v0.2.47, its new on-demand pictures |
|---|---|---|---|---|
| Code, tok/s | 194 | **222** | 142 | 71 |
| Prose, tok/s | 112 | **123** | 117 | 92 |
| Technical, tok/s | 146 | **166** | 116 | 65 |
| Writing in a 35K chat, tok/s | 148 | **168** | 120 | 65 |
| Reading a 35K chat, tok/s | 2,478 | 2,462 | 2,549 | 1,807 |
| First word after a picture | 1.0-1.3 s | 0.9-9.0 s | 0.8-1.1 s | 0.9-5.3 s |
| Picture questions right | 5 of 8 | 6 of 8 | 6 of 8 | 6 of 8 |
| Experts on the card at start | 7,527 | 8,736 | 7,971 | 7,756 |

- On demand on the CPU: the config asks for `vram_elastic`, but the V100's Windows driver offers no virtual memory management, so the engine
  cannot shrink its expert cache and reads the picture on the CPU. The gain is the 1,209 extra experts that stay on the card.
- v0.2.47 with the unchanged settings does not start (`v0247`): the expert cache takes 9,172 slots and the prompt buffers no longer fit.
  The on-demand column needs `--vram-reserve-mib 2300`; after a picture only 6,138 of 8,721 MiB of experts came back.
- The old engine and v0.2.47 differ in more than pictures, so the v0.2.47 columns are not a pure picture comparison.

## Muse Glimmer 1.5 30B Ora 3.1-bit, 448K context, DFlash-2

| | Our V100 engine (current option) | v0.2.47 |
|---|---|---|
| Code, tok/s | **62** | 46 |
| Prose, tok/s | **36** | 25 |
| Technical, tok/s | **66** | 33 |
| Writing in a 32K chat, tok/s | **79** | 35 |
| Reading a 32K chat, tok/s | **727** | 339 |
| First word after a new picture | 4 s (the first one 34 s) | 5-26 s |
| Picture questions right | 8 of 8 | 8 of 8 |

Configs: `configs/strata/test-qwen4-v100only-*-1m.json`, `configs/strata/test-muse15-v100only-*.json`. Not run: the accuracy suite.

Launcher option: `strata-lab-dflash2-v100only-cpupics-1m` (config `configs/strata/qwen4-v100only-lab8860-dflash2-kvint8-cpupics-1m.json`). Loaded from the Launcher: code 223-225 tok/s, first picture 10.5 s, answer right.
