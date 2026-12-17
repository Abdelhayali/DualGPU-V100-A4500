# Single V100 16GB: Qwen4-35B-A3B at ~295 tok/s, 1M context, benchmark 97.0

A Tesla V100 16 GB from 2017 writes code with Qwen4-35B-A3B at **295–297 tok/s**, with a 1M-token context. No kernel code
was changed to get there. It took three settings, found by profiling where one decode cycle spends its time.

## Hardware

- Tesla V100-SXM2 16 GB on an adapter, PCIe 3.0 x16, no display attached (TCC mode)
- Xeon E5-2660 v4, 64 GB RAM, Windows 11
- One GPU only. The picture model (for image input) runs on the CPU, so the V100 holds nothing but the text model.

## Results

Short prompt, 512 tokens out, temperature 0, measured through the OpenAI API:

| | Before | After |
|---|---|---|
| Code | 211 tok/s | **295–297** |
| Technical writing | 162 | **231–235** |
| Prose | 101 | **150–155** |

Long prompts (writing speed / reading speed):

| Prompt | Writing | Reading |
|---|---|---|
| 15K | 259 tok/s | 2,671 t/s |
| 61K | 233 tok/s | 2,625 t/s |
| 244K | 195 tok/s | 2,190 t/s |

Quality, our own 7-part hard suite with reasoning on: **97.0** (coding 87.5, instructions 91.7, reasoning / search / agent /
vision / long context 100). Vision scored 100 with the picture model on the CPU (14 threads); reading the test pictures took
50 s there against 24 s on a GPU. The same model one step earlier (23 experts off the card) scored 94.4 with coding 93.8 and
search 75, so read the single categories with care: one or two borderline tasks flip when the arithmetic path changes.

## What made the difference

The engine drafts up to 8 tokens with a small drafter (DFlash2), then checks them with the full model in one pass.
Its built-in timers showed:

- The drafter costs 1.5 ms per cycle. The checking pass costs 21–25 ms.
- Checking **one** token costs about 22 ms. Each extra token adds only about 2 ms. The fixed cost per pass is the problem.

Three things cut that fixed cost:

1. **Move the picture model off the card, to the CPU.** As a second process on the same GPU it made every pass about
   6 ms slower and took the room of 1,400 experts. 211 → 263 tok/s.
2. **Keep less chat memory on the card** (`--kv-resident 16384` instead of 32768; the rest of the 1M context lives in
   pinned RAM). Speed at 15K–244K prompts did not change, and 650 more experts fit. 263 → 272.
3. **Fit every expert on the card** (`--expert-cache 10240 --vram-reserve-mib 450`). The model has 10,240 experts
   (40 layers x 256). Once all of them are in VRAM, the engine stops asking the CPU in every layer which experts to fetch
   ("zero-doorbell graph" in its log). 272 → 295, and long prompts gain more (244K: 177 → 195–200).

Things that did not help on this card: a 12-token draft window, a lower drafter confidence, and four smaller engine
switches (each 2% or less).

## Reproduce it

- **Model:** [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF),
  the `Q3_K_XXS` build (14.5 GB) plus the Q8_0 n-gram table (21.8 GB, stays on the SSD / in RAM)
- **Drafter:** RadixArk/Qwen4-35B-A3B-Dflash2, packed to q4_0
- **Engine:** [Strata](https://github.com/Niko1221/Strata), lab branch
  [cobra91/Strata-DualGPU](https://github.com/cobra91/Strata-DualGPU) (commit a5233a6: PRs #9141 + #8859 + #8806),
  built with CUDA 12.9 for `70-real` (Volta)
- **Configs, scripts and every log:** [DualGPU-V100-A4500](https://github.com/Abdelhayali/DualGPU-V100-A4500),
  folder `results/v100-kernel-20261217`; the config is
  `configs/strata/qwen4-v100-lab8860-dflash2-q3-k-xxs-maxspeed-1m.json`

Engine arguments:

```
strata.exe --serve --pack <model>/pack --native <model>/trunk40.gguf --native-dense-gguf <model>/trunk40.gguf
  --ple-gguf Qwen4-35B-A3B-ngram-Q8_0.gguf --ple-io direct
  --kv int8 --kv-resident 16384 --max-context 1048576 --prefill 4096
  --expert-cache 10240 --vram-reserve-mib 450 --expert-profile <uniform profile> --prompt-cache 4
  --draft dflash2 --draft-model qwen4-dflash2-q4_0.pack --mtp-draft-vocab draft_vocab_en.bin
  --spec 8 --draft-conf 0.35 --deterministic
```

For image input, give the server a vision section without `"gpu": true`, so the picture model loads on the CPU.

Check the log for `100% VRAM resident: zero-doorbell graph`. If it is missing, some experts did not fit: free more of
the card (close other GPU programs, lower `--kv-resident`).

## Limits

- **Prose is half the speed of code** (150 vs 295). The drafter guesses prose worse: about half its tokens are accepted,
  against 80% on code.
- **Only 424 MB of the card stays free.** That is fine on a card with no display. With a monitor attached, Windows can
  move GPU memory to RAM and speed collapses.
- **It needs the small Q3_K_XXS build.** The more accurate IQ3_XXS is 690 experts short of fitting and reaches 247 tok/s.
  Q4_K_S fits only 62% of its experts and reaches 163 tok/s: it waits 14.5 ms of every 35 ms pass for experts over PCIe.
- Speeds are from a short prompt, second run. Our suite average, with reasoning on, is 204 tok/s.
