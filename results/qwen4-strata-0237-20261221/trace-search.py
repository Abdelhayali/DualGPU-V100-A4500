"""Trace the search questions step by step on the loaded engine (temp 0, same loop as the test): reasoning + calls + results. argv: port label"""
import sys, json; sys.path.insert(0, 'D:/DualGPU/tools/eval')
import run_eval as R, tasks_hard as H, run_eval_hard as E
port, label = int(sys.argv[1]), sys.argv[2]; out = []
for q, groups, _, _ in H.SEARCH:
    if not any(k in q for k in ('Zentrolite', 'Tour de Volta, and', 'directeur')): continue
    msgs = [{"role": "system", "content": "You have tools: web_search and calculator. The facts asked about are not in your training data - search for them. You may search several times."}, {"role": "user", "content": q}]
    steps, final = [], ""
    for step in range(6):
        msg, sp = R.chat(port, msgs, 600, tools=[H.SEARCH_TOOL, H.CALC_TOOL]); calls = R.tool_calls(msg)
        st = {"reasoning": msg.get("reasoning_content") or "", "content": msg.get("content") or "", "calls": [[n, a] for n, a in calls], "finish": sp.get("finish"), "tokens": sp.get("gen_tokens")}
        if not calls: final = R.text_of(msg); steps.append(st); break
        msgs.append({"role": "assistant", "content": msg.get("content") or "", "tool_calls": [{"id": f"s{step}_{i}", "type": "function", "function": {"name": n, "arguments": json.dumps(a)}} for i, (n, a) in enumerate(calls)]})
        res = []
        for i, (n, a) in enumerate(calls):
            a = a if isinstance(a, dict) else {}
            r = E.web(a.get("query", "")) if n == "web_search" else E.calc(a.get("expression", ""))
            res.append(r); msgs.append({"role": "tool", "tool_call_id": f"s{step}_{i}", "content": r})
        st["results"] = res; steps.append(st)
    ok = bool(final) and all(R.words_match(final.replace("$", ""), g) for g in groups)
    out.append({"q": q, "ok": ok, "final": final, "steps": steps}); print(label, 'RIGHT' if ok else 'WRONG', len(steps), 'steps', q[:50], '|', final[:80].replace('\n', ' '), flush=True)
json.dump(out, open(f'D:/DualGPU/results/qwen4-strata-0237-20261221/trace-{label}.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
