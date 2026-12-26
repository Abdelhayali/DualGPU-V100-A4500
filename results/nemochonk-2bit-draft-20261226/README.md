# Can a 2-bit copy of NemoChonk draft for the 3-bit one? (2026-12-26)

Idea: keep a 2-bit copy of a large MoE model on the cards, let it write a few words ahead, and let the better copy check them in one go.
The text stays the better copy's own. This is the measurement before building anything.

Models: ISTA-DASLab NemoChonk-Nano-95B-A7B-Preview GSQ-RCO, IQ3_XXS (37.0 GB, our Launcher option) and IQ2_XXS (28.1 GB).
Cards: RTX A4500 20 GB + Tesla V100 16 GB, our two-card engine on Strata 0.2.41, 32K context, reasoning medium, temperature 0.
The 3-bit model wrote eight answers of 500 words (tokens); both models then read the same text and their best word at every place was compared.

| Answer | 2-bit picks the 3-bit's word |
|---|---|
| Python | 88.8% |
| C | 92.6% |
| Explanation | 82.8% |
| Story | 76.8% |
| Word problem | 93.2% |
| SQL | 90.4% |
| List | 91.0% |
| JavaScript | 86.0% |
| **All 4,000** | **87.7%** |

The 3-bit model agrees with its own text 98.6% of the time when it reads it back in one go (rounding), so that is the ceiling.

| Setup | Writing speed |
|---|---|
| 3-bit, one word at a time | 54-59 tok/s |
| 3-bit with DMTP-5 drafts (Launcher option, hard suite) | 95 tok/s |
| 2-bit alone, one word at a time | 85-87 tok/s |
| 2-bit drafts 2, 3-bit checks (calculated, not run) | about 62 tok/s |
| 2-bit drafts 4, 3-bit checks (calculated, not run) | about 54 tok/s |

Calculated from: 11.6 ms per word for the 2-bit model, 2.63 / 3.88 words kept per check with 2 / 4 drafted, 19.4 / 25.7 ms for a check of 3 / 5 words (the
engine's own `spec cost` lines of 2026-12-24). It also leaves out that the 3-bit experts would have to move to RAM to make room.

**Result: the agreement is good enough, the speed is not.** The 2-bit drafter costs almost as much per word as the model it helps,
while DMTP-5 drafts cost 1.2-1.6 ms. The idea needs a big model whose own step is many times slower than its 2-bit copy, and a 2-bit copy
that fits on the cards; on 36 GB that means about this model size, which already runs well.

## The 2-bit file in this engine

The file uses IQ1_S for 4 of 1,048 tensors, which the engine refuses (`unsupported gguf dtype 19`). IQ1_S has an exact equal in IQ1_M;
`iq1s_to_iq1m.py` appends the converted tensors and points the header at them, every value checked.
The 2-bit model then fits on the two cards with 6 GB of the A4500 free.

Scripts: `make_prompts.py`, `run.sh`, `next.py`, `agree.py`; raw output in `*.out`, `*.log`.
