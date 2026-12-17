"""The 20-minute separating benchmark: hard, exactly graded items for runs with reasoning at xhigh and no cut-off.

    python gen20.py [--seed 20] [--per-cell 6] [--out items20.jsonl]

Why these items. With reasoning on, this class of model solves ordinary puzzles and arithmetic almost every time (96.7% in our
run), so such items cannot separate two models. What still separates them is exactness over length: a model that is slightly
worse per token fails more often the longer the exact work is. Every family here has five levels of growing length, from
"passes almost always" to "fails often", so some levels sit in the useful zone for any model. The answers are short to
medium, so an item costs seconds, not minutes.

Families (5 levels each):
  copy    reorder or rewrite a long list of random codes, exactly
  chars   letter-level work on random strings (reverse, count, shift, delete)
  state   follow a long list of swaps and moves; give the final order
  trace   what a Python program prints (string and list building)
  arith   exact sums, products and long operation chains
  table   a question over a long CSV table
  lookup  follow many links through a long list of records
  code    write a function with a tricky rule; hidden tests against a reference
Graders are the ones in run.py. run.py --minutes 20 asks the items in a fixed mixed order and stops when the time is up, so
every model sees the same items in the same order."""
import argparse, contextlib, io, json, random, string
from pathlib import Path
import gen as G

FINAL = G.FINAL
ALNUM = "abcdefghjkmnpqrstuvwxyz23456789"   # no look-alikes (i l o 0 1)


def code4(r):
    return "".join(r.choice(ALNUM) for _ in range(4))


# ------------------------------------------------------------------ copy: long exact output
def gen_copy(r, level):
    n = [16, 30, 50, 80, 120][level]
    xs = [code4(r) for _ in range(n)]
    kind = r.randrange(4)
    if kind == 0:
        q, a = "Write these codes in reverse order (last first), separated by single spaces.", " ".join(xs[::-1])
    elif kind == 1:
        q, a = "Sort these codes in ascending order (digits before letters, character by character), separated by single spaces.", " ".join(sorted(xs))
    elif kind == 2:
        k = r.randint(3, 5)
        q = f"Write the codes in the same order, but leave out every {k}-th code (the {k}-th, {2 * k}-th, ...). Separate with single spaces."
        a = " ".join(x for i, x in enumerate(xs) if (i + 1) % k)
    else:
        q, a = "Write each code with its four characters in reverse order, keeping the codes in the same order. Separate with single spaces.", " ".join(x[::-1] for x in xs)
    return q + "\n\nCodes: " + " ".join(xs) + FINAL, {"type": "exact", "answer": a}


# ------------------------------------------------------------------ chars: letter-level work on random strings
def gen_chars(r, level):
    n = [14, 24, 38, 56, 80][level]
    s = "".join(r.choice("abcdefghkmnprstuvwxyz") for _ in range(n))
    kind = r.randrange(5)
    if kind == 0:
        q, g = "Write this string backwards (last character first).", {"type": "exact", "answer": s[::-1]}
    elif kind == 1:
        a, b = r.sample(sorted(set(s)), 2)
        q, g = f"How many times do the letters '{a}' and '{b}' occur in this string, added together?", {"type": "int", "answer": s.count(a) + s.count(b)}
    elif kind == 2:
        k = r.randint(3, 6)
        q, g = f"Delete every {k}-th character of this string (the {k}-th, {2 * k}-th, ...) and write what is left.", {"type": "exact", "answer": "".join(c for i, c in enumerate(s) if (i + 1) % k)}
    elif kind == 3:
        k = r.randint(2, 7)
        q = f"Replace every letter of this string by the letter {k} places later in the alphabet (after z comes a)."
        g = {"type": "exact", "answer": "".join(chr((ord(c) - 97 + k) % 26 + 97) for c in s)}
    else:
        k = r.randint(3, 5)
        q = f"Split this string into pieces of {k} characters (the last piece may be shorter), reverse the ORDER of the pieces, and write them joined with '-'."
        parts = [s[i:i + k] for i in range(0, len(s), k)]
        g = {"type": "exact", "answer": "-".join(parts[::-1])}
    return q + "\n\nString: " + s + FINAL, g


