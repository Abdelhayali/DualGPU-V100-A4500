"""Eight tasks as token ids with the chat template (reasoning medium), for the engine's `gen` mode."""
import json, jinja2
from tokenizers import AddedToken, Regex, Tokenizer, decoders, models, pre_tokenizers
T = 'D:/DualGPU/models/nemochonk-strata/serve-tokenizer/'
def load_tok():
    vocab = json.load(open(T + 'vocab.json', encoding='utf-8')); kinds = json.load(open(T + 'token_type.json'))
    if isinstance(vocab, list): vocab = {w: i for i, w in enumerate(vocab)}
    merges = [tuple(l.split(' ')) for l in open(T + 'merges.txt', encoding='utf-8').read().split('\n') if l.count(' ') == 1]
    merges = [m for m in merges if m[0] in vocab and m[1] in vocab and m[0] + m[1] in vocab]
    t = Tokenizer(models.BPE(vocab=vocab, merges=merges))
    pat = r"[^\r\n\p{L}\p{N}]?\p{L}+|\p{N}| ?[^\s\p{L}\p{N}]+[\r\n/]*|\s*[\r\n]+|\s+(?!\S)|\s+"
    t.pre_tokenizer = pre_tokenizers.Sequence([pre_tokenizers.Split(Regex(pat), 'isolated'), pre_tokenizers.ByteLevel(add_prefix_space=False, use_regex=False)])
    t.decoder = decoders.ByteLevel()
    t.add_special_tokens([AddedToken(w, special=True, normalized=False) for w, i in vocab.items() if kinds[i] == 3])
    return t
tok = load_tok()
env = jinja2.Environment(trim_blocks=True, lstrip_blocks=True, extensions=['jinja2.ext.loopcontrols'])
def stop(m): raise ValueError(m)
env.globals['raise_exception'] = stop; env.globals['strftime_now'] = lambda f: '2026-12-26'
tpl = env.from_string(open(T + 'chat_template.jinja', encoding='utf-8').read())
src = open('D:/DualGPU/results/muse-kvqsa-20261226/tasks_live.py', encoding='utf-8').read()
ns = {}; exec(src[src.index('TASKS=['):src.index('print(f"{n}: running')], ns)
out = []
for name, task in ns['TASKS']:
    s = tpl.render(messages=[{'role': 'user', 'content': task[0].upper() + task[1:]}], add_generation_prompt=True, bos_token='<s>', eos_token='</s>', reasoning_effort='medium')
    out.append({'id': name, 'ids': tok.encode(s, add_special_tokens=False).ids})
print(repr(s)); print([(o['id'], len(o['ids']), o['ids'][:3]) for o in out]); json.dump(out, open('prompts.json', 'w'))
