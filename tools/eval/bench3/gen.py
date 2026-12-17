"""Benchmark v3 items: many machine-made, exactly graded tasks, so that two close models can be told apart.

Why: the hard suite has 16 coding and 8 search tasks. One task is 6-12 points, and the same weights moved by 3 points when
only the arithmetic path changed. Here every model answers the same ~500 fresh items (made from a seed, so they are in no
training set), every answer is checked by a program, and score.py gives a confidence interval and a paired test.

    python gen.py [--seed 3] [--out items.jsonl]

Families (each with easy to hard levels):
  trace     what does this Python program print          (executed here to get the answer)
  arith     exact integer arithmetic in words and digits
  code      write a function; hidden tests against a reference
  table     a question over a CSV table in the prompt
  logic     an ordering puzzle with one solution (checked by brute force)
  format    transform text exactly as told
  lookup    two-hop lookup in a long list of records
  tool      choose a tool and its arguments as JSON
Every answer ends with a line "ANSWER: ..." (code items: one python block)."""
import argparse, io, itertools, json, random, contextlib
from pathlib import Path

FINAL = "\n\nEnd your reply with one line in exactly this form:\nANSWER: <your answer>"
NAMES = ["Amal", "Bashir", "Carla", "Dawit", "Elena", "Farid", "Greta", "Hamza", "Ines", "Jonas", "Kamal", "Lena", "Musa",
         "Nadia", "Omar", "Petra", "Qasim", "Rosa", "Samir", "Tanya", "Umar", "Vera", "Walid", "Xenia", "Yara", "Zaid"]
WORDS = ["amber", "basalt", "cedar", "delta", "ember", "fjord", "garnet", "harbor", "indigo", "juniper", "kelp", "lagoon",
         "marble", "nectar", "opal", "pewter", "quartz", "russet", "saffron", "tundra", "umber", "violet", "willow", "zephyr"]


def item(fam, level, prompt, grader, n):
    return {"id": f"{fam}-{level}-{n:03d}", "family": fam, "level": level, "prompt": prompt, "grader": grader}


