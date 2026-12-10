# Why GSQ IQ3_XXS on the V100 alone scored 68.8 on coding

The 256K config was copied from the 1M preset and kept `--rope-scaling yarn --rope-scale 4` (the x4 YaRN stretch that 1M needs).
That stretch costs coding: the same 5 tasks fail every time (regex, bigmul, trie, rle, json_min) with --deterministic.
Without it (256K is the model's own range) coding is 93.8 twice (only sudoku fails), as in v100-investigation/yarn
(v100-256k-noyarn-det 93.8). The model and the V100 are fine; the 1M presets (yarn x4) keep the lower coding score.
