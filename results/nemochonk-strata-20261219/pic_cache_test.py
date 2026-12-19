# Picture in a tool result, then two follow-up steps: checks the answer and that later steps reuse the cache (RESUME, short prompt reading).
import base64, json, time, urllib.request, sys
URL = "http://127.0.0.1:8900/v1/chat/completions"
img = base64.b64encode(open(sys.argv[1] if len(sys.argv) > 1 else "pic_test.png", "rb").read()).decode()
tools = [{"type": "function", "function": {"name": "read_file", "description": "Read a file", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}}]
msgs = [{"role": "user", "content": "Read shapes.png and tell me what shapes and colors it shows. Be brief."},
        {"role": "assistant", "content": None, "tool_calls": [{"id": "call_1", "type": "function", "function": {"name": "read_file", "arguments": "{\"path\": \"shapes.png\"}"}}]},
        {"role": "tool", "tool_call_id": "call_1", "content": [{"type": "text", "text": "shapes.png (448x336)"}, {"type": "image_url", "image_url": {"url": "data:image/png;base64," + img}}]}]
def ask(m):
    body = json.dumps({"model": "x", "messages": m, "tools": tools, "temperature": 0, "max_tokens": 600, "reasoning_effort": "low"}).encode()
    t = time.time()
    r = json.load(urllib.request.urlopen(urllib.request.Request(URL, body, {"Content-Type": "application/json"}), timeout=1200))
    dt = time.time() - t
    c = r["choices"][0]["message"].get("content") or ""
    u = r.get("usage", {})
    print(f"{dt:6.1f} s  prompt {u.get('prompt_tokens')}  out {u.get('completion_tokens')}  -> {c.strip()[:200]!r}", flush=True)
    return c
a = ask(msgs)
msgs.append({"role": "assistant", "content": a})
msgs.append({"role": "user", "content": "Which shape is on the left?"})
a = ask(msgs)
msgs.append({"role": "assistant", "content": a})
msgs.append({"role": "user", "content": "And what color is the right one?"})
ask(msgs)
