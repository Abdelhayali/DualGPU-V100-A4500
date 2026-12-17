"""Benchmark v3 scores, with the uncertainty.

    python score.py LABEL [LABEL ...]          one table: score and 95% interval per model, per family
    python score.py --compare A B              paired test on the items both answered: is A really better than B?

The 95% interval is the Wilson interval. The paired test counts the items only A got right (a) and only B got right (b)
and gives the exact two-sided sign (McNemar) probability that such a split comes from equal models. Below 0.05: a real
difference. Above it: this benchmark cannot tell them apart."""
import argparse, json, math
from pathlib import Path

HERE = Path(__file__).parent


def load(label):
    p = HERE / "results" / f"{label}.jsonl"
    return {d["id"]: d for d in (json.loads(l) for l in open(p, encoding="utf-8"))}


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 0.0
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def sign_p(a, b):
    n = a + b
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(0, min(a, b) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("labels", nargs="*")
    ap.add_argument("--compare", nargs=2)
    a = ap.parse_args()
    if a.compare:
        A, B = load(a.compare[0]), load(a.compare[1])
        ids = sorted(set(A) & set(B))
        oa = sum(A[i]["ok"] and not B[i]["ok"] for i in ids); ob = sum(B[i]["ok"] and not A[i]["ok"] for i in ids)
        both = sum(A[i]["ok"] and B[i]["ok"] for i in ids)
        sa, sb = 100 * sum(A[i]["ok"] for i in ids) / len(ids), 100 * sum(B[i]["ok"] for i in ids) / len(ids)
        p = sign_p(oa, ob)
        print(f"{len(ids)} shared items: {a.compare[0]} {sa:.1f}%   {a.compare[1]} {sb:.1f}%   difference {sa - sb:+.1f} points")
        print(f"both right {both}, only {a.compare[0]} right {oa}, only {a.compare[1]} right {ob}, both wrong {len(ids) - both - oa - ob}")
        print(f"paired sign test p = {p:.4f}: " + ("a real difference" if p < 0.05 else "no difference this benchmark can show"))
        fams = sorted({A[i]["family"] for i in ids})
        for f in fams:
            fi = [i for i in ids if A[i]["family"] == f]
            fa, fb = sum(A[i]["ok"] for i in fi), sum(B[i]["ok"] for i in fi)
            print(f"  {f:8} {100 * fa / len(fi):5.1f}  {100 * fb / len(fi):5.1f}  ({len(fi)} items)")
        return
    data = {l: load(l) for l in a.labels}
    fams = sorted({d["family"] for r in data.values() for d in r.values()})
    print(f"{'model':34} {'items':>5} {'score':>6} {'95% interval':>14} {'cut off':>7} {'tok/s':>6}  " + " ".join(f"{f:>7}" for f in fams))
    for l, r in data.items():
        v = list(r.values()); k = sum(d["ok"] for d in v); lo, hi = wilson(k, len(v))
        cut = sum(d.get("finish") == "length" for d in v)
        tps = [d["tps"] for d in v if d.get("tps")]
        row = " ".join(f"{100 * sum(d['ok'] for d in v if d['family'] == f) / max(1, sum(d['family'] == f for d in v)):7.1f}" for f in fams)
        print(f"{l:34} {len(v):5d} {100 * k / len(v):6.1f} {lo:6.1f}-{hi:5.1f}  {cut:7d} {sum(tps) / max(1, len(tps)):6.0f}  {row}")


if __name__ == "__main__":
    main()