# ------------------------------------------------------------------ state: follow many steps
def gen_state(r, level):
    steps = [12, 24, 40, 65, 100][level]
    n = r.randint(6, 9)
    row = r.sample(G.NAMES, n); cur = row[:]; lines = []
    for _ in range(steps):
        t = r.randrange(4)
        if t == 0:
            i, j = r.sample(range(n), 2); cur[i], cur[j] = cur[j], cur[i]; lines.append(f"Swap the people in places {i + 1} and {j + 1}.")
        elif t == 1:
            a, b = r.sample(cur, 2); i, j = cur.index(a), cur.index(b); cur[i], cur[j] = cur[j], cur[i]; lines.append(f"{a} and {b} swap places.")
        elif t == 2:
            cur = cur[1:] + cur[:1]; lines.append("Everyone moves one place towards the front; the person in place 1 goes to the last place.")
        else:
            k = r.randint(2, n - 1); cur = cur[:k][::-1] + cur[k:]; lines.append(f"The first {k} people reverse their order.")
    return (f"{n} people stand in a row, from place 1 to place {n}: {', '.join(row)}.\n" + "\n".join(f"{i + 1}. {l}" for i, l in enumerate(lines)) +
            "\n\nWrite the final row from place 1 to the last place, names separated by single spaces." + FINAL, {"type": "exact", "answer": " ".join(cur)})


