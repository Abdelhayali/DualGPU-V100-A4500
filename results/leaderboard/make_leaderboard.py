# Hard-suite leaderboard: best full run per model (score, then speed), PNG + markdown table.
# make_leaderboard.py  -> results/leaderboard/hard-leaderboard.png, .md
import json, glob, os, re
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = "D:/DualGPU/results"
files = [f for f in glob.glob(ROOT + "/**/*.json", recursive=True) if "/bad/" not in f.replace("\\", "/") and "leaderboard" not in f]
NAMES = {
    "qwen4": "Qwen4 35B-A3B", "qwen4-unc": "Qwen4 35B-A3B Uncensored", "muse": "Muse Glimmer 1.5 30B", "nemochonk": "NemoChonk Nano 95B-A7B",
    "inkling-2-mini": "Inkling 2 Mini", "inkling-2-mini-uncensored": "Inkling 2 Mini Uncensored", "inkling-2-mini-abliterated": "Inkling 2 Mini Abliterated",
    "inkling-2-mini-unbound": "Inkling 2 Mini Unbound", "qwen3.8-27b": "Qwen3.8 27B", "qwen3.8-27b-nariq": "Qwen3.8 27B NariQ", "qwen3.8-27b-nov12": "Qwen3.8 27B Nov12",
    "qwen3.8-27b-opencode": "Qwen3.8 27B OpenCode", "qwen3.8-27b-pi": "Qwen3.8 27B Pi", "qwen3.8-40b-heretic": "Qwen3.8 40B Heretic", "qwen3.6-35b-a3b": "Qwen3.6 35B-A3B",
    "surogate-3.7-35b": "Surogate 3.7 35B", "phai-a1-35b": "Phai A1 35B", "wemm-ecom-35b": "WEMM eCom 35B", "huihui-gemma4-26b-a4b": "Huihui Gemma4 26B-A4B",
    "orcacyber-nano-27b": "OrcaCyber Nano 27B", "ternary-bonsai-2.5-27b": "Ternary Bonsai 2.5 27B", "minicpm-v4.7-35b-a3b": "MiniCPM-V 4.7 35B-A3B",
    "ripple-65b": "Ripple 65B", "gigachat4-37b-a4b": "GigaChat4 37B-A4B", "kintsugi-27b": "Kintsugi 27B", "minicpm5-15b": "MiniCPM5 15B", "apex-35b-v1": "Apex 35B v1",
    "raon-1-mini": "Raon 1 Mini", "kimi-linear-48b-a3b": "Kimi Linear 48B-A3B", "qwen2.5-coder-32b-pcb": "Qwen2.5 Coder 32B PCB",
}
def family(label, path):
    p = path.replace("\\", "/")
    if "@" in label:
        m = label.split("@")[0]
        if m == "qwen4-35b-a3b": return "qwen4"
        if m == "qwen4-35b-a3b-uncensored": return "qwen4-unc"
        m = re.sub(r"-(maya|strata|ora26)$", "", m)
        if m == "qwen3.8-27b-q4km": m = "qwen3.8-27b"
        return m
    if "muse-glimmer" in p: return "muse"
    if "nemochonk" in p: return "nemochonk"
    if re.match(r"(u|unc)-", label) or "uncensored-" in p: return "qwen4-unc"
    return "qwen4"
best = {}
for f in files:
    try: d = json.load(open(f, encoding="utf-8-sig"))
    except Exception: continue
    if not isinstance(d, dict) or d.get("suite") != "hard" or not d.get("scores"): continue
    sc = d["scores"]
    if sum(1 for v in sc.values() if not v) > 2: continue          # partial runs (one section only)
    lab = d.get("label", ""); fam = family(lab, f)
    tps = (d.get("speed") or {}).get("gen_tps") or 0
    key = (d.get("overall") or 0, tps)
    if fam not in best or key > best[fam][0]: best[fam] = (key, lab, f, sc)
