# Makes C:\deepseek-ssd\...-00003-of-00005.gguf a link to the copy on E: (the engine wants all parts in one folder).
$log = 'D:\DualGPU\results\logs\link-deepseek.log'
try {
    $n = 'DeepSeek-V4.1-Flash-1214-GSQ-RCO-IQ1_S-00003-of-00005.gguf'
    $l = "C:\deepseek-ssd\$n"; $t = "E:\deepseek-v4.1-flash-1214\$n"
    if (-not (Test-Path $t)) { throw "target missing" }
    if (Test-Path $l) { "already there" | Out-File $log -Encoding utf8 } else { New-Item -ItemType SymbolicLink -Path $l -Target $t -ErrorAction Stop | Out-Null; "DONE link made" | Out-File $log -Encoding utf8 }
} catch { "FAILED: $_" | Out-File $log -Encoding utf8 }
