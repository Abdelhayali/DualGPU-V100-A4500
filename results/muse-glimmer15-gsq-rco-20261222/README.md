# Muse Glimmer 1.5 30B GSQ-RCO IQ3_XXS (3-bit, 12.6 GB, ISTA-DASLab) + DFlash-2 Q4_K drafter — llama.cpp and Strata 0.2.38, A4500 and V100

Model: `ISTA-DASLab/Muse-Glimmer-1.5-30B-GSQ-RCO-GGUF`. Cards: RTX A4500 20 GB, Tesla V100 SXM2 16 GB. All suites: thinking on, effort xhigh, temperature 0, no answer cut off.

## 2026-12-23: loop breaker, margin 3 passes the suite, faster wide checks

Engine of 2026-12-23 (`kernel/strata-glimmer-0238-v100`, same patch file, exe sha256 a81ec69d...). Three changes:

1. **Loop breaker.** A greedy answer can fall into a cycle that the model then continues as its own first choice until the token limit.
   The answer's tokens are watched for a period of at most 512 tokens that has repeated for max(2 periods, 64) tokens. From then on, at the
   first checked position where the model's second choice is within a limit of its first, the second choice is taken once; the limit starts
   at 0.5 logits and grows by 1 per 64 repeated tokens. It acts only inside the model's private reasoning (message header `to=self`), never
   in the text for the user: a requested 150-line copy has first choices only 8 to 12 logits ahead and must not be cut (`copytest.py`).
   `GLIMMER_LOOP_BREAK=0` turns it off. In an answer that never repeats like that nothing changes.
2. **Wide checks of copied text.** A 64-position check (text copied from the prompt) ran its attention through the FP32 prefill kernels;
   it now goes through the split kernels 16 positions at a time. Same numbers (largest relative difference 0.04% over 2,392 layer calls).
3. Margin drafting also keeps a repetition score (`GLIMMER_MARGIN_REP`); it did not prevent the loop by itself.

| Hard suite, V100, 512K, thinking on, xhigh, temperature 0 | Score | Right | tok/s over all tokens | Mean tok/s per question | Loop breaker used |
|---|---|---|---|---|---|
| Exact drafting, engine of 12-22 | 100 | 72/72 | 74.7 | 61 | (not in that engine) |
| **Exact drafting, engine of 12-23** | **100** | **72/72** | 74.2 | 60 | never |
| Margin 3, engine of 12-22 | stopped | 11/12 | - | - | `roman_parse` never finished (102,400 tokens) |
| Margin 3 + loop breaker, before the wide-check change | 100 | 72/72 | 93.3 | 79 | once (`roman_parse`, right in 2,962 tokens) |
| **Margin 3, engine of 12-23** | **100** | **72/72** | **93.7** | 79 | 13 times |

| Section, tok/s per question (12-23 engine) | Coding | Reasoning | Instructions | Search | Agent | Vision | Long context |
|---|---|---|---|---|---|---|---|
| Exact | 61 | 67 | 63 | 52 | 27 | 74 | 51 |
| Margin 3 | 77 | 90 | 84 | 61 | 37 | 104 | 66 |

| Rewriting a 1,400-token file from the prompt (`widecopy.py`, exact, 512K) | Copy unchanged | Copy with one edit |
|---|---|---|
| Before | 239 tok/s (113 ms per round) | 172 tok/s |
| After (wide attention through the split kernels) | 259 tok/s (104 ms per round) | 183 tok/s |

**What margin 3 costs.** It is not the model's own text. Kept tokens logged on `roman_parse` (`GLIMMER_MARGIN_LOG=2`, 111 kept in 1,800 tokens)
include real changes of meaning: "cannot" kept where the model chose "can", a different Roman numeral, "fails" for "leftover". The loops
are a symptom: margin 0.25 also loops on that question, margin 0.5 does not, exact does not. With margin 3 the loop breaker had to step in
13 times in the suite; every answer was still right. Exact stays the default preset; margin 3 is a second preset.

