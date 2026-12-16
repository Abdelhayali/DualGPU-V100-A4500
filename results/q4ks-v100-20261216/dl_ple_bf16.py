"""Download ISTA-DASLab's BF16 n-gram (PLE) table (pinned revision, SHA-256 checked) to the fast SSD."""
import hashlib, subprocess, sys
from pathlib import Path
REPO, REV = "ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF", "fb2076cf859b596140ca665b2f51b4d5ed91568d"
NAME, SIZE, DIGEST = "Qwen4-35B-A3B-ngram-BF16.gguf", 40_960_917_696, "7acac59cc1bc60d702b85cb99bee81f9912a011b91e6051f836af5d45f70ad49"
out = Path(r"C:\ssd-models\qwen4-ple-bf16") / NAME
out.parent.mkdir(parents=True, exist_ok=True)
if not (out.is_file() and out.stat().st_size == SIZE):
    part = out.with_suffix(".part")
    for attempt in range(200):
        subprocess.run(["curl", "-L", "-C", "-", "--retry", "20", "--retry-all-errors", "--retry-delay", "5", "-sS", "-o", str(part),
                        f"https://huggingface.co/{REPO}/resolve/{REV}/ngram/{NAME}"])
        if part.is_file() and part.stat().st_size >= SIZE:
            break
    part.replace(out)
h = hashlib.sha256()
with open(out, "rb") as f:
    while b := f.read(1 << 24):
        h.update(b)
print("sha256", "ok" if h.hexdigest() == DIGEST else "MISMATCH " + h.hexdigest(), flush=True)
print("BF16 READY" if h.hexdigest() == DIGEST else "BF16 FAILED", out, flush=True)
