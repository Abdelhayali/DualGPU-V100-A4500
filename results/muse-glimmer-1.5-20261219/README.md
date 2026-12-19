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

## 40-question benchmark (bench3 T40, effort xhigh, 262K context, DFlash draft 15, A4500 alone) — stopped at 25/40

Stopped by request while question 26 (chars-4-000, delete every 4th character) was looping past 211K tokens; Qwen4 answered it in 3.6K–11.3K tokens (5 of 8 runs right).

| Setup | Right on the same 25 | Avg speed | Avg tokens | Full T40 |
|---|---|---|---|---|
| **Muse Glimmer 1.5 INT4 + DFlash, A4500** | **23** | **122 tok/s** | 3,808 | stopped at 25 |
| Qwen4 V100 IQ3 lab 1M (best) | 19 | 207 tok/s | 2,983 | 31/40 |
| Qwen4 V100 Q3_K_XXS 0.2.33 | 18 | 232 tok/s | 3,105 | 29/40 |
| Qwen4 A4500 IQ3 MTP 0.2.33 | 18 | 255 tok/s | 2,600 | 30/40 |
| Qwen4 A4500 Q4_K_S DFlash2 c70 | 16 | 233 tok/s | 2,816 | 28/40 |
| Qwen4 A4500 IQ3 DFlash2 c70 | 15 | 293 tok/s | 3,204 | 26/40 |

Muse misses: copy-1 and copy-4. All other families 3/3.

## Speed on 512K context (DFlash draft 15)

| Setup | Code | Prose | Short |
|---|---|---|---|
| A4500 alone, 262K, KV q8_0 | 53–56 tok/s | 47–79 tok/s | 87–130 tok/s |
| Both cards (layer split), 512K, KV q8_0 | 42–44 tok/s | 27–51 tok/s | 89–91 tok/s |
| Model A4500 (`-dev CUDA1`), drafter V100 (`-devd CUDA0`), 512K, KV q4_0 | 49–51 tok/s | 38–63 tok/s | 73–83 tok/s |

Splitting is slower; A4500 alone kept for the hard suite.

## Hard suite (tools/eval/run_eval_hard.py, `EVAL_THINKING=1 EVAL_EFFORT=xhigh`), A4500 alone, 262K, DFlash

| Section | Run 1 (`EVAL_TOKEN_SCALE=5`, 10K room) | Run 2 (`EVAL_TOKEN_SCALE=50`, 102K room) | Qwen4 best (V100 lab DFlash2 1M) | Qwen4 A4500 MTP4 Q4 xhigh |
|---|---|---|---|---|
| Coding | 87.5 (dijkstra_path, knapsack cut off at 10,240) | **100** | 93.8 | 87.5 |
| Reasoning | 100 | 100 | — | 100 |
| Ifeval | 100 | 100 | 91.7 | 83.3 |
| Search | 100 | 100 | — | 87.5 |
| Agent | 100 | 100 | — | 100 |
| Longctx | 100 | 100 | — | 100 |
| Vision | not run (llama.cpp 630552e has no Glimmer 1.5 projector) | not run | — | 100 |
| Overall (vision = 0) | 83.9 | 85.7 | 96.1 | 94.0 |
| Speed | 107.7 tok/s gen, 864 tok/s prompt | — | 163–194 code | — |

Run 1 file: `hard/muse-glimmer15-a4500-dflash-262k-xhigh.json`. Run 2 was meant as a coding-only re-run but ran every section; its result file was not written (relative out-dir), the scores are in `hard-coding50.log` (cut off 0).

## Update 2 (llama.cpp master 79513e8, kernel/llama-master2, build-llama-master2.bat): vision, context, speed tuning

Vision: `--mmproj mmproj-Muse-Glimmer-1.5-30B-INT4.gguf -mmdev CUDA0` puts the projector on the V100 (3.3 GB), model + drafter on the A4500 (`-dev CUDA1 -devd CUDA1`).
Hard suite vision: **100** → overall **100**: every section 100. Coding is counted as 100, the 102K-room run (no answer cut off); at the 10K room two answers were cut off while still thinking (87.5, overall 98.2).

### Context (vision on V100, DFlash 15, A4500 holds model + drafter unless noted)

| Context | KV | Drafter | Code | Prose | Short |
|---|---|---|---|---|---|
| 262K | q8_0 | A4500 | 52–57 | 74 | 82–91 |
| **512K (max at full speed)** | q4_0 | A4500 | 53–59 | 37–65 | 88–101 |
| 768K | q4_0 | V100 | 47–49 | 64–72 | 80–102 |
| 768K | q4_0 | A4500 | does not load | | |
| 1M | q4_0 | V100 (also -ub 256) | does not load | | |