rows = sorted(best.items(), key=lambda kv: (-kv[1][0][0], -kv[1][0][1]))
# markdown table
with open(ROOT + "/leaderboard/hard-leaderboard.md", "w", encoding="utf-8") as o:
    o.write("# Hard suite leaderboard (best full run per model, 72 questions)\n\n| # | Model | Score | Writing tok/s | Best run |\n|---|---|---|---|---|\n")
    for i, (fam, ((ov, tps), lab, f, sc)) in enumerate(rows, 1):
        o.write(f"| {i} | {NAMES.get(fam, fam)} | {ov:.1f} | {tps:.1f} | `{lab}` |\n")
# figure
n = len(rows)
fig, ax = plt.subplots(figsize=(10, 0.36 * n + 1.4), dpi=150)
BLUE, ORANGE, TXT, SUB, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
labels = [NAMES.get(f, f) for f, _ in rows]
vals = [r[1][0][0] for r in rows]; sps = [r[1][0][1] for r in rows]
y = list(range(n))[::-1]
cols = [ORANGE if f == "nemochonk" else BLUE for f, _ in rows]
ax.barh(y, vals, color=cols, height=0.62, edgecolor="white", linewidth=1)
for yi, v, s, f in zip(y, vals, sps, [f for f, _ in rows]):
    ax.text(v + 0.8, yi, f"{v:.1f}   {s:.0f} tok/s", va="center", fontsize=8.5, color=TXT, fontweight="bold" if f == "nemochonk" else "normal")
ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=9, color=TXT)
for t, (f, _) in zip(ax.get_yticklabels(), rows):
    if f == "nemochonk": t.set_fontweight("bold")
ax.set_xlim(0, 118); ax.set_xticks(range(0, 101, 20)); ax.tick_params(axis="x", colors=SUB, labelsize=8); ax.tick_params(axis="y", length=0)
ax.xaxis.grid(True, color=GRID, linewidth=0.8); ax.set_axisbelow(True)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(GRID)
ax.set_xlabel("Hard suite score (72 questions: coding, reasoning, instructions, search, agent, pictures, long context)", fontsize=8.5, color=SUB)
ax.set_title("Hard suite leaderboard - best run of each model on the A4500 + V100 PC\nscore and writing speed of that run", loc="left", fontsize=11.5, color=TXT)
fig.tight_layout(); fig.savefig(ROOT + "/leaderboard/hard-leaderboard.png", facecolor="white")
print(n, "models")

# top 10, landscape, for the README
top = rows[:10]
fig, ax = plt.subplots(figsize=(13, 5.2), dpi=150)
labels = [NAMES.get(f, f) for f, _ in top]; vals = [r[1][0][0] for r in top]; sps = [r[1][0][1] for r in top]
y = list(range(len(top)))[::-1]
cols = [ORANGE if f == "nemochonk" else BLUE for f, _ in top]
ax.barh(y, vals, color=cols, height=0.64, edgecolor="white", linewidth=1)
for yi, v, s_, (f, _) in zip(y, vals, sps, top):
    ax.text(v + 1.0, yi, f"{v:.1f}   {s_:.0f} tok/s", va="center", fontsize=10, color=TXT, fontweight="bold" if f == "nemochonk" else "normal")
ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=10.5, color=TXT)
for t, (f, _) in zip(ax.get_yticklabels(), top):
    if f == "nemochonk": t.set_fontweight("bold")
ax.set_xlim(0, 113); ax.set_xticks(range(0, 101, 20)); ax.tick_params(axis="x", colors=SUB, labelsize=9); ax.tick_params(axis="y", length=0)
ax.xaxis.grid(True, color=GRID, linewidth=0.8); ax.set_axisbelow(True)
for s_ in ("top", "right", "left"): ax.spines[s_].set_visible(False)
ax.spines["bottom"].set_color(GRID)
ax.set_xlabel("Hard suite score - 72 questions: coding, reasoning, instructions, search, agent, pictures, long context", fontsize=9, color=SUB)
ax.set_title("Top 10 models on the hard suite - RTX A4500 + Tesla V100, best run of each model, with its writing speed", loc="left", fontsize=12.5, color=TXT)
fig.tight_layout(); fig.savefig(ROOT + "/leaderboard/hard-leaderboard-top10.png", facecolor="white")
