# Muse Glimmer 1.5 30B GSQ-RCO IQ3_XXS (3-bit, 12.6 GB, ISTA-DASLab) + DFlash-2 Q4_K drafter — llama.cpp and Strata 0.2.38, A4500 and V100

Model: `ISTA-DASLab/Muse-Glimmer-1.5-30B-GSQ-RCO-GGUF`. Cards: RTX A4500 20 GB, Tesla V100 SXM2 16 GB. All suites: thinking on, effort xhigh, temperature 0, no answer cut off.

## Hard suite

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
