# Why UD-Q4_K_XL coding scored 75.0 (2026-12-11)

A4500 text, V100 pictures, 1M context, YaRN off, reasoning on (5x tokens), coding category only (16 tasks, 6.25 points each).

| Run | Engine | Change | Coding | Failed | Gen tok/s |
|---|---|---|---|---|---|
| baseline | 0.1.77 | none (same config as the 75.0 run) | 87.5 | regex, spiral_gen | 107.3 |
| q4mtp | 0.1.77 | Q4's own MTP drafter | 87.5 | bigmul, sudoku | 85.0 |
| old0174 | 0.1.74 | old config of the 93.8 run | 75.0 | calc, sudoku, trie, rle | 84.2 |
| nodense | 0.1.77 | no --native-dense-gguf | 87.5 | bigmul, sudoku | 97.6 |
| nospec | 0.1.77 | no MTP | did not start: this pack needs --spec >= 2 | | |

Result: no setting causes it. Q4_K_XL coding changes from run to run (75.0 to 93.8 on the same
config and engine; the old engine that once scored 93.8 scored 75.0 here). The failed tasks change
every run. GSQ IQ3_XXS scored 93.8 in every run so far (256K twice, 512K, 1M on both cards).
