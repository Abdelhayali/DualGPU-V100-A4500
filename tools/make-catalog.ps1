# Writes catalog.json for the GUI (gui\launcher.py, START-GUI.bat) from configs\<model>.json, presets.json,
# configs\files.json (sizes + hashes, tools\fill-hashes.py) and the tune results. Presets from presets.json come first;
# every other config that passed tune.ps1 follows as an extra preset. Parameters come from Get-SrvArgs, so the GUI starts
# exactly what tune.ps1 / start.bat tested. Usage: tools\make-catalog.ps1
. "$PSScriptRoot\common.ps1"
$presets = Get-Content "$Root\presets.json" -Raw | ConvertFrom-Json
$hashes = Get-Content "$Root\configs\files.json" -Raw | ConvertFrom-Json

function Get-Results($id) {   # latest tune run per config
    $r = @{}
    $f = "$Root\results\tune-$id.jsonl"
    if (Test-Path $f) { Get-Content $f | Where-Object { $_.Trim() } | ForEach-Object { $j = $_ | ConvertFrom-Json; $r[$j.config] = $j } }
    return $r
}

function Get-Params($m, $c) {   # llama-server args minus the parts the launcher adds itself (-m, --mmproj, --host, --port)
    # a config with its own gguf keeps its -m: the launcher puts the model's default -m first, llama.cpp takes the last one
    $a = @(Get-SrvArgs $m $c); $md = "$Root\models\$($m.id)\"; $out = @(); $skip = @('--mmproj', '--host', '--port')
    if (-not $c.gguf) { $skip += '-m' }
    for ($i = 0; $i -lt $a.Count; $i++) {
        $flag = $a[$i]; $val = ''
        if ($i + 1 -lt $a.Count -and $a[$i + 1] -notmatch '^--?[a-z]') { $val = $a[$i + 1]; $i++ }
        if ($skip -contains $flag) { continue }
        if ($val.StartsWith($md)) { $val = '{model:' + $val.Substring($md.Length) + '}' }
        $out += , @($flag, $val, '')
    }
    return , $out
}

function Get-Kernel($m, $c) {   # catalog kernel id: dualgpu, or dualgpu-<variant> for a config/model on kernel\bin-<variant>
    $v = if ($c.kernel) { $c.kernel } else { $m.kernel }
    if ($v) { "dualgpu-$v" } else { 'dualgpu' }
}

function Get-Bench($r) {
    if (-not $r -or -not $r.mean) { return '' }
    $s = "$($r.mean) tok/s (code $($r.code) / chat $($r.chat))"
    if ($r.accept) { $s += ", draft accept $($r.accept)%" }
    if ($r.pp) { $s += ", 7k prompt $($r.pp) t/s" }
    return "$s, VRAM $($r.vram_peak_mib) MiB (A4500+V100)"
}