# ------------------------------------------------------------------ trace
def gen_trace(r, level):
    n = [10, 18, 28, 40, 56][level]
    k, m = r.randint(2, 5), r.randint(3, 9)
    kind = r.randrange(4)
    if kind == 0:
        s = "".join(r.choice("abcxyz") for _ in range(n))
        body = f"s = {s!r}\nout = ''\nfor i, ch in enumerate(s):\n    if ch in out[-{k}:]:\n        out += str(i % {m})\n    else:\n        out += ch.upper() if i % {k} == 0 else ch\nprint(out[::-1], len(out))"
    elif kind == 1:
        a = [r.randint(-9, 40) for _ in range(n)]
        body = f"xs = {a}\nst = []\nfor i, x in enumerate(xs):\n    while st and st[-1] % {k + 1} == x % {k + 1}:\n        x += st.pop()\n    st.append(x - i % {m})\nprint(st[-3:], len(st), sum(st))"
    elif kind == 2:
        ws = [r.choice(G.WORDS) for _ in range(n // 2)]
        body = f"ws = {ws}\nd = {{}}\nfor i, w in enumerate(ws):\n    key = w[i % len(w)]\n    d[key] = d.get(key, '') + w[-1 - i % 2]\nprint('|'.join(k + d[k] for k in sorted(d)))"
    else:
        a = [r.randint(1, 60) for _ in range(n)]
        body = f"xs = {a}\ni, acc, seen = 0, 0, []\nwhile i < len(xs) and len(seen) < {n}:\n    acc = (acc * {k} + xs[i]) % {m * 11 + 4}\n    seen.append(acc % 10)\n    i += 1 + acc % 2\nprint(''.join(map(str, seen)), acc, i)"
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(body, {})
    return ("What does this Python 3 program print? Give the exact output.\n\n```python\n" + body + "\n```" + FINAL, {"type": "exact", "answer": buf.getvalue().strip()})


# ------------------------------------------------------------------ arith
def gen_arith(r, level):
    kind = r.randrange(3)
    if kind == 0:
        k = [8, 14, 22, 32, 45][level]; xs = [r.randint(100000, 999999) for _ in range(k)]
        return "Add these numbers exactly: " + ", ".join(map(str, xs)) + "." + FINAL, {"type": "int", "answer": sum(xs)}
    if kind == 1:
        d = [9, 12, 15, 18, 22][level]; a, b = r.randint(10 ** (d - 1), 10 ** d), r.randint(10 ** (d - 1), 10 ** d)
        return f"Compute {a} * {b} exactly." + FINAL, {"type": "int", "answer": a * b}
    n = [14, 24, 38, 56, 80][level]; v = r.randint(20, 90); expr = [f"Start with {v}."]
    for _ in range(n):
        op = r.randrange(5); k = r.randint(2, 9)
        if op == 0: v += k * 7; expr.append(f"Add {k * 7}.")
        elif op == 1 and abs(v) < 10 ** 7: v *= k; expr.append(f"Multiply by {k}.")
        elif op == 2: v -= k * 11; expr.append(f"Subtract {k * 11}.")
        elif op == 3: v = v // k; expr.append(f"Divide by {k} and drop the remainder (floor division).")
        else: v = v % (k * 13) + k; expr.append(f"Take the remainder after dividing by {k * 13}, then add {k}.")
    return " ".join(expr) + " What is the result?" + FINAL, {"type": "int", "answer": v}


# ------------------------------------------------------------------ table
def gen_table(r, level):
    n = [60, 120, 200, 300, 420][level]
    regions, prods = ["north", "south", "east", "west"], r.sample(G.WORDS, 6)
    rows = [(i + 1, r.choice(regions), r.choice(prods), r.randint(1, 60), r.randint(2, 40)) for i in range(n)]
    csv = "id,region,product,units,price\n" + "\n".join(",".join(map(str, x)) for x in rows)
    reg, prod, thr = r.choice(regions), r.choice(prods), r.randint(15, 40)
    kind = r.randrange(4)
    if kind == 0:
        q, a = f"What is the total of units * price over all rows with region {reg} and product {prod}?", sum(u * p for _, g, pr, u, p in rows if g == reg and pr == prod)
    elif kind == 1:
        q, a = f"How many rows have product {prod}, units greater than {thr} and an even id?", sum(1 for i, _, pr, u, _ in rows if pr == prod and u > thr and i % 2 == 0)
    elif kind == 2:
        sub = [x for x in rows if x[1] == reg]; best = max(sub, key=lambda x: (x[3] * x[4], -x[0]))
        q, a = f"Among the rows with region {reg}, what is the id of the row with the largest units * price (lowest id on a tie)?", best[0]
    else:
        tot = {p: sum(u for _, g, pr, u, _ in rows if pr == p and g == reg) for p in prods}
        q, a = f"Within region {reg}, what is the total units of the product with the SECOND highest total units?", sorted(tot.values())[-2]
    return "Here is a CSV table.\n\n" + csv + "\n\n" + q + FINAL, {"type": "int", "answer": a}


# ------------------------------------------------------------------ lookup
def gen_lookup(r, level):
    n = [150, 300, 450, 600, 800][level]; hops = [6, 10, 14, 18, 24][level]
    ids = r.sample(range(10000, 99999), n)
    recs = [{"id": i, "code": code4(r) + "-" + str(r.randint(10, 99)), "next": r.choice(ids)} for i in ids]
    by = {x["id"]: x for x in recs}; start = r.choice(recs); cur = start
    for _ in range(hops): cur = by[cur["next"]]
    text = "\n".join(f"record {x['id']}: code {x['code']}, next {x['next']}" for x in recs)
    return (text + f"\n\nStart at record {start['id']}. Follow the 'next' field {hops} times. What is the code of the record you reach?" + FINAL,
            {"type": "exact", "answer": cur["code"]})


# ------------------------------------------------------------------ code (the reference templates of gen.py, fresh parameters and tests)
def gen_code(r, level, n):
    T = G.code_templates(r, level)
    name, desc, ref, mk = T[(n * 5 + level * 3) % len(T)]
    tests = []
    for _ in range(24):
        args = mk(); tests.append([list(args), ref(*json.loads(json.dumps(list(args))))])
    return (f"Write the Python function {desc}\nUse only the standard library. Reply with only the code in one ```python block.", {"type": "code", "name": name, "tests": tests})


GEN = {"copy": gen_copy, "chars": gen_chars, "state": gen_state, "trace": gen_trace, "arith": gen_arith, "table": gen_table, "lookup": gen_lookup}
LEVELS = 5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=20)
    ap.add_argument("--per-cell", type=int, default=6, help="items per family and level (5 levels)")
    ap.add_argument("--out", default=str(Path(__file__).parent / "items20.jsonl"))
    a = ap.parse_args()
    items = []
    for fam in list(GEN) + ["code"]:
        for level in range(LEVELS):
            r = random.Random(f"{a.seed}-{fam}-{level}")
            for n in range(a.per_cell):
                p, g = gen_code(r, level, n) if fam == "code" else GEN[fam](r, level)
                items.append({"id": f"{fam}-{level}-{n:03d}", "family": fam, "level": level, "n": n, "prompt": p, "grader": g})
    # the asking order: one item of every family per round, levels 2 3 1 4 0 in turn, so that a run stopped by the clock has
    # answered a balanced mix with the most telling (middle) levels first
    order = {2: 0, 3: 1, 1: 2, 4: 3, 0: 4}
    fams = list(GEN) + ["code"]
    items.sort(key=lambda it: (it["n"], order[it["level"]], fams.index(it["family"])))
    with open(a.out, "w", encoding="utf-8") as f:
        for it in items:
            f.write(json.dumps(it) + "\n")
    print(len(items), "items,", len(fams), "families x", LEVELS, "levels x", a.per_cell, "->", a.out)


if __name__ == "__main__":
    main()
