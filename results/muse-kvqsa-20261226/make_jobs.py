"""Test jobs for the engine's own --jobs mode: the same token ids go to the normal and the sparse run.
make_jobs.py speed        -> jobs-speed.jsonl: code task after source code of 18K / 72K / 141K / 245K tokens, and 12 hidden facts in 200K
make_jobs.py follow DIR   -> jobs-follow.jsonl: the normal run's own answers, to compare the probabilities word by word (18K, 72K, 141K)
"""
import glob, json, os, random, re, sys
import jinja2
from tokenizers import AddedToken, Regex, Tokenizer, decoders, models, pre_tokenizers

HERE = os.path.dirname(os.path.abspath(__file__))
TOK = 'D:/Launcher/models/muse-glimmer-1.5/gsq-rco/tokenizer/'
SRC = 'D:/DualGPU/kernel/src-strata-0241/engine/src/glimmer/'
def load_tok():
    vocab = json.load(open(TOK + 'vocab.json', encoding='utf-8')); kinds = json.load(open(TOK + 'token_type.json'))
    merges = [tuple(l.split(' ')) for l in open(TOK + 'merges.txt', encoding='utf-8').read().split('\n') if l.count(' ') == 1]
    merges = [m for m in merges if m[0] in vocab and m[1] in vocab and m[0] + m[1] in vocab]
    t = Tokenizer(models.BPE(vocab=vocab, merges=merges, ignore_merges=False))
    pat = (r"[^\r\n\p{L}\p{N}]?((?=[\p{L}])([^a-z]))*((?=[\p{L}])([^A-Z]))+(?i:'s|'t|'re|'ve|'m|'ll|'d)?"
           r"|[^\r\n\p{L}\p{N}]?((?=[\p{L}])([^a-z]))+((?=[\p{L}])([^A-Z]))*(?i:'s|'t|'re|'ve|'m|'ll|'d)?"
           r"|\p{N}{1,3}| ?[^\s\p{L}\p{N}]+[\r\n/]*|\s*[\r\n]+|\s+(?!\S)|\s+")
    t.pre_tokenizer = pre_tokenizers.Sequence([pre_tokenizers.Split(Regex(pat), 'isolated'), pre_tokenizers.ByteLevel(add_prefix_space=False, use_regex=False)])
    t.decoder = decoders.ByteLevel()
    t.add_special_tokens([AddedToken(w, special=True, normalized=False) for w, i in vocab.items() if kinds[i] == 3])
    return t
tok = load_tok()
env = jinja2.Environment(trim_blocks=False, lstrip_blocks=False, extensions=['jinja2.ext.loopcontrols'])
env.globals['strftime_now'] = lambda f: '2026-12-26'
def bad(m): raise ValueError(m)
env.globals['raise_exception'] = bad
# the {% generation %} marks only matter for training
tpl = env.from_string(re.sub(r'\{%-?\s*(end)?generation\s*-?%\}', '', open(TOK + 'chat_template.jinja', encoding='utf-8').read()))

def ids_of(text, effort='low'):
    s = tpl.render(messages=[{'role': 'user', 'content': text}], add_generation_prompt=True, reasoning_effort=effort)
    return tok.encode(s, add_special_tokens=False).ids

def cut(src_ids, n):
    return tok.decode(src_ids[:n], skip_special_tokens=False)

if sys.argv[1] == 'speed':
    src = ''.join(open(SRC + f, encoding='utf-8').read() for f in ('glimmer_kernels.cuh', 'glimmer_flash_attn_tc.cuh', 'glimmer_engine.cu', 'nc_kquant_kernels.cu'))
    src_ids = tok.encode(src, add_special_tokens=False).ids
    task = '\n\nThat was the file. Now a separate task: write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests.'
    out = []
    for name, n in (('code-018k', 18000), ('code-072k', 72000), ('code-141k', 141000), ('code-245k', 245000)):
        out.append({'id': name, 'prompt_ids': ids_of('Here is a source file.\n\n' + cut(src_ids, n) + task), 'gen': 300, 'tf': 0})
    # 12 facts, spread evenly over 200K tokens of source code, asked for in mixed order
    rnd = random.Random(7)
    names = ['Avalon', 'Birch', 'Cobalt', 'Dover', 'Ember', 'Falcon', 'Garnet', 'Harbor', 'Indigo', 'Juniper', 'Krypton', 'Lotus']
    codes = {n: str(rnd.randrange(100000, 999999)) for n in names}
    order = names[:]; rnd.shuffle(order)
    step = 200000 // len(order); parts = []
    for i, n in enumerate(order):
        parts.append(tok.decode(src_ids[i * step:(i + 1) * step - step // 3], skip_special_tokens=False))
        parts.append(f'\n// Note: the access code of project {n} is {codes[n]}.\n')
        parts.append(tok.decode(src_ids[(i + 1) * step - step // 3:(i + 1) * step], skip_special_tokens=False))
    q = ('\n\nThat was the file. Hidden in its comments are the access codes of 12 projects. List them, one per line as "Name: code", in this order: '
         + ', '.join(names) + '.')
    out.append({'id': 'facts-200k', 'prompt_ids': ids_of('Here is a source file.\n\n' + ''.join(parts) + q), 'gen': 700, 'tf': 0})
    json.dump({'names': names, 'codes': codes, 'order_in_text': order}, open(HERE + '/facts.json', 'w'), indent=1)
    with open(HERE + '/jobs-speed.jsonl', 'w') as f:
        for j in out:
            print(j['id'], len(j['prompt_ids']), 'tokens')
            f.write(json.dumps(j, separators=(',', ':')) + '\n')
else:
    gen = {}
    for p in glob.glob(sys.argv[2] + '/*.gen.json'):
        g = json.loads(open(p).read()); gen[g['id']] = g['gen_ids']
    with open(HERE + '/jobs-follow.jsonl', 'w') as f:
        for line in open(HERE + '/jobs-speed.jsonl'):
            j = json.loads(line)
            if j['id'] in ('code-018k', 'code-072k', 'code-141k'):
                j.update(id='follow-' + j['id'][5:], cont_ids=gen[j['id']][:256], tf=min(256, len(gen[j['id']])), gen=0)
                f.write(json.dumps(j, separators=(',', ':')) + '\n')
                print(j['id'], j['tf'])