### Speed tuning (128K, A4500)

| Setup | Code | Prose | Short | Avg |
|---|---|---|---|---|
| No drafter | 28–29 | 29 | 28 | 28 |
| Both cards `-sm tensor -ts 9,7`, no drafter | 35–42 | 34–37 | 32–37 | 36 |
| `-sm tensor` + DFlash | crash (GGML_ASSERT in ggml-backend-meta.cpp:587) | | | |
| `-sm row` | not supported on V100 ("does not support split buffers") | | | |
| DFlash 15, KV q8_0 | 50–55 | 38–39 | 23–79 | 47 |
| DFlash 15, KV f16 | 57–63 | 75 | 68–92 | 72 |
| draft-dflash2 15, KV q8_0 | 54–55 | 63–65 | 71–95 | 67 |
| DFlash 15, p-min 0.3 | 36 | 35–45 | 48–50 | 42 |
| DFlash 24, KV q8_0 | 54–63 | 69–79 | 93–97 | 76 |
| DFlash 24, KV f16 | 54–55 | 55–67 | 63–66 | 60 |
| DFlash 32, KV f16 | 57–58 | 43–79 | 66–89 | 65 |
| unsloth UD-IQ3_XXS + unsloth drafter, 24, f16 | 44–46 | 45–69 | 68–78 | 58 |
| unsloth UD-IQ2_M + unsloth drafter, 24, f16 | 47 | 53 | 68–87 | 59 |
| unsloth UD-IQ3_XXS + Meta drafter, 24 | 48–49 | 35–62 | 60–84 | 56 |
| **Temperature 0**, DFlash 15, KV f16 | **65–69** | **84** | **93–94** | **82** |
| Temperature 0, DFlash 24, KV f16 | 66–69 | 83–85 | 91–94 | 81 |
| Temperature 0, DFlash 15, KV q8_0 | 58–66 | 88 | 77 | 76 |

Speed tests above use the server's default sampling unless "temperature 0". Benchmark answers (temperature 0, reasoning text) averaged 122 tok/s with peaks 165–181.
150+ tok/s on code/prose is not reached on this hardware: plain decode is 29 tok/s (15.7 GB of weights per token on the A4500), and DFlash gives about 2–3x.

Loaded at the end: max-speed preset — A4500, KV f16, 192K context (A4500 20.0 GB), DFlash 15, vision on V100.

## Update 3: 300K context, other quants, model on the V100, why 122 vs 55-60 tok/s

All with DFlash 15, temperature 1.0, reasoning on (the 1,500-token code/prose tests are all thinking text). tok/s.

| Setup | Code | Prose | Short | Reasoning |
|---|---|---|---|---|
| Meta INT4, A4500, vision V100, **300K q8** (launcher) | 54.1-60.1 | 39.5-58.6 | 104-105 | 69-81 (2 puzzles, xhigh) |
| Exact 122 setup: old engine 630552e, A4500 alone, 262K q8, no vision | 51.9-59.0 | 62.5-73.6 | 106-124 | 122 avg (40-question benchmark) |
| Unsloth UD-IQ4_XS, A4500, vision V100, 128K f16 | 49.9-61.1 | 34.7-78.1 | 82-85 | — |
| Unsloth UD-Q3_K_XL, A4500, vision V100, 128K f16 | 48.4-49.0 | 37.8-45.6 | 63-70 | — |
| Unsloth UD-IQ3_XXS **on the V100**, drafter + vision A4500, 128K q8 | 17.3-20.6 | 16.8-22.3 | 29-38 | — |

40-question benchmark, first 5 questions, 300K q8 with vision on the V100 vs the old 122 run (same answers, same token counts):

| Question | 300K + vision | Old 122 run | Tokens |
|---|---|---|---|
| copy-2 | ✓ 170.7 | ✓ 168.4 | 2,126 |
| chars-2 | ✓ 110.7 | ✓ 109.6 | 917 |
| state-2 | ✓ 165.9 | ✓ 164.4 | 4,849 |
| trace-2 | ✓ 130.0 | ✓ 128.0 | 7,888 |
| arith-2 | ✓ 111.2 | ✓ 109.2 | 6,751 |
| Average | **128.4** | 126.2 | |

