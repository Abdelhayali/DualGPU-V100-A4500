# Models on the SSD for faster loading (2026-12-25)

The model files of four Launcher models were copied from the 4 TB hard disk (D:) to the 128 GB SATA SSD (E:), and the
Strata run settings of those models now read them from there.

## Load times

Loaded through the Launcher's own API, timed from "start" until the model answered "ready" (`load_times.py`). One model
at a time, nothing else running. Writing speed is not touched by the drive.

| Model (Launcher option) | On the SSD | Load from the hard disk | Load from the SSD | Writes, tok/s |
|---|---|---|---|---|
| NemoChonk Q3 (GSQ-RCO IQ3_XXS, both cards) | 39.9 GB | 444-451 s | **175 s** | 95 in the accuracy test |
| Muse Q8 (exact, both cards) | 33.2 GB | 306 s | **181 s** | 68 in the accuracy test |
| Qwen4 Q3 (IQ3_XXS, A4500 default) | 18.6 GB | 150 s | **87 s** | 295 (the option's own figure) |
| Muse INT4 (the Launcher default) | 19.2 GB | 122 s | 118 s | 111 in the accuracy test |

Where the "hard disk" numbers come from: Qwen4 was timed right before the switch (its file was not in Windows' file
cache). NemoChonk and Muse Q8 are loads from earlier the same day. Muse INT4 is the Launcher's own record from earlier
the same day; how much of its file was still in the file cache then is not known.

**Muse INT4 did not get faster.** Its loading was never held back by the drive: the engine fills the card at about
190 MB/s whether the file comes from the hard disk (225 MB/s there) or from the SSD.

## One more gain, tested but not built in

The engines read the model file in small pieces. If the same files are read ahead in big blocks while the engine
loads (`prefetch_load.py`), the engine finds them in Windows' file cache:

| Muse INT4, from the SSD | Load |
|---|---|
| as it is now | 118 s (113 s on a second load) |
| with the files read ahead during the load | **74 s** |

One load, started cold (the files were dropped from the cache first). The read-ahead itself ran at 395 MB/s next to
the engine. This is not part of the Launcher: it would need a small change there. Not tried on the other models.

## The drives

Read straight from the drive, 4 GB from the middle of a file, no file cache (`read_speed.py`):

| Drive | Read speed |
|---|---|
| SSD (E:, SATA, 128 GB) | 471-478 MB/s |
| Hard disk (D:), Muse Q8 and NemoChonk files | 139-148 MB/s |
| Hard disk (D:), Muse INT4 and Qwen4 files | 225 MB/s |

The files are not scattered on the hard disk (5 to 11 pieces each, `extents.py`); the newer files simply lie on its
slower inner part. The SSD writes slowly (about 45-50 MB/s over the whole copy, the copy took 56 minutes), which
matters only once.

## What was copied and how it was checked

`ssd_copy.py` with `plan-1.json` (92.3 GB) and `plan-2.json` (18.6 GB): 73 files, 110.9 GB, to `E:\Launcher\models\`
in the same folder layout. Each file was read once from the hard disk, written to the SSD, read back from the SSD, and
the SHA-256 of what was read back had to equal the SHA-256 of what was read from the hard disk: 73 of 73 equal
(`copy-1.json`, `copy-2.json`). The eight big files that have a published SHA-256 (the Launcher catalog, and Hugging
Face for the NemoChonk file, `hf-gsq-sha256.txt`) match it too. 17 GB of the SSD is free.

- NemoChonk: the IQ3_XXS GGUF, the DMTP5 pack, the Vision pack (and the small tokenizer folders).
- Muse Q8: the whole `muse-glimmer-1.5-q8` folder.
- Muse INT4: the INT4 GGUF, its DFlash drafter, the picture reader (not the 3-bit V100 files, not the uncensored file).
- Qwen4 Q3: `gsq-rco-iq3-xxs` `trunk40.gguf`, `pack`, `mtp-rt-blk40`, plus `mmproj-F16.gguf` and the DFlash 2 pack.
  The Qwen4 lookup table was already on the C: drive.

**Nothing was removed from the hard disk.** The originals stay in `D:\Launcher\models\`: the older llama.cpp options
of Muse still read them, and they are the way back.

## What reads the SSD now

`ssd_paths.py --apply` changed only paths, and only to copies proven identical: 14 run settings in `configs/strata/`
(`paths-changed.json`): the three Muse INT4 Strata options, the two new Muse Q8 options, NemoChonk, and the eight
Qwen4 options that use the IQ3_XXS files. Small files (tokenizers, NemoChonk's use counts) stay on D:. Every path in
the 14 files was checked to exist, in the repo copy and in the Launcher's copy.

Not switched: the llama.cpp options (Muse 4-bit "fast", "safe", "uncensored", Muse Q8 224K). They take the model from
the Launcher's own models folder on D:.

To go back: `git checkout` the 14 files in `configs/strata/` to the commit before this one and copy them to
`D:\Launcher\service\configs\strata\`. If the SSD is taken out, the switched options do not start until that is done.

## Files

`ssd_copy.py`, `plan-1.json`, `plan-2.json`, `copy-1.json`, `copy-2.json`, `ssd_paths.py`, `paths-changed.json`,
`load_times.py`, `prefetch_load.py`, `load-times.jsonl`, `read_speed.py`, `extents.py`, `hf-gsq-sha256.txt`.
