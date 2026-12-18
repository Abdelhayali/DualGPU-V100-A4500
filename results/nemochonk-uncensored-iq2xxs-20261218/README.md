# Mistral 5 Nano Uncensored (AtomicChat) IQ2_XXS on V100 16 GB + A4500 20 GB, llama.cpp PR #35028 (2026-12-18)

Model: `AtomicChat/NemoChonk-Nano-95B-A7B-Uncensored-GGUF`, `...-Uncensored-IQ2_XXS.gguf` (28.9 GB, SHA-256 d1bcabf7..., checked).
Engine: llama.cpp PR #35028 at 56489a5, CUDA 12.9, sm_70 + sm_86 (`kernel/build-llama-pr35028.bat`).
Command: `llama-server -m <gguf> -ngl 99 -c 2048 -np 1 --jinja -fa on` (CUDA_DEVICE_ORDER=PCI_BUS_ID), both cards,
default layer split: V100 12.8 GB, A4500 16.2 GB (A4500 also drives the display). Free RAM after load 17.6 GB. No drafting.

| Test (max 1,500 tokens) | Speed run 1 (tok/s) | Speed run 2 (tok/s) | Finished? |
|---|---|---|---|
| Code (ISO-8601 parser) | 54.6 | 56.2 | no, still thinking at 1,500 |
| Prose (600-word story) | 54.7 | 56.4 | no, still thinking at 1,500 |
| 1,453-token prompt reading | 1,012 | (cached) | - |

Short questions (max 1,900 tokens): 8 of 8 correct (17x23, capital of Australia, Spanish translation, Red Planet, train
speed, string reversal one-liner, sheep riddle, symbol for gold), 34-251 tokens each, 50-56 tok/s. `short.json`.

Context limit is hard: `-c 16384` fails with "NemoChonk: sparse attention is not implemented, use -c 2048 or less".
The thinking is not separated from the answer (it comes in `content`). The 40-question benchmark cannot run (needs no
token limit). Comparison: Qwen4 Q3_K_XXS on the V100 alone (Strata lab) 297 tok/s, 1M context.

## Update: llama.cpp master 630552e (sparse attention + MTP), same day

- The context limit is gone: `-c 262144 -ctk q8_0 -ctv q8_0` loads (V100 14.9 GB, A4500 18.5 GB). Code task finished in
  4,941 tokens at 54.7 tok/s, story in 4,036 at 55.4, a word hidden in a 25,628-token prompt was found (reading 1,080 tok/s).
- 40-question benchmark (effort max, the model's highest; no limit), stopped by the user after 4 items: 3 right
  (copy L2 wrong, chars L2, state L2, one more right), about 55 tok/s. File `T40-a4500v100-nemochonk-unc-iq2xxs-llama.jsonl`.
- MTP drafter `unsloth/.../mtp-NemoChonk-Nano-95B-A7B-Preview-Q8_0.gguf` (3.5 GB, from the original model) with
  `-md <mtp> --spec-type draft-mtp`: does not fit at 262K (out of VRAM on the A4500); at 131K it loaded but wrote only
  ~14 tok/s (A4500 at 20.05 of 20.47 GB). Stopped by the user before a better split was tried.

## Update 2: MTP with a 16,18 split, and the benchmark resumed

MTP drafter (unsloth Q8_0, made for the original model), 131K context, `-ts 16,18` (V100 14.7 GB, A4500 19.3 GB):

| Test | Without MTP | With MTP | Draft accepted |
|---|---|---|---|
| Code 1,500 tok | 54.7 tok/s | 13.4 / 15.2 tok/s | 50% |
| Prose 1,500 tok | 55.4 tok/s | 11.9 / 13.7 tok/s | 43% |
| Short answer | ~55 tok/s | 16.3 / 16.7 tok/s | 55% |

MTP is about 4x slower even with free VRAM; left out.

The benchmark was resumed without MTP (262K). Question 5 ran past 87K tokens (about 35 min, likely looping) and the run was stopped by request at 4/40 (3 right, 53-56 tok/s).
