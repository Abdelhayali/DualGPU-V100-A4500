"""Download ISTA-DASLab's GSQ-RCO K-quant shard 1 files (pinned revision, SHA-256 checked) and prepare them
for Strata 0.1.81 with Strata Control 0.1.82's own tools: trunk view, pack, MTP draft layer (blk.40 in the file).
The PLE table (shard 2) is the same n-gram Q8_0 table we already use."""
import hashlib, shutil, subprocess, sys, urllib.request
from pathlib import Path

ROOT = Path(r"D:\DualGPU")
CTL = ROOT / "kernel" / "dl-strata-0232" / "control"
REPO, REV = "ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF", "fb2076cf859b596140ca665b2f51b4d5ed91568d"
BUILDS = {   # build: (shard 1 file, bytes, sha256), from Control 0.1.82 strata_control/qwen4_family.py
    "Q3_K_XXS": ("Qwen4-35B-A3B-GSQ-RCO-Q3_K_XXS-00001-of-00002.gguf", 14_460_526_880, "34b840dd43e0fe8a261718571c7e0d114a201cdf2369e2bdbe492ee292d1a6fe"),
    "Q3_K": ("Qwen4-35B-A3B-GSQ-RCO-Q3_K-00001-of-00002.gguf", 16_614_736_160, "9dfb9b4696d471f16497e8053fd209550858f3dd64ebee7e2572a6e76cfc54f5"),
    "Q4_K_S": ("Qwen4-35B-A3B-GSQ-RCO-Q4_K_S-00001-of-00002.gguf", 20_924_383_520, "1176f80cdc04a581ce8490405217ee98112fd96fec488d02d8bd6d4f4390f374"),
    "Q3_K_XL": ("Qwen4-35B-A3B-GSQ-RCO-Q3_K_XL-00001-of-00002.gguf", 18_772_705_568, "4e2eb154f46317735a9d6ab93e6dc20526b648d2e3840ce6e8e543e8dbd735ad"),
}
VOCAB = ROOT / "models" / "qwen4-35b-a3b" / "gsq-rco-iq3-xxs" / "mtp-rt-blk40" / "draft_vocab.bin"


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(1 << 24):
            h.update(b)
    return h.hexdigest()


def run(*args):
    print(">", " ".join(map(str, args)), flush=True)
    subprocess.run([sys.executable, "-I", *map(str, args)], check=True)


for q in sys.argv[1:] or BUILDS:
    name, size, digest = BUILDS[q]
    d = ROOT / "models" / "qwen4-35b-a3b" / f"gsq-rco-{q.lower().replace('_', '-')}"
    (d / "gguf").mkdir(parents=True, exist_ok=True)
    shard = d / "gguf" / name
    if not (shard.is_file() and shard.stat().st_size == size):
        part = shard.with_suffix(".part")
        print(q, "downloading", name, flush=True)
        for attempt in range(200):            # the connection drops now and then: resume until the file is whole
            subprocess.run(["curl", "-L", "-C", "-", "--retry", "20", "--retry-all-errors", "--retry-delay", "5", "-sS", "-o", str(part),
                            f"https://huggingface.co/{REPO}/resolve/{REV}/{name}"])
            if part.is_file() and part.stat().st_size >= size:
                break
        part.replace(shard)
    got = sha256(shard)
    if got != digest:
        sys.exit(f"{q}: SHA-256 mismatch {got}")
    print(q, "sha256 ok", flush=True)
    trunk, pack, rt = d / "trunk40.gguf", d / "pack", d / "mtp-rt-blk40"
    if not trunk.is_file():
        run(CTL / "tools" / "qwen4_split_gguf.py", "--gguf", shard, "--out", trunk)
    if not (pack / "native_experts.txt").is_file():
        run(CTL / "tools" / "iq_pack.py", "--gguf", trunk, "--out", pack, "--compat-bf16")
    if not (rt / "experts.bin").is_file():
        run(CTL / "tools" / "qwen4_mtp_rt.py", "--gguf", shard, "--out", rt, "--experts", "native")
        shutil.copy2(VOCAB, rt / "draft_vocab.bin")
    print(q, "READY", d, flush=True)
print("ALL PREPARED", flush=True)