**Why not 150 tok/s for code.** A drafting round is 54 ms: 46 ms for the model to check 16 positions, 8.5 ms for the drafter. The check costs
the same for 8 or 16 positions (`--draft-k 8`: 56 ms), so a narrower check gains nothing, and a 64-position check costs about 2.8 times a
16-position one in the kernel, so wider is no better per token. Inside the 46 ms: feed-forward 26 ms at 264-277 GB/s, attention heads'
projections 9 ms, attention 5 ms, output projection 3.5 ms, vocabulary 1.5 ms. The card also throttles: at 82-83 C and its 230 W limit the
clock falls from 1530 to 1190-1335 MHz and code drops from 86-88 to 72-75 tok/s (`pw.txt`). Tried and dropped: cuBLAS for 64-position
checks (about 450 ms per round), an adaptive 8/16 check width (no gain), a single 64-position kernel pass (same time as two 32-position ones).

## Final V100 build (same day, later): hard suite 100, 512K context

Second kernel version (weights decoded straight into the matrix registers, whole-line weight layout), prompt reading and prompt attention through
cuBLAS. Setup: `configs/strata/muse15-gsq-iq3xxs-v100-0238tc-exact-512k.json`, launcher entry "Muse Glimmer 1.5 30B GSQ 3-bit V100". Public repo:
https://github.com/Abdelhayali/strata-v100

| Hard suite section | Score | Mean tok/s |
|---|---|---|
| Coding / Reasoning / Instructions | 100 / 100 / 100 | 61 / 67 / 64 |
| Search / Agent / Vision / Long context | 100 / 100 / 100 / 100 | 52 / 26 (last step only) / 75 / 56 |
| **Overall, 72 of 72, exact drafting** | **100** | 61 per question, 74.7 over all tokens |

| vq.py, V100 | Code | Reasoning | Prose | Copy | Read 15K |
|---|---|---|---|---|---|
| Official Strata 0.2.38, 128K, same flags as ours (`pr-abba.log`) | 12.4-12.7 | 26 | 5.8-5.9 | 38 | 321-323 |
| Official Strata 0.2.38, 128K, default flags | 12.1 | 20.0-20.4 | 6.1-6.2 | 23.1-23.3 | 320-324 |
| First version of our build, exact, 128K | 56 | 150 | 32 | 201 | 274 |
| Final build, exact, 128K | 87-89 | 158-161 | 36-37 | 225-230 | 905 |
| **Final build, exact, 512K** | **88** | **159** | **36** | **227** | 842-934 |
| Final build, margin 3, 512K | 105-106 | 196-198 | 47-48 | 263-266 | same |

**Margin drafting loops (engine of 12-22).** With margin 1, 2 and 3 the model repeats a few thinking lines forever on `roman_parse` (`loop-m*.json`); the margin 3 suite
was stopped after 12 questions (11 right, that one cut off at 102,400 tokens). Exact drafting answers it. Fixed in the engine of 12-23 by the loop breaker (section above).

## Hard suite, earlier runs

| Section | A4500, llama.cpp, exact drafting, 300K | V100, Strata 0.2.38 + our tensor-core code, exact drafting, 128K |
|---|---|---|
| Coding | 93.8 (roman_parse) at 56 tok/s | **100** at 53 tok/s |
| Reasoning | 100 at 61 tok/s | 100 at 60 tok/s |
| Instructions | 100 at 59 tok/s | 100 at 57 tok/s |
| Search | **100** at 54 tok/s | 87.5 (Zentrolite) at 49 tok/s |
| Agent | 100 (last-step speed 61) | 100 (last-step speed 28) |
| Vision | 100 at 63 tok/s | 100 at 71 tok/s |
| Long context | 100 at 113 tok/s | 100 at 52 tok/s |
| **Overall** | **99.1**, 71 of 72, mean 61 tok/s | **98.2**, 71 of 72, mean 55 tok/s |

Speeds are means over questions. The V100 result is joined from two runs: 62 questions, then (after pictures had to be fixed, see below) the vision and long-context
sections. The answers of the first 62 were not saved (only right/wrong, tokens and speed in `hard-*-part1.log`), so the text of the Zentrolite miss is lost.
The V100 throttled during the suite (82 °C, 945-1090 MHz instead of 1530), long answers fell to 31-41 tok/s. For reference: Muse INT4 scored 100 on llama.cpp.