# ------------------------------------------------------------------ trace
def gen_trace(r, level):
    n = [9, 13, 18][level]
    a = [r.randint(-9, 30) for _ in range(n)]
    k, m = r.randint(2, 5), r.randint(3, 9)
    kind = r.randrange(6)
    if kind == 0:
        body = f"xs = {a}\nacc = 0\nfor i, x in enumerate(xs):\n    if x % {k} == i % {k}:\n        acc += x * i\n    else:\n        acc -= x // {m}\nprint(acc)"
    elif kind == 1:
        body = f"xs = {a}\nout = []\nfor x in sorted(set(xs), reverse=True):\n    if x % {k}:\n        out.append(x * {m} - len(out))\nprint(sum(out), len(out), out[-1] if out else None)"
    elif kind == 2:
        w = [r.choice(WORDS) for _ in range(n // 2 + 1)]
        body = f"ws = {w}\nd = {{}}\nfor w in ws:\n    key = w[{k % 3}]\n    d[key] = d.get(key, 0) + len(w) * {m}\nprint(sorted(d.items())[-1], sum(d.values()) % {k + 5})"
    elif kind == 3:
        body = f"x, y = {a[0]}, {a[1] + 40}\nsteps = 0\nwhile y > 0 and steps < {n + 6}:\n    x, y = y % {m + 2} + x, y // {k} - (steps % 2)\n    steps += 1\nprint(x, y, steps)"
    elif kind == 4:
        body = f"def f(v, d=0):\n    if d == {level + 3} or v < {k}:\n        return v + d\n    return f(v // {k}, d + 1) * 2 - f(v - {m}, d + 1)\nprint([f(v) for v in {a[:5 + level]}])"
    else:
        s = "".join(r.choice("abcxyz") for _ in range(n + 6))
        body = f"s = {s!r}\nout = ''\nfor i, ch in enumerate(s):\n    if ch in out[-{k}:]:\n        out += str(i % {m})\n    else:\n        out += ch.upper() if i % {k} == 0 else ch\nprint(out[::-1], len(out))"
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(body, {})
    ans = buf.getvalue().strip()
    return ("What does this Python 3 program print? Give the exact output.\n\n```python\n" + body + "\n```" + FINAL,
            {"type": "exact", "answer": ans})


# ------------------------------------------------------------------ arith
def gen_arith(r, level):
    kind = r.randrange(4)
    if kind == 0:
        d = [7, 10, 14][level]
        a, b = r.randint(10 ** (d - 1), 10 ** d), r.randint(10 ** (d - 1), 10 ** d)
        return f"Compute {a} * {b} exactly." + FINAL, {"type": "int", "answer": a * b}
    if kind == 1:
        n = [9, 14, 20][level]
        v = r.randint(20, 90); expr = [f"Start with {v}."]
        for _ in range(n):
            op = r.randrange(4); k = r.randint(2, 9)
            if op == 0: v += k * 7; expr.append(f"Add {k * 7}.")
            elif op == 1: v *= k; expr.append(f"Multiply by {k}.")
            elif op == 2: v -= k * 11; expr.append(f"Subtract {k * 11}.")
            else: v = v // k; expr.append(f"Divide by {k} and drop the remainder (floor division).")
        return " ".join(expr) + " What is the result?" + FINAL, {"type": "int", "answer": v}
    if kind == 2:
        import math
        hi = [5000, 200000, 8000000][level]; g = r.randint(2, 12); x, y = g * r.randint(3, hi // 10), g * r.randint(3, hi // 10)
        return f"What is the least common multiple of {x} and {y}?" + FINAL, {"type": "int", "answer": x * y // math.gcd(x, y)}
    people = r.sample(NAMES, 4 + level); p = {x: r.randint(12, 80) for x in people}; st = dict(p); lines = []
    for _ in range(8 + 5 * level):
        x, y = r.sample(people, 2); amt = r.randint(1, 9)
        if r.random() < 0.5: st[x] -= amt; st[y] += amt; lines.append(f"{x} gives {amt} coins to {y}.")
        else: st[x] *= 2; lines.append(f"{x} doubles their coins.")
    q = r.choice(people)
    intro = " ".join(f"{x} has {v} coins." for x, v in p.items())
    return intro + " " + " ".join(lines) + f" How many coins does {q} have now?" + FINAL, {"type": "int", "answer": st[q]}


# ------------------------------------------------------------------ code (function + hidden tests against a reference)
def _ref_runs(xs):
    out, i = [], 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[j + 1] == xs[j]: j += 1
        out.append([xs[i], j - i + 1]); i = j + 1
    return out


def code_templates(r, level):
    k, m = r.randint(2, 5), r.randint(3, 7)
    T = []
    T.append(("kth_distinct", f"`kth_distinct(xs: list[int], k: int)` returns the k-th smallest DISTINCT value of xs (k starts at 1), or None if there are fewer than k distinct values.",
              lambda xs, kk: (sorted(set(xs))[kk - 1] if 0 < kk <= len(set(xs)) else None),
              lambda: ([r.randint(-5, 9) for _ in range(r.randint(0, 9))], r.randint(1, 6))))
    T.append(("window_max_sum", f"`window_max_sum(xs: list[int], w: int)` returns the largest sum of any {('w consecutive' )} elements of xs; 0 if xs has fewer than w elements.",
              lambda xs, w: max((sum(xs[i:i + w]) for i in range(len(xs) - w + 1)), default=0),
              lambda: ([r.randint(-9, 9) for _ in range(r.randint(0, 10))], r.randint(1, 4))))
    T.append(("runs", "`runs(xs: list)` returns a list of [value, count] pairs for each run of equal neighbours, in order.",
              _ref_runs, lambda: ([r.choice("abc") for _ in range(r.randint(0, 10))],)))
    T.append(("rotate_words", f"`rotate_words(s: str, n: int)` splits s on single spaces and moves the first n words to the end (n may exceed the word count: rotate modulo the count; an empty string stays empty), then joins with single spaces.",
              lambda s, n: (" ".join(s.split(" ")[n % len(s.split(" ")):] + s.split(" ")[:n % len(s.split(" "))]) if s else ""),
              lambda: (" ".join(r.choice(WORDS) for _ in range(r.randint(0, 6))), r.randint(0, 9))))
    T.append(("digit_root_base", f"`digit_root_base(n: int)` writes the non-negative integer n in base {k + 4}, adds its digits, and repeats on the sum until one base-{k + 4} digit is left; return that digit as an int.",
              lambda n, b=k + 4: _droot(n, b),
              lambda: (r.randint(0, 10 ** 6),)))
    T.append(("merge_close", f"`merge_close(iv: list[list[int]])` merges intervals [a, b] that overlap or whose gap is at most {k} (b1 + {k} >= a2), and returns them sorted by start.",
              lambda iv, g=k: _merge(iv, g), lambda: ([[a, a + r.randint(0, 6)] for a in (r.randint(0, 40) for _ in range(r.randint(0, 7)))],)))
    T.append(("mode_ties", "`mode_ties(xs: list[int])` returns the most frequent value; on a tie the LARGEST value; None for an empty list.",
              lambda xs: (max(set(xs), key=lambda v: (xs.count(v), v)) if xs else None),
              lambda: ([r.randint(0, 5) for _ in range(r.randint(0, 9))],)))
    T.append(("caesar_skip", f"`caesar_skip(s: str)` shifts every lowercase letter forward by {m} (wrapping z to a), but leaves every {k}-th character of s unchanged (positions {k - 1}, {2 * k - 1}, ... counting from 0); other characters stay.",
              lambda s, kk=k, mm=m: "".join(c if (i + 1) % kk == 0 or not c.islower() else chr((ord(c) - 97 + mm) % 26 + 97) for i, c in enumerate(s)),
              lambda: ("".join(r.choice("abxyz Q-") for _ in range(r.randint(0, 12))),)))
    T.append(("pair_count", f"`pair_count(xs: list[int])` returns the number of index pairs i < j with (xs[i] + xs[j]) divisible by {m}.",
              lambda xs, mm=m: sum((xs[i] + xs[j]) % mm == 0 for i in range(len(xs)) for j in range(i + 1, len(xs))),
              lambda: ([r.randint(-9, 20) for _ in range(r.randint(0, 9))],)))
    T.append(("transpose_ragged", "`transpose_ragged(rows: list[list[int]])` returns the columns of a ragged table: column c holds rows[i][c] for every row long enough, in row order; columns stop at the longest row.",
              lambda rows: [[row[c] for row in rows if c < len(row)] for c in range(max((len(x) for x in rows), default=0))],
              lambda: ([[r.randint(0, 9) for _ in range(r.randint(0, 4))] for _ in range(r.randint(0, 4))],)))
    T.append(("balanced_prefix", "`balanced_prefix(s: str)` returns the length of the longest prefix of s in which the brackets ()[] are balanced and properly nested (other characters are ignored); 0 if none.",
              _balanced_prefix, lambda: ("".join(r.choice("()[]a") for _ in range(r.randint(0, 10))),)))
    T.append(("step_change", f"`step_change(xs: list[int])` returns the indices i >= 1 where abs(xs[i] - xs[i-1]) >= {m}, as a list.",
              lambda xs, mm=m: [i for i in range(1, len(xs)) if abs(xs[i] - xs[i - 1]) >= mm],
              lambda: ([r.randint(0, 20) for _ in range(r.randint(0, 9))],)))
    T.append(("to_base_fixed", f"`to_base_fixed(n: int, width: int)` returns the non-negative n in base {k + 1} as a string of digits, left-padded with '0' to at least width characters.",
              lambda n, w, b=k + 1: "".join(_digits(n, b)).rjust(w, "0"), lambda: (r.randint(0, 5000), r.randint(0, 9))))
    T.append(("group_anagrams_sorted", "`group_anagrams_sorted(ws: list[str])` groups words that are anagrams; each group sorted alphabetically, groups sorted by their first word; return a list of lists.",
              lambda ws: sorted((sorted(g) for g in _groups(ws)), key=lambda g: g[0]),
              lambda: ([ "".join(r.sample("abt", r.randint(1, 3))) for _ in range(r.randint(0, 7))],)))
    T.append(("clip_sum", f"`clip_sum(xs: list[int], lo: int, hi: int)` adds the values after clipping each one into [lo, hi]; if lo > hi return None.",
              lambda xs, lo, hi: (None if lo > hi else sum(min(max(x, lo), hi) for x in xs)),
              lambda: ([r.randint(-20, 20) for _ in range(r.randint(0, 8))], r.randint(-8, 4), r.randint(-4, 9))))
    T.append(("second_gap", "`second_gap(xs: list[int])` sorts the distinct values and returns the second largest gap between neighbours; None if there are fewer than two gaps.",
              lambda xs: (sorted(b - a for a, b in zip(sorted(set(xs)), sorted(set(xs))[1:]))[-2] if len(set(xs)) >= 3 else None),
              lambda: ([r.randint(0, 30) for _ in range(r.randint(0, 8))],)))
    return T


def _droot(v, b):
    while v >= b:
        v = sum(int(c) for c in _digits(v, b))
    return v


def _digits(v, b):
    if v == 0: return ["0"]
    out = []
    while v: out.append(str(v % b)); v //= b
    return out[::-1]


def _merge(iv, g):
    out = []
    for a, b in sorted(map(list, iv)):
        if out and out[-1][1] + g >= a: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return out


def _groups(ws):
    d = {}
    for w in ws: d.setdefault("".join(sorted(w)), []).append(w)
    return d.values()


def _balanced_prefix(s):
    st, best = [], 0
    for i, c in enumerate(s):
        if c in "([": st.append(c)
        elif c in ")]":
            if not st or (st[-1] + c) not in ("()", "[]"): break
            st.pop()
        if not st: best = i + 1
    return best


def gen_code(r, level, which):
    T = code_templates(r, level)
    name, desc, ref, mk = T[which % len(T)]
    tests = []
    for _ in range(14):
        args = mk()
        tests.append([list(args), ref(*json.loads(json.dumps(list(args))))])
    prompt = (f"Write the Python function {desc}\nUse only the standard library. Reply with only the code in one ```python block.")
    return prompt, {"type": "code", "name": name, "tests": tests}


# ------------------------------------------------------------------ table
def gen_table(r, level):
    n = [45, 90, 160][level]
    regions, prods = ["north", "south", "east", "west"], r.sample(WORDS, 5)
    rows = [(i + 1, r.choice(regions), r.choice(prods), r.randint(1, 60), r.randint(2, 40)) for i in range(n)]
    csv = "id,region,product,units,price\n" + "\n".join(",".join(map(str, x)) for x in rows)
    reg, prod, thr = r.choice(regions), r.choice(prods), r.randint(15, 40)
    kind = r.randrange(4)
    if kind == 0:
        q, a = f"What is the total of units * price over all rows with region {reg}?", sum(u * p for _, g, _, u, p in rows if g == reg)
    elif kind == 1:
        q, a = f"How many rows have product {prod} and units greater than {thr}?", sum(1 for _, _, pr, u, _ in rows if pr == prod and u > thr)
    elif kind == 2:
        best = max(rows, key=lambda x: (x[3] * x[4], -x[0])); q, a = "What is the id of the row with the largest units * price (lowest id on a tie)?", best[0]
    else:
        tot = {g: sum(u for _, gg, _, u, _ in rows if gg == g) for g in regions}
        q, a = "What is the total units of the region with the SECOND highest total units?", sorted(tot.values())[-2]
    return "Here is a CSV table.\n\n" + csv + "\n\n" + q + FINAL, {"type": "int", "answer": a}


# ------------------------------------------------------------------ logic (ordering puzzle, unique solution)
def gen_logic(r, level):
    n = [5, 6, 7][level]
    while True:
        people = r.sample(NAMES, n); order = people[:]; r.shuffle(order); pos = {p: i for i, p in enumerate(order)}
        clues, checks = [], []
        for _ in range(40):
            a, b = r.sample(people, 2); t = r.randrange(4)
            if t == 0 and pos[a] < pos[b]: clues.append(f"{a} finished before {b}."); checks.append(lambda o, a=a, b=b: o[a] < o[b])
            elif t == 1 and abs(pos[a] - pos[b]) == 1: clues.append(f"{a} and {b} finished next to each other."); checks.append(lambda o, a=a, b=b: abs(o[a] - o[b]) == 1)
            elif t == 2 and abs(pos[a] - pos[b]) > 1: clues.append(f"{a} and {b} did not finish next to each other."); checks.append(lambda o, a=a, b=b: abs(o[a] - o[b]) > 1)
            elif t == 3: clues.append(f"{a} did not finish in place {(pos[a] + 1) % n + 1}."); checks.append(lambda o, a=a, k=(pos[a] + 1) % n: o[a] != k)
            sols = [p for p in itertools.permutations(people) if all(c({x: i for i, x in enumerate(p)}) for c in checks)]
            if len(sols) == 1 and len(clues) >= n: break
        else:
            continue
        break
    k = r.randrange(n)
    return (f"{n} runners finished a race with no ties: {', '.join(sorted(people))}.\n" + "\n".join("- " + c for c in clues) +
            f"\n\nWho finished in place {k + 1}?" + FINAL, {"type": "exact", "answer": order[k]})


# ------------------------------------------------------------------ format (exact text transformation)
def gen_format(r, level):
    n = [12, 20, 32][level]
    ws = [r.choice(WORDS) for _ in range(n)]; k = r.randint(2, 4); kind = r.randrange(4)
    if kind == 0:
        q, a = f"Reverse the order of these words, then write every {k}-th word of the result (the {k}-th, {2 * k}-th, ...) in uppercase. Words separated by single spaces.", None
        rev = ws[::-1]; a = " ".join(w.upper() if (i + 1) % k == 0 else w for i, w in enumerate(rev))
    elif kind == 1:
        q = "Sort these words by their last letter, ties by the whole word alphabetically, and join them with '-'."
        a = "-".join(sorted(ws, key=lambda w: (w[-1], w)))
    elif kind == 2:
        q = f"Keep only the words longer than {k + 2} letters, replace each by its length followed by its first letter, and join with commas (no spaces)."
        a = ",".join(f"{len(w)}{w[0]}" for w in ws if len(w) > k + 2)
    else:
        q = f"Write each word with its letters reversed, but leave every word at an even position (2nd, 4th, ...) unchanged. Separate with single spaces."
        a = " ".join(w if (i + 1) % 2 == 0 else w[::-1] for i, w in enumerate(ws))
    if not a:   # nothing left to write: draw again
        return gen_format(r, level)
    return q + "\n\nWords: " + " ".join(ws) + FINAL, {"type": "exact", "answer": a}


# ------------------------------------------------------------------ lookup (two hops in a long list)
def gen_lookup(r, level):
    n = [120, 300, 600][level]
    ids = r.sample(range(10000, 99999), n)
    recs = [{"id": i, "owner": r.choice(NAMES) + str(r.randint(100, 999)), "code": r.choice(WORDS) + "-" + str(r.randint(10, 99)), "next": r.choice(ids)} for i in ids]
    by = {x["id"]: x for x in recs}; start = r.choice(recs); hops = [5, 8, 12][level]
    cur = start
    for _ in range(hops): cur = by[cur["next"]]
    text = "\n".join(f"record {x['id']}: owner {x['owner']}, code {x['code']}, next {x['next']}" for x in recs)
    return (text + f"\n\nStart at record {start['id']}. Follow the 'next' field {hops} times. What is the code of the record you reach?" + FINAL,
            {"type": "exact", "answer": cur["code"]})


# ------------------------------------------------------------------ tool (choose a tool and arguments)
TOOLS = [{"name": "book_room", "args": ["room", "day", "hours"], "doc": "hours = how many hours, a number"},
         {"name": "send_invoice", "args": ["client", "amount", "currency"], "doc": "amount = the total to pay, a number"},
         {"name": "set_alarm", "args": ["time", "label"], "doc": "time = when the alarm rings, as HH:MM"},
         {"name": "convert_units", "args": ["value", "from", "to"], "doc": "value = the number to convert"},
         {"name": "create_ticket", "args": ["title", "priority"], "doc": "priority = high, medium or low"},
         {"name": "refund_order", "args": ["order_id", "amount"], "doc": "amount = the money returned to the customer, a number"}]


def gen_tool(r, level):
    t = r.choice(TOOLS); who = r.choice(NAMES)
    if t["name"] == "book_room":
        h1, d = r.randint(8, 13), r.randint(1, 4); room = r.choice(["A", "B", "C"]) + str(r.randint(1, 9)); day = r.choice(["Monday", "Tuesday", "Friday"])
        req, args = f"{who} needs room {room} on {day} from {h1}:00 until {h1 + d}:00.", {"room": room, "day": day, "hours": d}
    elif t["name"] == "send_invoice":
        q, p = r.randint(2, 9), r.randint(11, 90) * 10; cur = r.choice(["EUR", "USD", "SAR"]); disc = r.choice([10, 20, 25]) if level else 0
        req = f"Bill {who} for {q} units at {p} {cur} each" + (f", with a {disc}% discount on the total." if disc else ".")
        args = {"client": who, "amount": q * p * (100 - disc) // 100, "currency": cur}
    elif t["name"] == "set_alarm":
        h, mi, back = r.randint(9, 20), r.choice([0, 15, 30, 45]), r.choice([20, 35, 50]) + 60 * level; tot = h * 60 + mi - back; lab = r.choice(WORDS)
        req, args = f"I have a call named '{lab}' at {h:02d}:{mi:02d}. Wake me {back} minutes before it.", {"time": f"{tot // 60:02d}:{tot % 60:02d}", "label": lab}
    elif t["name"] == "convert_units":
        v = r.randint(2, 90); a, b = r.choice([("km", "m"), ("kg", "g"), ("h", "min")])
        req, args = f"How much is {v} {a} in {b}? Use the tool, do not compute it yourself.", {"value": v, "from": a, "to": b}
    elif t["name"] == "create_ticket":
        hrs = r.randint(1, 72); pr = "high" if hrs <= 4 else "medium" if hrs <= 24 else "low"; title = f"{r.choice(WORDS)} sensor offline"
        req, args = f"Open a ticket titled '{title}'. It must be fixed within {hrs} hours. Priority rule: high if within 4 hours, medium if within 24, otherwise low.", {"title": title, "priority": pr}
    else:
        oid, paid, kept = r.randint(1000, 9999), r.randint(4, 30) * 20, r.choice([5, 10, 15])
        if level:
            req, args = f"Order {oid} was paid {paid}. Refund it but keep a restocking fee of {kept}% of what was paid.", {"order_id": oid, "amount": paid - paid * kept // 100}
        else:
            req, args = f"Order {oid} was paid {paid}. Refund it but keep a {kept} restocking fee.", {"order_id": oid, "amount": paid - kept}
    extra = r.sample([x for x in TOOLS if x["name"] != t["name"]], 2 + level) + [t]; r.shuffle(extra)
    spec = "\n".join(f"- {x['name']}({', '.join(x['args'])}): {x['doc']}" for x in extra)
    return (f"You can call exactly one of these tools:\n{spec}\n\nRequest: {req}\n\nReply with the call as JSON on the last line, in this form:\n"
            'ANSWER: {"tool": "<name>", "args": {...}}', {"type": "tool", "tool": t["name"], "args": args})


GEN = {"trace": gen_trace, "arith": gen_arith, "table": gen_table, "logic": gen_logic, "format": gen_format, "lookup": gen_lookup, "tool": gen_tool}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--per-level", type=int, default=10, help="items per family and level (3 levels)")
    ap.add_argument("--out", default=str(Path(__file__).parent / "items.jsonl"))
    a = ap.parse_args()
    items = []
    for fam, fn in GEN.items():
        for level in range(3):
            r = random.Random(f"{a.seed}-{fam}-{level}")
            for n in range(a.per_level):
                p, g = fn(r, level)
                items.append(item(fam, level, p, g, n))
    for level in range(3):
        r = random.Random(f"{a.seed}-code-{level}")
        for n in range(a.per_level + 2):
            p, g = gen_code(r, level, n)
            items.append(item("code", level, p, g, n))
    with open(a.out, "w", encoding="utf-8") as f:
        for it in items:
            f.write(json.dumps(it) + "\n")
    fams = {}
    for it in items: fams[it["family"]] = fams.get(it["family"], 0) + 1
    print(len(items), "items", fams, "->", a.out)


if __name__ == "__main__":
    main()