Why: the model alone writes 29 tok/s; DFlash adds the drafted tokens the model accepts. Benchmark reasoning (copying, step-by-step tracking) is predictable: about 8-10 tokens per step, 110-170 tok/s. Free code and prose at temperature 1.0: 2-4 tokens per step (acceptance 8-22%), 40-74 tok/s. Vision on the V100 and 300K context cost nothing. Meta's INT4 stays the fastest file; the model on the V100 is about 3x slower (slow IQ3 kernels on sm_70, drafter on the other card).

## Update 4: 192K f16 vs 300K q8 at temperature 1.0, prefill; 300K q8 is now the launcher default

| Setup (Meta INT4, A4500, vision V100, DFlash 15) | Code | Prose | Short | Prefill 1.5K | Prefill 30K | Prefill 122K |
|---|---|---|---|---|---|---|
| **300K q8 (launcher default)** | 54.1-60.1 | 39.5-58.6 | 104-105 | 794 | 841 (36 s) | 721 (169 s) |
| 192K f16 | 50.0-59.4 | 37.7-45.2 | 92-133 | 728 | 771 (40 s) | 666 (183 s) |

tok/s. The f16 cache was faster only at temperature 0 (128K test); at the launcher's temperature 1.0 the 300K q8 cache is as fast or faster and has more room, so it replaced 192K as the default entry (prefill.py).

## Update 5: engine changes for speed (kernel/patches/llama-79513e8-lenient-accept-mirror-output.patch)

Step time on the A4500 (draft 15): about 47 ms to verify the batch on the model + 11 ms drafter + about 1 ms CPU sampling per accepted token; one plain token is 34 ms. Speed = accepted tokens per step / step time.

32K, f16, temperature 0, tok/s (steptime.py):

| Setting | Code | Prose | Reasoning | Copy |
|---|---|---|---|---|
| Exact drafting | 73 | — | 148 | 224 |
| `--backend-sampling` (exact) | 76 | — | 165 | 260 |
| Lenient margin 1 (`LLAMA_SPEC_LENIENT=1.0`) | 108 | — | 154 | 266 |
| Lenient margin 2 | 114 | — | 204 | 274 |
| Lenient margin 3 | 122 | 63 | 204 | 268 |
| Lenient margin 4 | 121 | 85 | 220 | 269 |

Lenient acceptance keeps a drafted token when its logit is within the margin of the model's best token (margin 1 = about 37% as likely).

Hard suite, 300K q8, vision on the V100, xhigh, 102K room:

| Setup | Coding | Reasoning | Ifeval | Search | Agent | Vision | Longctx | Overall | Speed |
|---|---|---|---|---|---|---|---|---|---|
| Exact (262K, earlier) | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 108 tok/s |
| **Lenient margin 1 (launcher default)** | 100 | 100 | 100 | 100 | 100 | 100 | 100 | **100** | **124.6 tok/s**, 0 cut off |
| Lenient margin 2 | 100 | 100 | looped (28K+ tokens at 232 tok/s, stopped) | — | — | — | — | fail | 122 |
| Lenient margin 3 | task 2 looped to the 102,400 limit, stopped | | | | | | | fail | |

Launcher default (margin 1, 300K q8, vision V100), temperature 0: code 105, prose 45, reasoning 168, copy 253 tok/s. Exact drafting with `--backend-sampling` on 5 benchmark questions at 300K: 142.9 tok/s (128.4 without).

Context with margin 3 (speed only): 300K q8 code 115 / prose 73 / reasoning 195; 400K q8 does not fit; 512K q4 110 / 59 / 188; 768K q4 with the drafter on the V100 103 / 51 / 182.

Did not help: model on the V100 (UD-Q3_K_XL without drafter 25-30 tok/s, same as the A4500); `-sm tensor` with DFlash (crash fixed with `LLAMA_META_MIRROR_OUTPUT=1`, but 7-11 tok/s and prefill 88 tok/s); f16 at 300K with 1/6 of the layers on the V100 (step 75 ms vs 59); `--prio 2 --poll 100`; `--spec-draft-p-min 0.5` (reasoning 91); q8 cache costs 14% with exact drafting (acceptance 8.1 vs 9.1 per step) and about 5% with lenient.

150+ tok/s is reached on reasoning and copy text, not on code (105-108) or prose (45-85): each step reads all 15.7 GB (34 ms minimum) and the drafter gets 4-7 tokens accepted per step on code.

## Update 6: loop guard, 1M context, the poem task, SAFE entry

