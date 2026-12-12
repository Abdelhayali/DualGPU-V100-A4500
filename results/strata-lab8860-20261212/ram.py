"""Every 20 s: RAM of the running strata.exe + strata-vision.exe (working set and private bytes) and the PC's used RAM,
appended to <setup>/ram.jsonl of the setup whose metrics.jsonl changed last."""
import json, subprocess, time
from pathlib import Path
HERE = Path(__file__).parent
PS = ("$p=Get-Process strata,strata-vision -ErrorAction SilentlyContinue;$o=Get-CimInstance Win32_OperatingSystem;"
      "@{ws=($p|Measure-Object WorkingSet64 -Sum).Sum;priv=($p|Measure-Object PrivateMemorySize64 -Sum).Sum;"
      "used=($o.TotalVisibleMemorySize-$o.FreePhysicalMemory)*1024;n=@($p).Count}|ConvertTo-Json -Compress")
while True:
    m = [p for p in HERE.glob("*/metrics.jsonl")]
    if m:
        cur = max(m, key=lambda p: p.stat().st_mtime).parent
        try:
            r = json.loads(subprocess.run(["powershell", "-NoProfile", "-Command", PS], capture_output=True, text=True, timeout=60).stdout)
            if r.get("n"):
                r = {k: (round(v / 2**30, 2) if k != "n" and v else v) for k, v in r.items()}
                r["t"] = time.strftime("%H:%M:%S")
                with open(cur / "ram.jsonl", "a", encoding="utf-8") as f:
                    f.write(json.dumps(r) + "\n")
        except Exception:
            pass
    time.sleep(20)