$models = @()
$defaultModel = $null
foreach ($f in Get-ChildItem "$Root\configs\*.json" -Exclude files.json) {
    $m = Get-Content $f.FullName -Raw | ConvertFrom-Json
    if ($m.hidden) { Write-Warning "$($m.id): hidden ($($m.hidden))"; continue }
    if ($m.wip) { Write-Warning "$($m.id): work in progress ($($m.wip)), skipped"; continue }
    if ($m.default_model) { $defaultModel = $m.id }
    $res = Get-Results $m.id
    $pm = $presets.models.($m.id)
    $files = @($m.files | ForEach-Object {
        $h = $hashes."$($m.id)/$($_.file)"
        if (-not $h) { throw "no size/hash for $($m.id)/$($_.file): run python tools\fill-hashes.py $($m.id)" }
        [ordered]@{ name = $_.file; repo = $_.repo; size = $h.size; sha256 = $h.sha256; url = $h.url } })
    # files the configs never use (no draft config -> no draft file) are still listed, so "Download missing" gets them all
    $list = @()
    if ($m.engine -eq 'maya') {
        # Maya (its own engine + Python server): each preset is a template in configs\maya, started by name
        foreach ($p in @($m.maya.presets)) {
            $list += [ordered]@{ id = $p.name; name = "$($p.name): $($p.summary)"; kernel = 'maya'; kernels = @('maya')
                                 bench = $p.bench; params = @(, @('--preset', $p.name, '')) }
        }
        $models += [ordered]@{ id = $m.id; name = $m.name; desc = $m.notes; files = $files; model = $m.gguf
                               mmproj = $m.mmproj; maya = [ordered]@{ template = $m.maya.template }; presets = $list }
        "$($m.id): $($list.Count) presets (Maya)"
        continue
    }
    if ($m.only_strata) { $pm = $null }   # only the tested Strata presets: no presets.json entries, no tested llama.cpp configs
    foreach ($p in @($pm.presets)) {
        if (-not $p) { continue }
        $c = @($m.configs) | Where-Object name -eq $p.config
        $k = Get-Kernel $m $c
        $e1 = [ordered]@{ id = $p.name; name = "$($p.name): $($p.summary)"; kernel = $k; kernels = @($k)
                          bench = Get-Bench $res[$c.name]; params = Get-Params $m $c }
        if ($script:SrvEnv.Count) { $e1.env = $script:SrvEnv }   # (set by Get-SrvArgs: the model's and the config's env)
        if ($c.gpu) { $e1.gpu = $c.gpu }                          # one card only: the launcher hides the other
        $list += $e1
    }
    foreach ($p in @($m.strata_presets)) {   # tested Strata setups (configs\strata\*.json), started by the launcher's strata-cfg type
        if (-not $p) { continue }
        if ($p.kernel) {   # another engine's preset in the same list (e.g. YASAKANI): its kernel and params as given
            $e2 = [ordered]@{ id = $p.name; name = "$($p.name): $($p.summary)"; kernel = $p.kernel; kernels = @($p.kernel)
                              bench = $p.bench; params = @($p.params | ForEach-Object { , @($_) }) }
            if ($p.env) { $e2.env = $p.env }   # the preset's own environment (e.g. LLAMA_SPEC_LENIENT)
            $list += $e2
            continue
        }
        $list += [ordered]@{ id = $p.name; name = "$($p.name): $($p.summary)"; kernel = 'strata-q4'; kernels = @('strata-q4')
                             bench = $p.bench; env = [ordered]@{ STRATA_PREFILL_CPU_SHARE = '0' }
                             params = @(, @('--strata-config', $p.config, '')) }
    }
    if ($m.strata_first -and $m.strata_presets -and $list.Count -gt @($m.strata_presets).Count) {   # the Strata presets first: the first preset is the app's default
        $n = @($m.strata_presets).Count
        $list = @($list[($list.Count - $n)..($list.Count - 1)]) + @($list[0..($list.Count - $n - 1)])
    }
    $used = @($pm.presets | ForEach-Object { $_.config })
    foreach ($c in @($m.configs)) {
        if ($m.only_strata -or -not $c) { break }
        $r = $res[$c.name]
        if ($used -contains $c.name -or -not $r -or $r.status -ne 'pass') { continue }
        $k = Get-Kernel $m $c
        $e1 = [ordered]@{ id = $c.name; name = "config $($c.name) (tested)"; kernel = $k; kernels = @($k)
                          bench = Get-Bench $r; params = Get-Params $m $c }
        if ($script:SrvEnv.Count) { $e1.env = $script:SrvEnv }
        if ($c.gpu) { $e1.gpu = $c.gpu }
        $list += $e1
    }
    if (-not $list) { Write-Warning "$($m.id): no tested presets yet, skipped"; continue }
    $e = [ordered]@{ id = $m.id; name = $m.name; desc = $m.notes; files = $files; model = $m.gguf; presets = $list }
    if ($m.mmproj) { $e.mmproj = $m.mmproj }
    if ($m.setup) { $e.setup = $m.setup }   # a model prepared by a script (Strata: download GGUFs, build packs)
    $models += $e
    "$($m.id): $($list.Count) presets"
}

