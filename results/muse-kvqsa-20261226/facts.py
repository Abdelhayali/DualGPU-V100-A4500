"""facts.py DIR...: how many of the 12 hidden codes are right, and the answer text of every job."""
import json, os, re, sys
s = open('make_jobs.py', encoding='utf-8').read().split('if sys.argv[1]')[0]; __file__ = os.path.abspath('make_jobs.py'); exec(s)
F = json.load(open('facts.json'))
for d in sys.argv[1:]:
    for f in sorted(glob.glob(d + '/*.gen.json')):
        g = json.load(open(f)); t = tok.decode(g['gen_ids'], skip_special_tokens=False)
        open(f[:-9] + '.txt', 'w', encoding='utf-8').write(t)
        if g['id'].startswith('facts'):
            a = dict(re.findall(r'(\w+)\W{1,6}(\d{6})', t)); ok = [n for n in F['names'] if a.get(n) == F['codes'][n]]
            print(d, 'right', len(ok), 'of 12; wrong or missing:', [(n, a.get(n), F['codes'][n], 'place %d' % F['order_in_text'].index(n)) for n in F['names'] if n not in ok]); print(t[-900:])