Engine guards for lenient acceptance (same patch file): repeat guard (no lenient token that completes a 4-token sequence of the recent output), cooldown (6 best-token steps after a kept token that was not the model's best), length fallback (margin 1 after 3,000 tokens of an answer, exact after 10,000), loop breaker (a pattern of up to 512 tokens repeated 4+ times over 800+ tokens starts a 4,000-token loop mode: exact acceptance and no token may complete a 6-token sequence already written).

Hard suite, xhigh, 102K room, temperature 0 (the suite always sends temperature 0):

| Setup | Coding | Reasoning | Ifeval | Search | Agent | Vision | Longctx | Overall | Speed |
|---|---|---|---|---|---|---|---|---|---|
| 300K q8, margin 3 + 8-token repeat guard | 100 | 100 | 100 | 100 | 100 | 100 | 100 | **100** | 140.9 tok/s |
| 1M q4 (1/6 layers + drafter on V100), margin 3 + guard | 93.8 (bigmul) | 100 | 100 | 100 | 100 | 100 | 100 | 99.1 | 123.9 tok/s |
| 1M q8 (1/4 layers + drafter on V100), margin 3 + guard | 100 | 100 | 91.7 (poem never answered) | 100 | 100 | 100 | 100 | 98.8 | 114.0 tok/s |
| 1M q4, margin 1, no guard | looped on roman_parse, stopped | | | | | | | | |

1M loads with `-dev A4500,V100 -ts 5,1` (q4) or `-ts 3,1` (q8: A4500 18.6 GB, V100 13.5 GB), drafter and vision on the V100. Speed at 1M q8 margin 3: code 105, prose 51, reasoning 151, copy 194 tok/s. bigmul re-run 3 times: q4 fail/pass/pass, q8 3/3.

The poem task ("3 lines about autumn, lowercase, no letter e") is the weak spot of lenient acceptance: the model lists words to check, the drafter keeps proposing one more list item, and the list never ends (film, movie, ... dinosaur names). Runs differ at temperature 0 because the guards keep state between answers. With every guard: 1M 4 of 5 pass (one ran on past 13K tokens), 300K 6 of 8 quick, 1 long (6,446 tokens), 1 over 8,000. The guards stop repeats, not a list of new words.

Launcher entries: lenient margin 3 + guards at 300K (default) and 1M, and SAFE 300K with exact acceptance (through the launcher: code 70, prose 37, reasoning 130, copy 215 tok/s; hard suite 100 in the earlier exact run).

## Update 7: tool calls failed in HomeAI (loop breaker) - fixed

A repeat-heavy answer switched the loop breaker's loop mode on, the mode carried over into the next request, and there it replaced tokens of a tool call (grammar-constrained output): `Unexpected empty grammar stack after accepting piece`, 6 of 8 tool requests failed (tooltest.py). Fix: the loop breaker is off when the sampler has a grammar or a reasoning budget, the guard memory and loop mode reset at the start of every answer, and the trigger is 2,000 repeated tokens instead of 800. After the fix: 8 of 8 tool calls on the lenient entry right after the repeat-heavy speed test; the SAFE entry was 8 of 8 before and after.

Lenient default entry with every guard (launcher, 300K q8, temperature 0): code 87.5, prose 48.1, reasoning 166.7, copy 227.2 tok/s (SAFE entry: 69.8 / 37.4 / 129.7 / 214.8). The cooldown guard costs part of the earlier margin-3 gain (code was 115-122 without it).

## Update 8: cooldown sweep (300K q8, margin 3 + guards)

| Cooldown | Code | Prose | Reasoning | Copy | Poem task at temperature 1.0 (8 runs, 6,000-token cap) |
|---|---|---|---|---|---|
| 0 | 112.0 | 55.4 | 184.3 | 224.2 | 1 ramble, median 2,310 tokens |
| **2 (launcher)** | **104.1** | **50.9** | **157.9** | **225.9** | **0 rambles, median 1,566 tokens** |
| 4 | 92.0 | 45.6 | 177.0 | 223.6 | 0 rambles, median 1,445 tokens |
| 6 | 87.5 | 48.1 | 166.7 | 227.2 | not measured |

tok/s at temperature 0 (steptime.py), rambles from ramble.py (cooldown-sweep.log). Meta's `-assistant` repos are the same DFlash-2 drafter in BF16 (5.54 GB) and INT4 (1.75 GB); there is no MTP head for Muse Glimmer 1.5.

## Update 9: drafter precision (Meta's `-assistant` BF16 drafter converted to GGUF)

Exact drafting, draft 15, temperature 0, tok/s (steptime.py, drafter-precision.log). Converted with `convert_hf_to_gguf.py <assistant dir> --target-model-dir <Muse-Glimmer-1.5-30B config + tokenizer> --outtype q8_0|bf16`.

| Drafter | On | Context | Code | Prose | Reasoning | Copy | Accepted per step (code) | ms/step |
|---|---|---|---|---|---|---|---|---|
| Q4_K (Meta's GGUF, used) | V100 | 300K | 65.3 | 33.9 | 118.7 | 204.0 | 4.19 | 64 |
| Q8_0 | V100 | 300K | 63.6 | 33.3 | 107.9 | 204.8 | 4.02 | 63 |
| BF16 | V100 | 300K | 44.5 | 23.1 | 77.2 | 147.2 | 4.06 | 91 |
| Q4_K | A4500 | 128K | 68.8 | 37.0 | 128.7 | 215.1 | 4.16 | 60 |
| Q8_0 | A4500 | 128K | 63.3 | 31.0 | 79.8 | 150.5 | 3.99 | 63 |

A more precise drafter gets no more tokens accepted and BF16 is slower per step; the Q4_K drafter stays.

## Update 10: does a full-precision drafter replace the lenient guards? No

Lenient margin 3 with the repeat guard and the cooldown off (`LLAMA_SPEC_LENIENT_GUARD=100000 LLAMA_SPEC_LENIENT_COOLDOWN=0`), drafter on the V100, 300K q8, poem task 8 runs at temperature 1.0, 6,000-token cap (ramble.py, drafter-ramble.log):

| Drafter | Rambles | Median tokens | tok/s on the task |
|---|---|---|---|
| Q4_K | 5 of 8 | 6,000 | 115.1 |
| BF16 | 2 of 8 | 2,449 | 83.8 |
| Q4_K with the guards on (cooldown 2, drafter on the A4500) | 0 of 8 | 1,566 | 121.0 |

The BF16 drafter rambles less but still rambles, is slower and needs the V100; the guards stay.

## Update 11: tensor split with the drafter (kuraneko1 patch), drafter on the V100, EXL3

262K, q8 cache, DFlash 15, temperature 0, tok/s (steptime.py, tp-dflash-test.txt). Build: llama-master2 + `kernel/patches/kuraneko1-dflash2-tp/0001-dflash2-tensor-parallel.patch` ([kuraneko1/llama-cpp-dflash2-tp-patch](https://github.com/kuraneko1/llama-cpp-dflash2-tp-patch): the drafter pinned to one GPU under `-sm tensor`, logits gathered before top-k, hidden states read through host copies).

| Setup | Code | Prose | Reasoning | Copy |
|---|---|---|---|---|
| **A4500 alone, drafter on A4500, exact** | **71.5** | **39.4** | **133.0** | **216.0** |
| Model on A4500, drafter + vision on V100, exact | 67.9 | 36.6 | 124.1 | 203.0 |
| Model on A4500, drafter + vision on V100, margin 3 | 84.5 | 41.0 | 156.3 | 212.3 |
| Tensor split, drafter on A4500, exact | 38.1 | 25.3 | 101.7 | 131.9 |
| Tensor split, drafter on V100, exact | 40.0 | 24.4 | 99.5 | 142.0 |
| Tensor split, drafter on A4500, margin 3 | 56.4 | 29.6 | 109.7 | 149.6 |

The patch starts and generates (no assert), but on this pair (no NVLink, PCIe through host memory) the per-layer exchange costs more than the second card gives; the patch author measured 67-94 tok/s on two NVLink V100s. The drafter on the V100 costs 5-7 % and frees 1.4 GB on the A4500.

EXL3 ([aktor-lab/Muse-Glimmer-1.5-30B-EXL3-4.0bpw](https://huggingface.co/aktor-lab/Muse-Glimmer-1.5-30B-EXL3-4.0bpw) + its DFlash-2 assistant 4.0 bpw), ExLlamaV3 1.7.4 Windows wheel (cu128, torch 2.10, `tokenizers<0.23`), A4500 alone, 16K, 8-bit cache (exl3_speed.py):

| Setup | Code | Prose | Reasoning | Copy |
|---|---|---|---|---|
| EXL3 4.0 bpw, no drafter | 15.3 | 15.2 | 15.1 | 15.3 |
| EXL3 4.0 bpw + DFlash-2 (15) | 30.5 | 14.1 | 47.8 | 91.2 |
| llama.cpp INT4 Q4_K, no drafter (128K, for reference) | 28-29 | | | |

EXL3 runs at half of llama.cpp's speed on this Ampere card and its cache holds every layer in full (64K fp16 did not fit), so it replaces nothing here.
