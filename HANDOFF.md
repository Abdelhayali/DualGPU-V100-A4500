# Handover: DualGPU, Rafiq app, benchmarks, engines and GitHub

Last updated: 2026-12-14. Written so another assistant (or person) can continue without the chat history.
Read this first, then `README.md` (all results), `docs/HISTORY.md` (older measurements), and for the app
`D:\openagentd-fork\HANDOFF.md` + `FORK.md` (older, from before the Rafiq rename; this file is newer where they differ).

## 1. The user and how to work with them

- Windows 11, often remote from a phone (Claude Remote Control). Messages **short and plain**; send files (APK, MSI,
  screenshots) with the file-sending tool. Give an update when each task finishes; never guess numbers.
- "Don't ask me anything": pick sensible defaults and go. Be quick. Do only what is asked.
- **Don't stop the user's running servers/apps without permission** (model servers, Rafiq, CircuitPilot, Open WebUI).
  For engine tests the user usually says "stop anything you need"; restart their model afterwards.
- Secrets stay private: never in commits, logs, URLs or messages. Never print these files:
  - `C:\Users\Abdelhay_\.config\openagentd-fork\online-key.txt` (Rafiq API key)
  - `C:\Users\Abdelhay_\.config\openagentd-fork\fixed-url-secret.txt` (Worker update secret)
  - `C:\Users\Abdelhay_\.config\openagentd-fork\rafiq-updater.key` (+ its password; signs Rafiq updates)
  - `D:\openagentd-relay\admin-password.txt`, `hf-token.txt`
- Git identity for every commit, and the trailer at the end of the message:
  `git -c user.name=Abdelhayali -c user.email=273542685+Abdelhayali@users.noreply.github.com commit ...`
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
- MSI installs need UAC; when that fails remotely (`msiexec` 1602) ask the user to double-click the MSI at the PC.

## 2. The machine

| | GPU | VRAM | bandwidth | arch | notes |
|---|---|---|---|---|---|
| CUDA0 | RTX A4500 | 20 GB | 640 GB/s | sm_86 | WDDM, drives the display (~1.4 GB used) |
| CUDA1 | Tesla V100-SXM2 on a PCIe adapter | **16 GB** | 900 GB/s | sm_70 | TCC mode: WSL/Docker can't see it |

- Xeon E5-2660 v4 (slow: prefill must stay on GPU), X99, 64 GB RAM, PCIe 3.0 x16 each. C: is an SSD (n-gram tables
  live in `C:\ssd-models`), D: is large (~1.2 TB free; models, engines, repos).
- **`nvidia-smi` numbers the cards the other way round** (0 = V100, 1 = A4500). Configs use CUDA order (A4500 = 0);
  Strata configs use `"gpu": 0` = V100 in their own numbering, so always copy an existing config instead of guessing.
- CUDA 12.9 in `D:\pxa\cuda-12.9` (CUDA 13 dropped Volta). VS 2022 BuildTools (`vcvars64.bat`). vcpkg `D:\tools\vcpkg`.
- Never use `-sm tensor` in llama.cpp (power trips).

## 3. GitHub repos (owner Abdelhayali, all PUBLIC now; `gh` CLI is logged in)

| repo | local folder | branch | what |
|---|---|---|---|
| `Abdelhayali/DualGPU-V100-A4500` | `D:\DualGPU` | `master` | launcher, configs, benchmarks, results, README tables. Release `engines-20261212` holds engine zips for new PCs; `kernel-da8fd08` the llama.cpp bin zip. |
| `Abdelhayali/rafiq` (renamed from openagentd-fork) | `D:\openagentd-fork` | `main` | **Rafiq** agent app (Windows MSI + Android APK). Releases = auto-update feed. Latest **v3.68.11**. |
| `Abdelhayali/V100-LLM` | `D:\V100-LLM` | | older single-V100 project; DualGPU borrows its Python runtime and eval tasks |

