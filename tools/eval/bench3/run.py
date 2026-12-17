"""Benchmark v3 runner: ask a server every item of items.jsonl and grade the answers.

    python run.py --port 8900 --label v100-q3kxxs [--items items.jsonl] [--limit N] [--effort xhigh] [--quick]
    python run.py --port 8900 --label NAME --items items20.jsonl --minutes 20      the 20-minute separating benchmark (gen20.py)

Writes results/<label>.jsonl (one line per item: ok, answer, tokens, finish, seconds). It can be stopped and started again:
finished items are skipped. Temperature 0, reasoning on at effort xhigh, and room for 100,000 tokens per answer, so no answer
is cut off (--quick: reasoning off, same room). An answer that was cut off at the token limit counts as wrong and is marked."""
import argparse, json, re, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path

HERE = Path(__file__).parent


def chat(port, prompt, max_tokens, think, effort=None):
    body = {"messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens, "temperature": 0,
            "chat_template_kwargs": {} if think else {"enable_thinking": False}}
    if think and effort:
        body["reasoning_effort"] = effort
    req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    t = time.time()
    d = json.loads(urllib.request.urlopen(req, timeout=7200).read())
    c = d["choices"][0]
    tm = d.get("timings") or {}
    return (c["message"].get("content") or "").strip(), c.get("finish_reason"), (d.get("usage") or {}).get("completion_tokens"), time.time() - t, tm.get("predicted_per_second")


def last_answer(text):
    m = re.findall(r"ANSWER:\s*(.+)", text)
    return m[-1].strip().strip("`*").strip() if m else None


def norm(s):
    return re.sub(r"\s+", " ", str(s)).strip().strip(".").strip("'\"").lower()


def grade(g, text):
    """(ok, what the model answered)"""
    if g["type"] == "code":
        blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", text, re.S)
        code = "\n\n".join(blocks) if blocks else text
        test = ("import json, sys\n" + code + f"\n\n_t = json.loads({json.dumps(json.dumps(g['tests']))})\n"
                f"_bad = 0\nfor _a, _want in _t:\n    try:\n        _got = {g['name']}(*_a)\n        _got = json.loads(json.dumps(_got))\n"
                "    except Exception as e:\n        _got = 'EXC ' + type(e).__name__\n    _bad += _got != _want\nprint('BAD', _bad)\nsys.exit(1 if _bad else 0)\n")
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
            f.write(test); path = f.name
        try:
            r = subprocess.run([sys.executable, "-I", path], capture_output=True, text=True, timeout=20)
            ok, note = r.returncode == 0, (r.stdout.strip().splitlines() or r.stderr.strip().splitlines() or [""])[-1][:80]
        except subprocess.TimeoutExpired:
            ok, note = False, "timeout"
        Path(path).unlink(missing_ok=True)
        return ok, note
    a = last_answer(text)
    if a is None:
        return False, None
    if g["type"] == "int":
        m = re.findall(r"-?\d[\d,_ ]*", a)
        try:
            return bool(m) and int(re.sub(r"[,_ ]", "", m[-1])) == g["answer"], a[:80]
        except ValueError:
            return False, a[:80]
    if g["type"] == "exact":
        return norm(a) == norm(g["answer"]), a[:120]
    if g["type"] == "tool":
        try:
            d = json.loads(a[a.index("{"):a.rindex("}") + 1])
            args = d.get("args") or {}
            same = d.get("tool") == g["tool"] and set(args) == set(g["args"]) and all(norm(args[k]) == norm(v) for k, v in g["args"].items())
            return same, a[:120]
        except Exception:
            return False, a[:120]
    return False, a[:80]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--items", default=str(HERE / "items.jsonl"))
    ap.add_argument("--limit", type=int, default=0, help="only every k-th item so that about N items run (a quick look)")
    ap.add_argument("--quick", action="store_true", help="reasoning off (faster); answers still get the full room")
    ap.add_argument("--effort", default="xhigh", help="reasoning effort sent to the server")
    ap.add_argument("--max-tokens", type=int, default=0, help="0: 100000, reasoning on or off (never cut off in practice)")
    ap.add_argument("--minutes", type=float, default=0, help="stop asking new items after this many minutes (0: ask all); the item in progress is finished, never cut")
    ap.add_argument("--out-dir", default=str(HERE / "results"))
    a = ap.parse_args()
    items = [json.loads(l) for l in open(a.items, encoding="utf-8")]
    if a.limit and a.limit < len(items):
        step = len(items) / a.limit
        items = [items[int(i * step)] for i in range(a.limit)]
    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    path = out / f"{a.label}.jsonl"
    done = {json.loads(l)["id"] for l in open(path, encoding="utf-8")} if path.exists() else set()
    t0, n_ok, n = time.time(), 0, 0
    with open(path, "a", encoding="utf-8") as f:
        for it in items:
            if it["id"] in done:
                continue
            if a.minutes and time.time() - t0 >= a.minutes * 60:
                print(f"time is up after {n} items ({a.minutes:g} min): the rest is left unasked", flush=True)
                break
            try:
                mt = a.max_tokens or 100000   # reasoning on or off: room enough that no answer is cut off
                text, fin, tok, sec, tps = chat(a.port, it["prompt"], mt, not a.quick, a.effort)
                if fin == "length":   # never grade a cut-off answer: ask once more with twice the room
                    text, fin, tok, sec, tps = chat(a.port, it["prompt"], 2 * mt, not a.quick, a.effort)
                ok, ans = grade(it["grader"], text)
                if fin == "length":
                    ok = False
            except Exception as e:
                text, fin, tok, sec, tps, ok, ans = "", "error", 0, 0, None, False, str(e)[:80]
            n += 1; n_ok += ok
            f.write(json.dumps({"id": it["id"], "family": it["family"], "level": it["level"], "ok": bool(ok), "answer": ans, "finish": fin,
                                "tokens": tok, "seconds": round(sec, 2), "tps": tps, "reply_tail": text[-300:]}) + "\n")
            f.flush()
            if n % 20 == 0:
                print(f"{n} items, {100 * n_ok / n:.1f}% right, {time.time() - t0:.0f} s", flush=True)
    print(f"DONE {a.label}: {n} new items, {time.time() - t0:.0f} s -> {path}", flush=True)


if __name__ == "__main__":
    main()
