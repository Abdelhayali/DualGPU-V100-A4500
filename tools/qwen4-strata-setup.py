"""Prepare a Qwen4 Strata model on a new PC (the launcher's "setup" for qwen4-35b-a3b / qwen4-35b-a3b-uncensored).

Downloads what the tested configs/strata/*.json setups read and builds the Strata files from the GGUF, the same way
they were made on the main PC:
  * the GSQ IQ3_XXS GGUF (shard 1) -> tools/qwen4_split_gguf.py -> trunk40.gguf -> tools/iq_pack.py --compat-bf16 -> pack
    (the GGUF is deleted afterwards: the configs do not read it)
  * the n-gram table (ISTA-DASLab ngram Q8_0) at C:/ssd-models/qwen4-iq3 (an SSD path, read on every token)
  * the picture reader (unsloth mmproj-F16.gguf)
  * the MTP drafter folder mtp-rt-blk40 (from this repo's GitHub release)
Every download is resumable and checked against its SHA-256. Files already there are kept.

    python tools/qwen4-strata-setup.py --data D:\\RafiqData --model qwen4-35b-a3b
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

HF = "https://huggingface.co"
REL = "https://github.com/Abdelhayali/DualGPU-V100-A4500/releases/download/engines-20261212"
NGRAM = (f"{HF}/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/resolve/main/ngram/Qwen4-35B-A3B-ngram-Q8_0.gguf",
         21760487616, "537fac733dd303202d4d13e517fd27eb0726b4e6452a45ae6540fa5db067ba0e")
MMPROJ = (f"{HF}/unsloth/Qwen4-35B-A3B-GGUF/resolve/main/mmproj-F16.gguf",
          899283200, "3805de49141d2695d7d399ec67766b9f9d9b5f7b00050c1f3e78b3793be77ac6")
MODELS = {
    "qwen4-35b-a3b": ("models/qwen4-35b-a3b/gsq-rco-iq3-xxs",
                      f"{HF}/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/resolve/main/Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf",
                      15537914144, "6c9edd5ee7913f23bb57160408b0f9c7acf9d92354b84dcaba7bdbc0a0e5b033"),
    "qwen4-35b-a3b-uncensored": ("models/qwen4-35b-a3b-uncensored/tanarchy",
                                 f"{HF}/tanarchy/Qwen4-35B-A3B-Uncensored-GSQ-RCO-GGUF/resolve/main/Qwen4-35B-A3B-Uncensored-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf",
                                 15537914144, "5f8f7c042ba06625c710f8562945a04e83de39103c0b16a5b46d7c769454dbe2"),
}


def say(msg):
    print(msg, flush=True)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(8 << 20), b""):
            h.update(b)
    return h.hexdigest()


def fetch(url, dest, size, sha):
    dest = Path(dest)
    if dest.exists() and dest.stat().st_size == size:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    have = part.stat().st_size if part.exists() else 0
    req = urllib.request.Request(url, headers={"User-Agent": "dualgpu-launcher", **({"Range": f"bytes={have}-"} if have else {})})
    with urllib.request.urlopen(req, timeout=60) as r, open(part, "ab" if have and r.status == 206 else "wb") as f:
        if r.status != 206:
            have = 0
        done, last = have, -1
        while True:
            b = r.read(8 << 20)
            if not b:
                break
            f.write(b)
            done += len(b)
            pct = int(done * 100 / size)
            if pct != last:
                say(f"downloading {dest.name}: {pct}% of {size / 1e9:.1f} GB")
                last = pct
    if part.stat().st_size != size:
        raise RuntimeError(f"{dest.name}: got {part.stat().st_size} bytes, expected {size}; press Download again to resume")
    say(f"checking {dest.name}")
    if sha256(part) != sha:
        part.unlink()
        raise RuntimeError(f"{dest.name}: checksum mismatch (deleted, press Download again)")
    os.replace(part, dest)


def run(cmd):
    say("running " + " ".join(Path(c).name if i < 2 else c for i, c in enumerate(cmd)))
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    for line in p.stdout:
        if line.strip():
            say(line.rstrip())
    if p.wait():
        raise RuntimeError(f"{Path(cmd[1]).name} failed (exit {p.returncode})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--model", required=True, choices=sorted(MODELS))
    a = ap.parse_args()
    data = Path(a.data)
    tools = data / "results/strata-0229/control/tools"
    if not (tools / "iq_pack.py").is_file():
        raise SystemExit(f"Strata's tools are missing ({tools}): download the Strata engine first")
    rel, url, size, sha = MODELS[a.model]
    out = data / rel
    out.mkdir(parents=True, exist_ok=True)
    (data / "results/logs").mkdir(parents=True, exist_ok=True)

    fetch(MMPROJ[0], data / "models/qwen4-35b-a3b/mmproj-F16.gguf", *MMPROJ[1:])
    fetch(NGRAM[0], Path("C:/ssd-models/qwen4-iq3/Qwen4-35B-A3B-ngram-Q8_0.gguf"), *NGRAM[1:])
    mtp = data / "models/qwen4-35b-a3b/gsq-rco-iq3-xxs/mtp-rt-blk40"
    if not (mtp / "experts.bin").is_file():
        z = data / "models/qwen4-35b-a3b/qwen4-gsq-mtp-rt-blk40.zip"
        fetch(f"{REL}/qwen4-gsq-mtp-rt-blk40.zip", z, *MTP_ZIP)
        with zipfile.ZipFile(z) as zf:
            zf.extractall(data)
        z.unlink()

    trunk, pack = out / "trunk40.gguf", out / "pack"
    if not (pack / "tokenizer").is_dir():
        src = out / Path(url).name
        if not trunk.is_file():
            fetch(url, src, size, sha)
            run([sys.executable, str(tools / "qwen4_split_gguf.py"), "--gguf", str(src), "--out", str(trunk) + ".part"])
            os.replace(str(trunk) + ".part", trunk)
        if pack.exists():
            shutil.rmtree(pack)
        run([sys.executable, str(tools / "iq_pack.py"), "--gguf", str(trunk), "--out", str(pack), "--compat-bf16"])
        if src.exists():
            src.unlink()   # the configs read trunk40.gguf + pack, not the original GGUF
    say("done")


MTP_ZIP = (498069293, "be790f784f292b7e8bd7a55c6bfcad753bb9af61a897d347694513b4f3940109")   # size, sha256 of the release asset

if __name__ == "__main__":
    main()
