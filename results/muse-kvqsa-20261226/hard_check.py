import json, os, re, sys
s = open('make_jobs.py', encoding='utf-8').read().split('if sys.argv[1]')[0]; __file__ = os.path.abspath('make_jobs.py'); exec(s)
A = json.load(open('hard.json')); norm = lambda x: re.sub(r'[^a-z0-9,]', '', x.lower())
for d in sys.argv[1:]:
    n = 0
    for k, a in A.items():
        p = f'{d}/{k}.gen.json'
        if not os.path.exists(p): continue
        g = json.load(open(p)); t = tok.decode(g['gen_ids'], skip_special_tokens=False); open(f'{d}/{k}.txt', 'w', encoding='utf-8').write(t)
        m = re.findall(r'Answer:\s*(.+)', t.split('to=user<|message|>')[-1]); got = re.sub(r'<\|.*', '', m[-1]) if m else '(none)'; ok = norm(got) == norm(a) or (a.isdigit() and re.findall(r"\d+", got.replace(",", "")) == [a]); n += ok
        print(f"{d} {k}: {'RIGHT' if ok else 'WRONG'} got {got!r} want {a!r}, {len(g['gen_ids'])} tokens, {g['decode_tok_s']:.0f} tok/s")
    print(d, n, 'of', len(A))
