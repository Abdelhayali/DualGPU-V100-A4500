"""hard_live.py NAME [--url U] ...: 88 notes scattered over 200K tokens of source code, then six questions as turns of one chat (the text is
read once). Each question needs 10 to 18 notes together. temperature 0."""
import glob, json, random, re, sys, time, urllib.request
import os
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make_jobs.py'), encoding='utf-8').read().split('if sys.argv[1]')[0]; exec(s)
n = sys.argv[1]; x = sys.argv[2:]; url = x[x.index('--url') + 1] if '--url' in x else 'http://127.0.0.1:8900'; save = x[x.index('--save') + 1] if '--save' in x else HERE
r = random.Random(23); G = []; Q = []
W = 'amber basil cedar delta ember fjord grove heron ivory jasper kelp lilac maple nectar onyx pearl quartz raven slate topaz umber violet willow xenon yarrow zephyr'.split(); r.shuffle(W)
for k, w in ((10, W[:11]), (14, W[11:])):
    a = [f'station {w[i]} forwards every parcel to station {w[i+1]}.' for i in range(k)]; r.shuffle(a); G.append(a)
    Q.append((f'chain-{k}', f'A parcel starts at station {w[0]}. Follow the forwarding notes until a station that forwards to nobody. Which station is it?', w[k]))
w = r.sample(W, 16); v = [r.randrange(11, 990) for _ in w]; G.append([f'the {a} team spent {b} dollars in May.' for a, b in zip(w, v)]); Q.append(('sum-16', 'What did all teams together spend in May?', str(sum(v))))
v = r.sample(range(1000, 9999), 14); G.append([f'the release port is now {a}.' for a in v]); Q.append(('last-14', 'The release port was changed many times, in the order of the file. What was it after the fifth change, and what is it at the end of the file? Give the two numbers separated by a comma.', f'{v[4]}, {v[-1]}'))
w = r.sample(W, 18); c = [r.choice(['red', 'blue', 'green']) for _ in w]; G.append([f'the {a} lamp is {b}.' for a, b in zip(w, c)]); Q.append(('count-18', 'How many lamps are red?', str(c.count('red'))))
w = r.sample(W, 8); city = r.sample(['Oslo', 'Lima', 'Cairo', 'Seoul', 'Quito', 'Turin', 'Dakar', 'Perth'], 8); boss = r.sample(['Ada', 'Bo', 'Cleo', 'Dan', 'Eva', 'Finn', 'Gus', 'Hana'], 8)
a = [f'project {p} is run from {b}.' for p, b in zip(w, city)] + [f'the office in {b} is led by {p}.' for b, p in zip(city, boss)]; r.shuffle(a); G.append(a)
Q.append(('join-8', 'For each of the projects ' + ', '.join(w) + ', who leads the office it is run from? Give the 8 names in that order, separated by commas.', ', '.join(boss)))
order = [i for i, g in enumerate(G) for _ in g]; r.shuffle(order); it = [iter(g) for g in G]; notes = [next(it[i]) for i in order]
src = tok.encode(''.join(open(f, encoding='utf-8', errors='ignore').read() for f in sorted(glob.glob(SRC + '*.c*'))), add_special_tokens=False).ids[:197000]; st = len(src) // (len(notes) + 1); t = []
for i in range(len(notes) + 1):
    t.append(tok.decode(src[i * st:(i + 1) * st], skip_special_tokens=False))
    if i < len(notes): t.append(f'\n// Note: {notes[i]}\n')
head = 'Here is a source file.\n\n' + ''.join(t) + '\n\nThat was the file. Its comments contain notes that start with "Note:". '
if '--dry' in x: print(len(src), len(notes), [q[2] for q in Q]); sys.exit()
norm = lambda z: re.sub(r'[^a-z0-9,]', '', z.lower()); msgs = []; ok = tn = ms = rn = 0
for k, q, a in Q:
    msgs.append({'role': 'user', 'content': (head if not msgs else 'Next question about the notes in the same file: ') + q + ' End with one line "Answer: ...".'})
    b = {'model': 'muse-glimmer-1.5', 'messages': msgs, 'max_tokens': 4000, 'temperature': 0, 'reasoning_effort': 'medium'}
    j = json.load(urllib.request.urlopen(urllib.request.Request(url + '/v1/chat/completions', json.dumps(b).encode(), {'Content-Type': 'application/json'}), timeout=3600))
    m = j['choices'][0]['message']; c = m.get('content') or ''; g = re.findall(r'Answer:\s*(.+)', c); g = g[-1].strip('* ') if g else '(none)'
    good = norm(g) == norm(a) or (a.isdigit() and re.findall(r'\d+', g.replace(',', '')) == [a]); ok += good; T = j['timings']
    rd = max(T['predicted_n'] - (T.get('draft_n_accepted') or 0), 1); tn += T['predicted_n']; ms += T['predicted_ms']; rn += rd
    open(f'{save}/{n}-hard200-{k}.txt', 'w', encoding='utf-8').write((m.get('reasoning_content') or '') + '\n=====\n' + c)
    print(f"{n} | hard200 {k:8s} | {'RIGHT' if good else 'WRONG'} got {g!r} want {a!r} | read {T['prompt_n']} | {T['predicted_n']} tok at {T['predicted_per_second']:.1f} tok/s, {T['predicted_ms']/rd:.1f} ms/round", flush=True)
    msgs.append({'role': 'assistant', 'content': c})
print(f'{n} | HARD200 {ok} of {len(Q)} | {1000*tn/ms:.1f} tok/s | {ms/rn:.1f} ms/round', flush=True)
