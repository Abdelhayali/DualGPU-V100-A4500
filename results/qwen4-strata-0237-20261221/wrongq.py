"""The questions S4 missed, 3 times each, on the loaded engine, same loop and conditions as the test. argv: port label"""
import sys, json; sys.path.insert(0, 'D:/DualGPU/tools/eval')
import run_eval as R, tasks_hard as H, run_eval_hard as E
port, label = int(sys.argv[1]), sys.argv[2]; out = []
SYS = "You have tools: web_search and calculator. The facts asked about are not in your training data - search for them. You may search several times."
for rep in range(3):
    m, sp = R.chat(port, [{"role": "user", "content": "Describe a cat in exactly 25 words. Do not use any commas."}], 512)
    t = R.text_of(m); ok = len(t.split()) == 25 and ',' not in t
    out.append(dict(q='cat', rep=rep, ok=ok, reply=t)); print(label, 'cat', rep + 1, 'RIGHT' if ok else 'WRONG', f"{sp['gen_tps']:.0f} tok/s |", len(t.split()), 'words', t.count(','), 'commas', flush=True)
    for key in ('Tour de Volta, and', 'Zentrolite', 'directeur'):
        q, groups = next((x[0], x[1]) for x in H.SEARCH if key in x[0])
        msgs = [{"role": "system", "content": SYS}, {"role": "user", "content": q}]; final = ''
        for step in range(6):
            m, sp = R.chat(port, msgs, 600, tools=[H.SEARCH_TOOL, H.CALC_TOOL]); calls = R.tool_calls(m)
            if not calls: final = R.text_of(m); break
            msgs.append({"role": "assistant", "content": m.get("content") or "", "tool_calls": [{"id": f"s{step}_{i}", "type": "function", "function": {"name": n, "arguments": json.dumps(a)}} for i, (n, a) in enumerate(calls)]})
            for i, (n, a) in enumerate(calls):
                a = a if isinstance(a, dict) else {}
                msgs.append({"role": "tool", "tool_call_id": f"s{step}_{i}", "content": E.web(a.get("query", "")) if n == "web_search" else E.calc(a.get("expression", ""))})
        ok = bool(final) and all(R.words_match(final.replace("$", ""), g) for g in groups)
        out.append(dict(q=key, rep=rep, ok=ok, reply=final)); print(label, key[:14], rep + 1, 'RIGHT' if ok else 'WRONG', f"{sp['gen_tps']:.0f} tok/s |", final[:110].replace('\n', ' ') or '(no answer)', flush=True)
json.dump(out, open(f'D:/DualGPU/results/qwen4-strata-0237-20261221/wrongq-{label}.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