Never commit: `models/`, `kernel/src*`, `kernel/build*`, `kernel/bin*`, raw logs, `hf-token.txt`, `user-params.json`,
`user-models.json`, `pair-phone-qr.png`, `catalog.json` changes made by hand (regenerate it, see 5).
`git status` in DualGPU shows many untracked engine download/build folders in `kernel/`: local only, leave them.

## 4. What runs now (2026-12-14)

- **One launcher only: Rafiq's own copy** in `C:\Program Files\Rafiq\sidecar\launcher\` (`gui\launcher.py`,
  `catalog.json`, `configs\`, `runtime\python\python.exe`). Rafiq starts it with env `DUALGPU_DATA=D:\DualGPU`, working
  dir `D:\DualGPU`, `--no-browser`. `D:\DualGPU` provides **only models and engines** (the user's wish). The copy is
  refreshed when Rafiq is rebuilt; the `D:\DualGPU\gui` launcher exits if port 7860 is already taken.
  **From Rafiq 3.68.14 the launcher runs from `C:\Users\Abdelhay_\.config\openagentd-fork\launcher\`** (gui, catalog.json,
  configs, tools; Python stays in Program Files). Rafiq copies it there from the install once per Rafiq version
  (`.rafiq-version` stamp), so a Rafiq update overwrites it with the DualGPU repo state at build time. To add a preset
  without admin or rebuild: edit the DualGPU repo, run make-catalog.ps1, push, then copy `catalog.json` and the changed
  `configs/` files into that folder. catalog/configs are read on every request (no restart); gui code needs a launcher
  restart.
- Launcher UI http://127.0.0.1:7860, Duo chat at `/duo`. API (OpenAI-compatible router) **http://127.0.0.1:8899/v1**.
- **Two slots**: Model 1 = port 8900, Model 2 = 8901, both behind the 8899 router. `/v1/models` lists the loaded ones;
  twins of the same model are listed as `model:preset`; requests go to the model they name.
  `POST /api/start {id, preset, kernel, params, slot}`, `POST /api/stop {slot}`, `GET /api/status` (has `slots`).
- Loaded at hand-over: Qwen4 default preset on the V100 (slot 0). A4500 free.

### Qwen4-35B-A3B launcher presets (`configs/qwen4-35b-a3b.json` → `strata_presets`, kernel `strata-q4-0177`)

| preset | config (`configs/strata/`) | hardware | hard suite (reasoning on) | speed |
|---|---|---|---|---|
| `strata-lab-dflash2-v100only-1m` **default** | `qwen4-v100only-lab8860-dflash2-kvint8-1m.json` | V100 alone, GSQ IQ3_XXS, DFlash2, KV int8, pictures | **96.1** (coding 93.8) | code 163-194, prose 95-103, 1M prompt 157 / 1,360 t/s |
| `strata-lab-mtp-a4500-1m` | `qwen4-a4500-lab8860-mtp-1m.json` | A4500, GSQ IQ3_XXS, MTP, pictures on V100 | 94.9 (coding 93.8) | code 241-242, prose 156-160, 1M 131 / 1,490 |
| `strata-lab-mtp-a4500only-1m` | `qwen4-a4500only-lab8860-mtp-vis-1m.json` | A4500 only (pictures on A4500), so 2 Qwen4 can run | as above | as above |
| `strata-ud-q4kxl-v100only-1m` | `qwen4-v100only-ud-q4kxl-0177-1m.json` | V100, UD-Q4_K_XL, old Strata 0.1.77 | 94.6 (coding 75.0) | 64-90, RAM-bound |
| `strata-ud-q4kxl-a4500-1m` | `qwen4-a4500-ud-q4kxl-0177-1m.json` | A4500, UD-Q4_K_XL, 0.1.77 | 96.4 (coding 87.5) | 85-117, RAM-bound |

- "lab" engine = Strata `cobra91/Strata-DualGPU` branch `lab/best-qwen4-8860` (a5233a6), **our own CUDA 12.9 build**:
  `kernel\build-strata-lab8860.bat` → `kernel\build-strata-lab8860\strata.exe`, server wrapper
  `kernel\src-strata-lab8860\terminal`. **Not in a GitHub release yet**: the lab presets work only on this PC.
- Model files: `models\qwen4-35b-a3b\gsq-rco-iq3-xxs\` (pack, trunk40.gguf, mtp-rt-blk40), n-gram table
  `C:\ssd-models\qwen4-iq3\Qwen4-35B-A3B-ngram-Q8_0.gguf` read with `--ple-io direct`.
- Key settings learned (don't undo): **KV int8, not q4_0** (q4_0 drops coding to 68.8); **YaRN off** (Qwen4 is native
  1M; YaRN x4 cost coding); **DFlash2 only on the V100** (on the A4500 it changes answers: coding 62-81; use MTP there);
  `--conversation-cache-mib 4096` (long chats aren't re-read after Rafiq's small side requests);
  **n-gram table Q8_0, not BF16** (BF16 same speed, coding 68.8-75.0 vs 93.8; tested 2026-12-14).
- Other models in the launcher: Qwen4 Uncensored (tanarchy GSQ IQ3_XXS, V100, 93.2), Inkling-2-Mini variants, Qwen3.x,
  OpenMed Qwen3-1.7B WSP Clinical (A4500, research only, not for clinical use), etc. See README leaderboard.

## 5. Layout of `D:\DualGPU`

```
gui/launcher.py, ui.html, duo.html, shop.py   launcher (HTTP :7860, router :8899, slots :8900/:8901)
catalog.json          GENERATED: powershell -NoProfile -ExecutionPolicy Bypass -File tools/make-catalog.ps1
presets.json          llama.cpp presets per model
configs/<model>.json  files+hashes, sampling, presets ("strata_presets" for Strata), "hidden": true to hide
configs/strata/*.json Strata setups: exe, cwd, gpu, args, vision{exe, cuda_device}, log
tools/eval/run_eval_hard.py + tasks_hard.py   the hard suite
tools/serve.ps1, tune.ps1, eval.ps1, make-catalog.ps1, fill-hashes.py, build-kernel.bat
kernel/               engines (not in git)
models/<id>/          model files (not in git)
results/<test-name-date>/   one folder per test: run.py, metrics.jsonl, hard/*.json, README.md
README.md             leaderboards + the Qwen4 table;  docs/HISTORY.md  older results
```

## 6. How to benchmark (the routine used for every new engine / model)

The user's order: **1) speed test → 2) coding only at 1M → 3) full suite → 4) add to launcher** only if it beats
what we have. Stop early when a step is clearly worse. Always compare with the same model/settings on our current setup.

1. **Make a config**: copy the closest `configs/strata/*.json` (or a llama.cpp preset), change one thing, absolute paths.
2. **Start it through the launcher** (it owns ports): helper `results/sweep-20261209-v100/run.py`:
   ```python
   import sys; sys.path.insert(0, r"D:\DualGPU\results\sweep-20261209-v100"); import run as R
   R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", "strata-lab-dflash2-v100only-1m", "strata-q4-0177"
   R.bench.ROOT = HERE                       # results folder
   ok, info = R.start("D:/DualGPU/configs/strata/<config>.json")   # passes --strata-config
   R.bench.speed(R.bench.LIVE, "label")      # short chats: code / prose / technical x3
   R.ALL_SIZES = [16, 256]; R.sweep("label", 1048576)   # clean prompts 16K/256K (add 1024 for 1M)
   R.post("/api/stop", {})
   ```
   Writes `metrics.jsonl` (decode = writing tok/s, prefill = reading tok/s, ttft).
   Examples: `results/ple-bf16-20261214/run.py`, `results/strata-lab8860-final-20261212/run.py`.
3. **Coding only**, reasoning on: env `EVAL_THINKING=1 EVAL_TOKEN_SCALE=5`, then
   `python -I tools/eval/run_eval_hard.py --port 8899 --label <name> --out-dir <folder>/hard --skip reasoning ifeval search agent vision longctx`
   (16 tasks, one task = 6.25 points). Re-run 2-3x before concluding: scores swing (temperature 1.0).
   Template: `results/ple-bf16-20261214/recheck.py`.
4. **Full suite**: same command without `--skip` (72 tasks, 7 categories, ~1-2 h). Report each category as it finishes.
   Vision needs pictures on (`--vision` + `vision` block in the config). Long-context needle checks: see
   `results/strata-lab8860-20261212/run1m.py`.
5. **Record**: `results/<name>-<date>/README.md` with a table vs current setup; commit results + configs, push.
6. **Add to launcher** (only if better): add a `strata_presets` entry (or preset) in `configs/<model>.json`, regenerate
   `catalog.json`, push; for the user's running launcher copy it into Rafiq's sidecar (section 4) or rebuild Rafiq.

Speed reference (Qwen4 GSQ IQ3_XXS, 1M): V100 lab+DFlash2 code 163-194 / prose 95-103; A4500 lab+MTP code 241 / prose
156-160; old 0.1.77 V100 ~150 / ~105. Quality reference: 96.1 (V100), 94.9 (A4500), coding 93.8 (only sudoku fails).

## 7. Engines tested recently (all in `results/`, none beat the current setup unless noted)

| date | engine | result |
|---|---|---|
| 12-12 | Strata lab-8860 (cobra91) | **adopted**: V100 +25-40% writing, same quality with KV int8 |
| 12-12 | Strata 0.1.79 (Niko1221 v0.2.30) | V100 141-152 code, 256K writing halves; A4500 = current. Both cards: 84-140, slower |
| 12-13 | Maya 1.2.15 (mw00/project-maya) | V100 62-84 tok/s, 691 t/s 8K read: 2-3x slower than Strata |
| 12-13 | volta-revival (ddominet) | needs 32 GB V100; on 16 GB 9-50 tok/s |
| 12-12 | Betelgeuse 0.10.0 | A4500 40-73, V100 35-61 |
| 12-11 | Swift Qwen4 (ukisai) GSQ IQ3_XXS | 94.0, 1M prompt crashes server |
| 12-14 | n-gram table BF16 | same speed, coding 68.8-75.0: kept Q8_0, BF16 file deleted |
| earlier | TensorFold FITQ, YASAKANI, Basalt NVFP4 | TensorFold build issues; YASAKANI no V100 build; Basalt needs Blackwell |

**2026-12-18: the app is now called HomeAI (3.68.15).** Product name, program file (`HomeAI.exe`), install folder
(`C:\Program Files\HomeAI`), release files (`HomeAI_<ver>_x64.msi`, `HomeAI_<ver>_Android.apk`) and icons
(`tools/homeai_icons.py`) changed. Unchanged on purpose: the GitHub repo `Abdelhayali/rafiq`, the app IDs, the data
folders (`~/.config/openagentd-fork`, `~/.local/share/openagentd-fork`), the MSI upgrade code, the Worker address,
existing `D:\Rafiq Projects` / `RafiqData` folders. "Rafiq" below means HomeAI. Also new in 3.68.15: the system prompt
keeps the chat's first date (a hidden `<date>` note tells later days) so the prompt cache survives midnight; daily chat
database copies in `D:\HomeAI Backups`; the launcher refuses a second `--ple-io ram` model when free RAM is short.
Publish with `tools/publish-release.sh <ver> release/notes-<ver>.md` (after `build-desktop.bat`, `build-apk.bat`,
zipalign + apksigner, and `app_name` in `mobile/src-tauri/gen/android/app/src/main/res/values/strings.xml`).

## 8. Rafiq app (`D:\openagentd-fork`, repo `Abdelhayali/rafiq`, public, Apache-2.0 fork of lthoangg/openagentd)

Rust backend `appv3` (`agentd`), Tauri desktop (MSI) + Android (APK), React/TS web UI `web/`. App IDs
`dev.abdelhay.openagentd.fork` / `...forkmobile`; data in `~/.config/openagentd-fork`. Installed: **3.68.11** at
`C:\Program Files\Rafiq`.

Features added by us (beyond approvals/folder lock/web-access switch from earlier):
- **Bundled launcher** (section 4); on a new PC models/engines download from GitHub releases into `DUALGPU_DATA`.
- **Settings → Model API** tab (PC + phone): API URL + key with Copy, QR for the phone, Main/Online, **Two models**
  (load Model 1 / Model 2), **Helper model** (helper agents started by the team tool run on Model 2).
- **Fixed public API address** `https://rafiq.circuitpilot.workers.dev/llm/v1` (key = online-key). A Cloudflare Worker
  (`D:\rafiq-fixed-url\worker.js`, `wrangler.toml`, KV namespace) forwards to the current quick tunnel; Rafiq re-points
  it on every start using `fixed-url-secret.txt` (`desktop/src-tauri/src/tunnel.rs`). Deploy with `npx wrangler deploy`
  from that folder (Cloudflare account already logged in).
- **Auto update**: checks GitHub releases at start and every few hours; Settings → About → **Check for updates**. PC:
  signed MSI (`.sig`, key `rafiq-updater.key`); Android: downloads the APK and opens the installer.
- **Duo chat** (Settings tab + launcher `/duo`): you + Model 1 + Model 2, one answers, the other checks/fixes.
- Models & computer sheet in chat: load into Model 1/2, Stop each; Local model list follows the loaded models.
- Arabic/English: each paragraph gets its own direction. Phone uploads: names sanitized (Android `document:123`
  names used to land in a hidden NTFS stream), PDFs saved as `.pdf`.

### Build and release
- Always via `cmd //c "D:\\openagentd-fork\\fork-build.bat D:\\openagentd-fork\\build-desktop.bat"` (and
  `build-apk.bat`); the wrapper sets MSVC, Rust, Bun (`D:\tools\bun-windows-x64`), Zig, JDK 17
  (`D:\tools\jdk-17.0.21.1+2`), Android SDK/NDK. Builds take 20-40 min each: run in background.
- **Bump the version** in `desktop/src-tauri/tauri.conf.json`, `mobile/src-tauri/tauri.conf.json` (+ Cargo/package
  versions as in the last release commit) before building.
- APK: zipalign + apksigner (build-tools 36.0.0, keystore **`C:\Users\Abdelhay_\AppData\Roaming\SPB_Data\.android\debug.keystore`**, pass `android`; NOT `C:\Users\Abdelhay_\.android\debug.keystore`: other key, phone refuses the update "package conflicts"; cert SHA-256 starts 306e957d); keep R8/minify off in the
  generated `build.gradle.kts`. Check the APK really contains new web code before releasing (once it shipped stale).
- Outputs: `D:\openagentd-fork\release\Rafiq_<ver>_x64.msi` (+ `.sig`) and `Rafiq_<ver>_Android.apk`.
- Release: `gh release create v<ver> -R Abdelhayali/rafiq --notes-file release/notes-<ver>.md <msi> <msi>.sig <apk>`
  plus the update feed files the updater reads (see the v3.68.11 release for the exact asset set). Verify both feeds
  report the new version. Send the APK to the user.
- Web typecheck: `bun x tsc --noEmit -p .` in `web/`. Stop leftover Gradle/Java daemons after APK builds.

## 9. Other local services
- **Open WebUI** `D:\OpenWebUI` (:8080, backed by :8899); a linked session "open-webui" works on it.
- **CircuitPilot** (user's PCB app) may load its own llama-server on a GPU; ask before stopping it.
- `D:\LocalAI-Bridge-V100`, `D:\openagentd-relay`: old, unused now.

## 10. Open items / ideas
- Q4_K_XL presets still use old Strata 0.1.77: test UD-Q4_K_XL on the lab-8860 engine (speed, coding, full).
- Publish the lab-8860 engine build in a DualGPU release so the lab presets work on a new PC.
- Rafiq 3.68.11 phone fixes (Settings, Model 1/2 loading) were checked in a phone-size browser, not on the real phone.
- Helper-model flow (team tool on Model 2) not yet tested end to end in a real task.
- Tailscale on the PC was stuck "starting" (needs an admin `Restart-Service Tailscale`); not needed since the Worker.