### The missed questions, asked again (`retry-*`)

| Question | As in the suite (xhigh, T 0) | xhigh, T 1.0 | high | medium | low |
|---|---|---|---|---|---|
| roman_parse (A4500, llama.cpp) | wrong again, same broken code | 3/3 (44 tok/s) | 3/3 (45-50 tok/s) | 2/3 (48-53 tok/s) | 3/3 (73-82 tok/s) |
| Zentrolite (V100, Strata) | right (39 tok/s) | 2/3 (38-110 tok/s; the miss: 15 searches, no answer) | 3/3 (35-44 tok/s) | 3/3 (31-40 tok/s) | 3/3 (58-83 tok/s) |

## Speed (tok/s; speed.py prompts, exact = no margin)

| Setup | Code | Prose | Reasoning | Copy | Read 16K |
|---|---|---|---|---|---|
| A4500 llama.cpp, exact, 300K | 47-60 | 28-29 | 89-92 | 144-149 | 808 |
| A4500 llama.cpp, margin 3 + guards, 300K | 65-71 | 36-37 | 108-109 | 168-170 | 797 |
| A4500 Strata 0.2.38, exact, 128K | 65-69 | 30-31 | 100-105 | 182-189 | 720 |
| V100 llama.cpp, margin 3, 128K (drafter on the V100 / on the A4500) | 44-53 / 35-37 | 22-24 / 19-21 | 68-72 / 57-59 | 101-108 / 77-83 | 510 / 465 |
| V100 llama.cpp, exact, 128K | 29-46 | 16-17 | 59-60 | 94-96 | 493 |

V100 on Strata 0.2.38, short quick tests (vq.py, cool card):

| Build | Code | Reasoning | Prose | Copy |
|---|---|---|---|---|
| as released | 10 | 20 | 6 | 23 |
| + weights reordered, FP16 tensor cores, exact | 54 | 100 | 31 | 132 |
| + margin 3, selector on the GPU | 75 | 149 | 41 | 148 |

(The "as released" code and prose answers were shorter, 300 and 200 tokens instead of 500 and 400.) A later 13 % faster multiplication (transposed operands) is in the
patch and was used in the hard suite; its quick-test speed is not measured.

## What the patch does (`kernel/patches/strata-0238-glimmer-volta-tc-margin-vision.patch`, on Niko1221/Strata v0.2.38; build: `kernel/build-strata-0238-v100.bat`)

- `glimmer_volta_tc.*`: Volta has FP16 but no INT8 tensor cores, so Strata multiplied each of the 16 drafted positions separately (323 of 340 ms per round). Weights are
  reordered in place at load (same size, lossless), 16 rows are decoded once into shared memory and multiplied with 16 or 32 positions by WMMA. 14 GGUF types;
  error against FP32 2e-4 to 7e-4 (INT8 path 5e-3 to 1e-2). Test set: 20.65 -> 3.81 ms. `GLIMMER_VOLTA_TC=0` turns it off.
  What mattered: contiguous 16x16 tiles (shared-memory bank conflicts), wide aligned loads, both operands column-major (42 -> 25 cycles per product).
- `GLIMMER_MARGIN=<logits>` (off by default): keeps a drafted token within the margin of the best one; 4-token repeat guard, cooldown 2, margin 1 after 3,000 tokens, exact after
  10,000. Answers can differ from exact decoding. Not run through the hard suite yet.
- `GLIMMER_VISION_DEVICE=<n>`: picture encoder on another card. Rotary table computed once, CPU steps threaded, attention by SGEMM: a new picture takes 24 s instead of 105 s
  on the A4500 (first one 42 s with loading); on the V100 itself it did not fit next to the model and fell back to the CPU (239-369 s).

Not better: Strata PR #10460 before the release (code 44-47 on the A4500). Betelgeuse 0.10.1 has a Muse engine, but Linux and sm_86 only.
