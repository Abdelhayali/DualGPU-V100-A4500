"""jobs-hard.jsonl: 6 questions over 72K tokens of source code that need many far-apart notes together. Right answers in hard.json."""
import os, random, sys
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make_jobs.py'), encoding='utf-8').read().split('if sys.argv[1]')[0]; exec(s)
src_ids = tok.encode(''.join(open(SRC + f, encoding='utf-8').read() for f in ('glimmer_engine.cu', 'nc_kquant_kernels.cu')), add_special_tokens=False).ids
jobs, ans = [], {}
def add(name, notes, q, a, off):
    n = 72000; step = n // (len(notes) + 1); t = []
    for i in range(len(notes) + 1):
        t.append(tok.decode(src_ids[off + i*step:off + (i+1)*step], skip_special_tokens=False))
        if i < len(notes): t.append(f'\n// Note: {notes[i]}\n')
    jobs.append({'id': name, 'prompt_ids': ids_of('Here is a source file.\n\n' + ''.join(t) + '\n\nThat was the file. Its comments contain notes that start with "Note:". ' + q + ' End with one line "Answer: ...".', 'medium'), 'gen': 3000, 'tf': 0}); ans[name] = a
r = random.Random(11)
def words(k): return r.sample('amber basil cedar delta ember fjord grove heron ivory jasper kelp lilac maple nectar onyx pearl quartz raven slate topaz umber violet willow xenon yarrow zephyr'.split(), k)
for nm, k, off in (('chain-10', 10, 0), ('chain-14', 14, 9000)):
    w = words(k + 1); notes = [f'station {w[i]} forwards every parcel to station {w[i+1]}.' for i in range(k)]; r.shuffle(notes)
    add(nm, notes, f'A parcel starts at station {w[0]}. Follow the forwarding notes until a station that forwards to nobody. Which station is it?', w[k], off)
t = words(16); v = [r.randrange(11, 990) for _ in t]
add('sum-16', [f'the {x} team spent {y} dollars in May.' for x, y in zip(t, v)], 'What did all teams together spend in May?', str(sum(v)), 20000)
v = r.sample(range(1000, 9999), 14)
add('last-14', [f'the release port is now {x}.' for x in v], 'The release port was changed many times, in the order of the file. What was it after the fifth change, and what is it at the end of the file? Give the two numbers separated by a comma.', f'{v[4]}, {v[-1]}', 5000)
w = words(18); c = [r.choice(['red', 'blue', 'green']) for _ in w]
add('count-18', [f'the {x} lamp is {y}.' for x, y in zip(w, c)], 'How many lamps are red?', str(c.count('red')), 30000)
w = words(8); city = r.sample(['Oslo', 'Lima', 'Cairo', 'Seoul', 'Quito', 'Turin', 'Dakar', 'Perth'], 8); boss = r.sample(['Ada', 'Bo', 'Cleo', 'Dan', 'Eva', 'Finn', 'Gus', 'Hana'], 8)
notes = [f'project {a} is run from {b}.' for a, b in zip(w, city)] + [f'the office in {b} is led by {p}.' for b, p in zip(city, boss)]; r.shuffle(notes)
add('join-8', notes, 'For each of the projects ' + ', '.join(w) + ', who leads the office it is run from? Give the 8 names in that order, separated by commas.', ', '.join(boss), 14000)
json.dump(ans, open(HERE + '/hard.json', 'w'), indent=1)
open(HERE + '/jobs-hard.jsonl', 'w').write(''.join(json.dumps(j, separators=(',', ':')) + '\n' for j in jobs)); print(ans, [len(j['prompt_ids']) for j in jobs])
