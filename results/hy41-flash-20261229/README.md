# Hy4.1 Flash GSQ-RCO IQ2_XXS on the RTX A4500 + Tesla V100, 2026-12-29

Model: `ISTA-DASLab/Hy4.1-flash-GSQ-RCO-GGUF`, `Hy4.1-flash-GSQ-RCO-IQ2_XXS.gguf` (220B MoE, 44.4 GB, checksum verified). Lookup table: the
half-size one of `AngelSlim/Hy4.1-flash-GGUF` (`Hy4.1-flash-IQ2_CH-00002-of-00002.gguf`, 63.4 GB, checksum verified) instead of the 126.7 GB BF16
table of the GSQ-RCO repo; it loads and simple questions are answered correctly, but accuracy against the BF16 table was not measured.
Engine: official Strata v0.2.45 (`strata-hy4` 0.1.97, CUDA 12). A4500 main, V100 second card (`--hy4-peer-device 1`, 15 of 41 expert layers); the
experts that do not fit are in PC RAM. PC: 64 GB RAM, Xeon E5-2660 v4, PCIe 3.0 x16; model file on a hard disk, table on a SATA SSD.

One answer each, temperature 0, effort low; reading measured with a 23.6-23.7K-token prompt:

| Setup | Context | Experts in RAM | Write code (2 answers) | Write text | Read | Lowest free A4500 |
|---|---|---|---|---|---|---|
| Default, DFly2.1 drafter | 64K | 12.5 GB | 21.1 / 21.5 tok/s | 19.4 | 343 tok/s | 1,458 MiB |
| Drafter, 12.5 GiB experts asked on the A4500 | 64K | 10.4 GB | 18.1 / 19.9 | 16.7 | 133 | 1,556 MiB |
| Same + CPU experts (12) | 64K | 10.4 GB | 17.0 / 19.6 | 19.2 | - | 2,116 MiB |
| **No drafter, 13.5 GiB asked (Launcher: fast 64K)** | 64K | 9.4 GB | **34.3 / 36.6** | 33.4 | 128 | 1,124 MiB |
| No drafter, automatic size | 64K | 11.5 GB | 30.5 / 31.7 | 30.4 | 222 | 1,330 MiB |
| No drafter, automatic size + CPU experts (12) | 64K | 11.5 GB | 11.1 / 13.0 | 10.1 | 245 | 1,253 MiB |
| **No drafter, automatic size (Launcher: 256K)** | 256K | 13.4 GB | **25.5 / 26.8** | 26.0 | **495** | 2,060 MiB |

- The drafter costs speed here: checking several drafted tokens needs more experts from RAM per round than the accepted tokens save.
- Reading is fast only while enough A4500 memory stays free; otherwise the engine reads many layers in a slower way (`streamed_layers` in its log).
- Loading from the hard disk took about 12 minutes, about 6 with our load helper (`kernel/patches/strata-0245-hy4-load-helper.patch`: reads the
  file in order ahead of the engine, and hands file-backed pages back to Windows while free RAM is under 8 GB).
- The first try was stopped by our 2.5 GB RAM guard while loading; the helper keeps about 8 GB free.

Not tested: the hard suite, and a chat that fills 256K. 

Through the Launcher (256K option, `launcher-256k.txt`): loaded in 461 s, code 25.9 tok/s, two of two pictures read correctly at about 30 s each
(picture reader on the CPU), lowest free RAM 7.5 GB. The fast 64K option was measured with the script, without the picture reader.
Configs: `configs/strata/hy41-iq2xxs-both-0245-nodraft-256k.json`, `configs/strata/hy41-iq2xxs-both-0245-nodraft-fast-64k.json`; raw lines: `speed.txt`; scripts: `hy.py`, `launcher_test.py`.

The model files and the engine were removed from this PC on 2026-12-29 after these tests; the Launcher options are gone.