$cat = [ordered]@{
    server_port = $Port
    kernels = [ordered]@{ dualgpu = [ordered]@{
        name = 'llama.cpp da8fd08 (CUDA 12.9, sm_70 + sm_86: A4500 + V100)'
        desc = 'llama.cpp f336359 + V100 MMVQ tuning, built by tools\build-kernel.bat. kernel\bin.'
        exe = 'llama-server.exe'
        download = @([ordered]@{ url = 'https://github.com/Abdelhayali/DualGPU-V100-A4500/releases/download/kernel-da8fd08/llamacpp-da8fd08-cuda12.9-sm70-sm86-win64.zip' }) }
      'dualgpu-ripple' = [ordered]@{
        name = 'llama.cpp da8fd08 + Ripple port (ricursive architecture)'
        desc = 'The same source plus AtomicChat ricursive-port.patch (kernel\patches), built by tools\build-kernel.bat <cuda> ripple. kernel\bin-ripple.'
        exe = 'llama-server.exe'; dir = 'bin-ripple' }
      'dualgpu-dspine' = [ordered]@{
        name = 'llama.cpp da8fd08 + DSpine drafter (Qwen3.8-27B)'
        desc = 'The same source plus the DSpine commit of Ajay9o9/llama.cpp dspine (kernel\patches\0003), built by tools\build-kernel.bat <cuda> dspine. kernel\bin-dspine.'
        exe = 'llama-server.exe'; dir = 'bin-dspine' }
      'dualgpu-kintsugi' = [ordered]@{
        name = 'Kintsugi engine 5f393adb5 (llama.cpp fork with EXL3 trellis kernels, RTX A4500 only)'
        desc = 'professorpalmer/Kintsugi-27B release source Kintsugi-27B-v1.1-engine-src-5f393adb5.tar.gz (sha256 ded8fd4e...), built with CUDA 12.9 for sm_86 (kernel\build-kintsugi). kernel\bin-kintsugi.'
        exe = 'llama-server.exe'; dir = 'bin-kintsugi' }
      'maya' = [ordered]@{
        name = 'Maya maya-ik2 (Inkling-2-Mini engine, RTX A4500 only)'
        desc = 'alesha-pro/maya-inkling-mini c520fd1 built with CUDA 13.4 for sm_86 (kernel\build-maya), its Python server in kernel\src-maya, venv D:\venvs\maya; see kernel\SOURCE.md. Every expert in VRAM, one CUDA graph per token.'
        type = 'maya'; exe = 'maya-ik2.exe'; dir = 'build-maya'; src = 'src-maya'; python = 'D:/venvs/maya/Scripts/python.exe' }
      'dualgpu-inklings' = [ordered]@{
        name = 'llama.cpp e50c254a + realugbun inkling2-speed (fused Inkling 2 CUDA kernels)'
        desc = 'https://github.com/realugbun/llama.cpp inkling2-speed 7669d899: upstream e50c254a plus 4 commits with fused CUDA kernels for Inkling 2; built by tools\build-kernel.bat <cuda> inklings. kernel\bin-inklings.'
        exe = 'llama-server.exe'; dir = 'bin-inklings'
        download = @([ordered]@{ url = 'https://github.com/Abdelhayali/DualGPU-V100-A4500/releases/download/engines-20261212/bin-inklings.zip' }) }
      'dualgpu-inklingm' = [ordered]@{
        name = 'llama.cpp master e50c254a (Inkling-2-Mini, merged #32694)'
        desc = 'Upstream llama.cpp e50c254a (2026-11-21) with the merged looped Inkling-2-Mini support, no V100 MMVQ patch; built by tools\build-kernel.bat <cuda> inklingm. kernel\bin-inklingm.'
        exe = 'llama-server.exe'; dir = 'bin-inklingm'
        download = @([ordered]@{ url = 'https://github.com/Abdelhayali/DualGPU-V100-A4500/releases/download/engines-20261212/bin-inklingm.zip' }) }
      'dualgpu-prism' = [ordered]@{
        name = 'PrismML llama.cpp prism-b12178-03ec600 (Bonsai PTQ1_0 / Q2_0 ternary)'
        desc = 'PrismML release build (CUDA 12.4, Windows). kernel\bin-prism.'
        exe = 'llama-server.exe'; dir = 'bin-prism'
        download = @([ordered]@{ url = 'https://github.com/Abdelhayali/DualGPU-V100-A4500/releases/download/engines-20261212/bin-prism.zip' }) }
      'dualgpu-raon' = [ordered]@{
        name = 'KRAFTON llama.cpp raon-1-mini e164709 (Raon-1 mini)'
        desc = 'KRAFTON fork, branch raon-1-mini, built by tools\build-kernel.bat (CUDA 12.9, sm_70 + sm_86). kernel\bin-raon.'
        exe = 'llama-server.exe'; dir = 'bin-raon' }
      'dualgpu-nari' = [ordered]@{
        name = 'nari-labs llama.cpp b12431-nariv0 (NariQ trellis, Ampere only)'
        desc = 'nari-labs release build (CUDA 12.8, Windows). kernel\bin-nari.'
        exe = 'llama-server.exe'; dir = 'bin-nari' }
      'dualgpu-giga' = [ordered]@{
        name = 'llama.cpp + PR #32767 (GigaChat4 MoE)'
        desc = 'kernel\src-giga built with tools\build-kernel.bat (variant giga, sm 70 + 86) into kernel\bin-giga.'
        exe = 'llama-server.exe'; dir = 'bin-giga' }
      'dualgpu-dfl2' = [ordered]@{
        name = 'llama.cpp master ce94c097b + PR #33073 (DFlash 2, DSpark, MiniCPM5, Ora GGUF)'
        desc = 'kernel\src-dfl2 built with tools\build-kernel.bat (variant dfl2, sm 70 + 86) into kernel\bin-dfl2.'
        exe = 'llama-server.exe'; dir = 'bin-dfl2'
        download = @([ordered]@{ url = 'https://github.com/Abdelhayali/DualGPU-V100-A4500/releases/download/engines-20261212/bin-dfl2.zip' }) }
      'strata-q4-0177' = [ordered]@{
        name = 'Strata v0.2.29 / Qwen4 engine 0.1.77 (CUDA 13 text, CUDA 12.9 vision)'
        desc = 'Official Windows Qwen4 engine and Control, with a CUDA 12.9 vision worker for the V100.'
        type = 'strata-cfg'; exe = 'strata.exe'; dir = 'strata-q4lite-0177'
        download = @([ordered]@{ url = 'https://github.com/Abdelhayali/DualGPU-V100-A4500/releases/download/engines-20261212/strata-0177-a4500.zip'; root = $true }, [ordered]@{ url = 'https://github.com/Abdelhayali/DualGPU-V100-A4500/releases/download/engines-20261212/strata-0177-v100.zip'; root = $true }) }
      'strata-nemochonk' = [ordered]@{
        name = 'Strata 0.2.35 NemoChonk engine 0.1.85, our hybrid two-card build (CUDA 12.9, sm_70 + sm_86)'
        desc = 'Niko1221/Strata v0.2.35 engine/src/nemochonk built by kernel\build-nemochonk-hybrid.bat with kernel\patches\strata-0235-nemochonk-peer-hybrid.patch (experts on both cards, the least-used ones in host RAM); runs through the Strata Control 0.1.85 server (kernel\strata-control-0185).'
        type = 'strata-cfg'; exe = 'strata-nemochonk.exe'; dir = 'strata-nemochonk-0185-hybrid' }
      'strata-nemochonk-0241-hybrid' = [ordered]@{
        name = 'Strata 0.2.41 NemoChonk engine, our hybrid two-card build that also reads GGUF files (CUDA 12.9, sm_70 + sm_86)'
        desc = 'Niko1221/Strata v0.2.41 engine/src/nemochonk (ncx) built by kernel\build-nemochonk-0241-hybrid.bat with kernel\patches\strata-0241-nemochonk-peer-hybrid.patch (experts on both cards, the least-used ones in host RAM, fast prompt reading; GGUF i-quant files such as ISTA GSQ-RCO IQ3_XXS on both cards); runs through the Strata 0.2.41 Control server (kernel\dl-strata-0241\control).'
        type = 'strata-cfg'; exe = 'strata-nemochonk.exe'; dir = 'strata-nemochonk-0241-hybrid' }
      'strata-glimmer-0241-vis' = [ordered]@{
        name = 'Strata v0.2.41 Muse engine (strata-glimmer 0.1.93), our build with the picture reader on a chosen card (CUDA 12.9, sm_70 + sm_86)'
        desc = 'Niko1221/Strata v0.2.41 engine/src/glimmer built by kernel\build-strata-0241.bat with kernel\patches\strata-0241-glimmer-vision-card.patch (GLIMMER_VISION_DEVICE; the fast picture path also runs on cards without BF16 units and with quantized picture readers); runs through the Strata 0.2.41 Control server (kernel\dl-strata-0241\control).'
        type = 'strata-cfg'; exe = 'strata-glimmer.exe'; dir = 'strata-glimmer-0241-vis' }
      'strata-glimmer-0241-auto' = [ordered]@{
        name = 'Strata v0.2.41 Muse engine (strata-glimmer 0.1.93), our build for long chats: round length by itself, a repeated turn is not read again (CUDA 12.9, sm_70 + sm_86)'
        desc = 'Niko1221/Strata v0.2.41 engine/src/glimmer built by kernel\build-strata-0241.bat with kernel\patches\strata-0241-glimmer-vision-adapt-rewind.patch: the picture reader on a chosen card (GLIMMER_VISION_DEVICE), 7 proposals a round instead of 15 while a conversation is long and the text is hard to draft (GLIMMER_ADAPT_K=1), and reuse of the conversation when the next prompt is shorter than where the last answer ended (GLIMMER_REWIND); runs through the Strata 0.2.41 Control server (kernel\dl-strata-0241\control).'
        type = 'strata-cfg'; exe = 'strata-glimmer.exe'; dir = 'strata-glimmer-0241-auto' }
      'strata-glimmer-0238-both-q5' = [ordered]@{
        name = 'Strata v0.2.38 Muse engine (strata-glimmer 0.1.90), our two-card build with the fast 5-bit path for the V100 (CUDA 12.9, sm_70 + sm_86)'
        desc = 'The same source as strata-glimmer-0238-both, rebuilt 2026-12-31 so Q5_K matrices also run on the V100''s FP16 tensor cores; runs through the Strata 0.2.38 Control server (kernel\dl-strata-0238\control).'
        type = 'strata-cfg'; exe = 'strata-glimmer.exe'; dir = 'strata-glimmer-0238-both-q5' }
      'strata-glimmer-0238-both' = [ordered]@{
        name = 'Strata v0.2.38 Muse engine (strata-glimmer 0.1.90), our two-card build with the V100 tensor-core kernels (CUDA 12.9, sm_70 + sm_86)'
        desc = 'Niko1221/Strata v0.2.38 engine/src/glimmer built by kernel\build-strata-0238-both.bat with kernel\patches\strata-0238-glimmer-volta-tc-margin-vision-adapt-rewind.patch: the layers on the V100 run on its FP16 tensor cores (weights and attention), the layers on the A4500 on the engine''s own paths, margin drafting (GLIMMER_MARGIN), loop breaker, GLIMMER_ADAPT_K and GLIMMER_REWIND; runs through the Strata 0.2.38 Control server (kernel\dl-strata-0238\control).'
        type = 'strata-cfg'; exe = 'strata-glimmer.exe'; dir = 'strata-glimmer-0238-both' }
      'strata-glimmer-0241' = [ordered]@{
        name = 'Strata v0.2.41 Muse engine (strata-glimmer 0.1.93), official build (CUDA 12, sm_61-sm_120)'
        desc = 'Niko1221/Strata v0.2.41 release files strata-glimmer-0.1.93-windows-x86_64-cuda-cuda12 and strata-control-0.1.93, unchanged; runs through its own Control server (kernel\dl-strata-0241\control).'
        type = 'strata-cfg'; exe = 'strata-glimmer.exe'; dir = 'dl-strata-0241\ex' }
      'strata-glimmer-0241-ora' = [ordered]@{
        name = 'Strata v0.2.41 Muse engine (strata-glimmer 0.1.93), our A4500 build for the Ora 3.1-bit file (CUDA 12.9)'
        desc = 'Niko1221/Strata v0.2.41 engine/src/glimmer with our changes: 2-bit matrices unpacked in place, IQ3_XXS word table read by the card, picture reader on a second card; runs through the Strata 0.2.41 Control server (kernel\dl-strata-0241\control).'
        type = 'strata-cfg'; exe = 'strata-glimmer.exe'; dir = 'strata-glimmer-0241-ora' }
      'strata-glimmer-0241-ora-solo' = [ordered]@{
        name = 'Strata v0.2.41 Muse engine (strata-glimmer 0.1.93), our A4500 build for the Ora 3.1-bit file, pictures on the same card (CUDA 12.9)'
        desc = 'The strata-glimmer-0241-ora build plus a picture reader that streams on the model''s own card and holds no memory between pictures (GLIMMER_VISION_GPU_RESIDENT=0); runs through the Strata 0.2.41 Control server (kernel\dl-strata-0241\control).'
        type = 'strata-cfg'; exe = 'strata-glimmer.exe'; dir = 'strata-glimmer-0241-ora-solo' }
      'strata-glimmer-0238-v100-lend' = [ordered]@{
        name = 'Strata v0.2.38 Muse engine (strata-glimmer 0.1.90), our V100 build that lends the draft model''s memory to pictures (CUDA 12.9, sm_70)'
        desc = 'The strata-glimmer-0238-v100-q5 build plus GLIMMER_DRAFT_LEND=1: while a picture is read the picture reader uses the card memory of the draft model, which is copied back from PC RAM right after. Made for Muse Coder393 Q3 on the V100 alone; runs through the Strata 0.2.38 Control server (kernel\dl-strata-0238\control).'
        type = 'strata-cfg'; exe = 'strata-glimmer.exe'; dir = 'strata-glimmer-0238-v100-lend' }
      'strata-glimmer-0238-v100-q5' = [ordered]@{
        name = 'Strata v0.2.38 Muse engine (strata-glimmer 0.1.90), our V100 build for the Ora 3.1-bit file (CUDA 12.9, sm_70)'
        desc = 'The strata-glimmer-0238-v100 build plus: Q5_K weights on the FP16 tensor cores, an IQ3_XXS word table read by the card, and a picture reader that needs about 600 MB less so it fits next to the model on the V100; runs through the Strata 0.2.38 Control server (kernel\dl-strata-0238\control).'
        type = 'strata-cfg'; exe = 'strata-glimmer.exe'; dir = 'strata-glimmer-0238-v100-q5' }
      'strata-glimmer-0238-v100' = [ordered]@{
        name = 'Strata v0.2.38 Muse engine (strata-glimmer 0.1.90), our V100 build (CUDA 12.9, sm_70)'
        desc = 'Niko1221/Strata v0.2.38 engine/src/glimmer built by kernel\build-strata-0238-v100.bat with kernel\patches\strata-0238-glimmer-volta-tc-margin-vision.patch (FP16 tensor-core kernels for the V100, prompt reading through cuBLAS, picture reader on a second card); runs through the Strata 0.2.38 Control server (kernel\dl-strata-0238\control).'
        type = 'strata-cfg'; exe = 'strata-glimmer.exe'; dir = 'strata-glimmer-0238-v100' }
      'strata-q4' = [ordered]@{
        name = 'Strata 0.2.26 official (strata-q4-lite 0.1.74, CUDA 12.9, sm_60-sm_120 incl. V100 sm_70 + A4500 sm_86) + strata-vision'
        desc = 'Official Niko1221/Strata v0.2.26 package strata-q4-lite-0.1.74-windows-x86_64-cuda-cuda12.tar.gz (commit a4b1540cf8b0) unpacked into kernel\strata-q4lite-0174, unmodified; its strata.exe runs a configs\strata\*.json setup through the Strata 0.2.25 OpenAI server (kernel\src-strata-q4\terminal).'
        type = 'strata-cfg'; exe = 'strata.exe'; dir = 'strata-q4lite-0174' }
      'yasakani' = [ordered]@{
        name = 'YASAKANI 0.6.5 (yasakani-dev/yasakani, Windows x64 build: yskn_qwen4.dll sm_86/89/120)'
        desc = 'Official yasakani-0.6.5-win-x64.zip (sha256 81ee0bf3...) unpacked into kernel\yasakani-0.6.5, unmodified; runs python -m yasakani serve on a model folder (A4500 only: no sm_70 Qwen4 build).'
        type = 'yasakani'; exe = 'yskn_qwen4.dll'; dir = 'yasakani-0.6.5' }
      'dualgpu-qwen4' = [ordered]@{
        name = 'llama.cpp master 59b716523 b12973 + PR #33626 (Qwen4, engram table)'
        desc = 'kernel\src-qwen4 built with tools\build-kernel.bat (variant qwen4, sm 70 + 86) into kernel\bin-qwen4.'
        exe = 'llama-server.exe'; dir = 'bin-qwen4'
        download = @([ordered]@{ url = 'https://github.com/Abdelhayali/DualGPU-V100-A4500/releases/download/engines-20261212/bin-qwen4.zip' }) }
      'dualgpu-glimmer' = [ordered]@{
        name = 'llama.cpp master 79513e8fb (Muse Glimmer 1.5 text + vision, DFlash 2)'
        desc = 'Upstream llama.cpp 79513e8fb (with the Glimmer 1.5 vision PR #35153) built by kernel\build-llama-master2.bat (CUDA 12.9, sm_70 + sm_86). kernel\llama-master2\build\bin.'
        exe = 'llama-server.exe'; dir = 'llama-master2/build/bin' }
      'dualgpu-qsa' = [ordered]@{
        name = 'PrismML llama.cpp ce40e81 + bonsai-qsa-engine.patch (Qwen Sparse Attention)'
        desc = 'kernel\src-qsa built with tools\build-kernel.bat (variant qsa, sm 70 + 86) into kernel\bin-qsa.'
        exe = 'llama-server.exe'; dir = 'bin-qsa' } }
    default_model = $defaultModel
    models = $models
}
[IO.File]::WriteAllText("$Root\catalog.json", ($cat | ConvertTo-Json -Depth 10), [Text.UTF8Encoding]::new($false))
"wrote catalog.json ($($models.Count) models)"
