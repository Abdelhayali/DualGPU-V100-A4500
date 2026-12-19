# EXL3 speed on one card with ExLlamaV3: exl3_speed.py <model dir> <drafter dir | -> <context> [draft tokens] [cache bits, 0 = fp16]
# Same prompts as steptime.py (temperature 0): code / prose at reasoning effort low, reasoning at xhigh, copy. tok/s from the first token.
import sys, time, json
from pathlib import Path
import jinja2
from exllamav3 import Config, Model, Cache, Tokenizer, Generator, Job, GreedySampler, CacheLayer_quant

mp, dp, ctx = sys.argv[1], sys.argv[2], int(sys.argv[3])
nd = int(sys.argv[4]) if len(sys.argv) > 4 else 15
bits = int(sys.argv[5]) if len(sys.argv) > 5 else 0

def make_cache(model):
    if bits:
        return Cache(model, max_num_tokens=ctx, layer_type=CacheLayer_quant, k_bits=bits, v_bits=bits, max_history=nd + 1)
    return Cache(model, max_num_tokens=ctx, max_history=nd + 1)

t0 = time.time()
cfg = Config.from_directory(mp)
model = Model.from_config(cfg)
cache = make_cache(model)
model.load()
tok = Tokenizer.from_config(cfg)
dm = dc = None
if dp != "-":
    dcfg = Config.from_directory(dp)
    dm = Model.from_config(dcfg)
    dc = make_cache(dm)
    dm.load()
gen = Generator(model=model, cache=cache, tokenizer=tok, draft_model=dm, draft_cache=dc, num_draft_tokens=nd if dm else None)
print(f"loaded in {time.time() - t0:.0f} s (drafter: {'yes, ' + str(nd) + ' tokens' if dm else 'no'}, context {ctx}, cache {'q' + str(bits) if bits else 'fp16'})", flush=True)

tc = json.loads((Path(mp) / "tokenizer_config.json").read_text(encoding="utf-8"))
tpl = jinja2.Environment(loader=jinja2.BaseLoader()).from_string(__import__("re").sub(r"\{%-?\s*(end)?generation\s*-?%\}", "", (Path(mp) / "chat_template.jinja").read_text(encoding="utf-8")))
gc = json.loads((Path(mp) / "generation_config.json").read_text(encoding="utf-8"))
eos = gc.get("eos_token_id"); eos = eos if isinstance(eos, list) else [eos]

def prompt(text, effort):
    s = tpl.render(messages=[{"role": "user", "content": text}], add_generation_prompt=True, reasoning_effort=effort,
                   bos_token=tc.get("bos_token") or "", eos_token=tc.get("eos_token") or "")
    return tok.encode(s, encode_special_tokens=True, add_bos=False)

P = [("code", "Write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests.", "low", 500),
     ("prose", "Write a detailed 600-word story about a lighthouse keeper who finds a message in a bottle.", "low", 600),
     ("reason", "A list starts as [3, 8, 1, 9, 4, 7]. Apply 20 steps: on odd steps move the first element to the end, on even steps swap the first two elements. Show the list after every step, then give the final list.", "xhigh", 1500),
     ("copy", "Repeat this sentence exactly 25 times, one per line: The quick brown fox jumps over the lazy dog near the old stone bridge.", "low", 700)]
for rep in (1, 2):
    for name, text, effort, mx in P:
        ids = prompt(text, effort)
        job = Job(input_ids=ids, max_new_tokens=mx, sampler=GreedySampler(), stop_conditions=eos)
        gen.enqueue(job)
        t_first = None; n = 0; ts = time.time()
        while gen.num_remaining_jobs():
            for r in gen.iterate():
                if r.get("stage") != "streaming":
                    continue
                k = r.get("token_ids")
                c = int(k.shape[-1]) if k is not None else 0
                if c and t_first is None:
                    t_first = time.time()
                n += c
        dt = time.time() - (t_first or ts)
        if rep == 2:
            print(f"{name}: {max(n - 1, 0) / max(dt, 1e-6):.1f} tok/s ({n} tokens, prompt {ids.shape[-1]} tokens, first token after {(t_first or ts) - ts:.2f} s)", flush=True)
