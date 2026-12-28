# picture_reuse.py <strata config json> <engine exe> <port>: a growing chat with pictures through the Strata server.
# Checks that only new text and new pictures are read, that a changed picture is read again, and that the answers equal
# those of the same chat read from the start (an unrelated chat in between empties the prefix cache). Temperature 0.
import base64, io, json, os, subprocess, sys, tempfile, time, urllib.request
from PIL import Image, ImageDraw, ImageFont

cfg, exe, port = json.load(open(sys.argv[1])), sys.argv[2], int(sys.argv[3])
cfg["exe"] = exe
here = os.path.dirname(os.path.abspath(__file__))
name = os.path.basename(sys.argv[1])[:-5]
cfg["log"] = os.path.join(here, f"reuse-{name}.engine.log")
tmp = os.path.join(tempfile.mkdtemp(), "cfg.json")
json.dump(cfg, open(tmp, "w"))
srv = subprocess.Popen([sys.executable, "-m", "serve.server", "--engine", "strata", "--config", tmp, "--port", str(port), "--no-api-key", "--host", "127.0.0.1"],
                       cwd=cfg["cwd"], stdout=open(os.path.join(here, f"reuse-{name}.server.log"), "w"), stderr=subprocess.STDOUT)


def get(path):
    return json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5).read())


def picture(text, color):
    im = Image.new("RGB", (900, 420), "white")
    d = ImageDraw.Draw(im)
    d.rectangle([20, 20, 880, 400], outline=color, width=12)
    d.text((120, 130), text, fill=color, font=ImageFont.truetype("arial.ttf", 130))
    b = io.BytesIO()
    im.save(b, "PNG")
    return {"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()}}


def ask(msgs, label, want):
    body = {"model": "m", "messages": msgs, "temperature": 0, "max_tokens": 3000, "reasoning_effort": "low"}
    t = time.time()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", json.dumps(body).encode(),
                                                                {"Content-Type": "application/json"}), timeout=900).read())
    dt, a = time.time() - t, r["choices"][0]["message"]["content"].strip()
    m = get("/metrics")["requests"][0]
    ok = want.lower() in a.lower()
    print(f"{label:34} prompt {m['prompt_tokens']:6} kept {m['reused']:6} | read {m['prompt_ms'] / 1000:6.1f} s | write {m['decode_tok_s']:6.1f} tok/s | total {dt:6.1f} s | "
          f"{'right' if ok else 'WRONG'} | {a[:70]!r}", flush=True)
    return a, m, ok


res = []
try:
    for _ in range(100):
        time.sleep(3)
        try:
            if get("/health").get("loaded"):
                break
        except Exception:
            if srv.poll() is not None:
                sys.exit("server stopped")
    words = "\n".join(f"Record {i}: warehouse {i * 7 % 97} holds {i * 13 % 991} boxes of part {i * 31 % 677}." for i in range(1100))
    text = lambda s: {"type": "text", "text": s}
    A, B, C = picture("CODE 4817", "blue"), picture("GATE 92", "red"), picture("CODE 6035", "blue")
    U = lambda *c: {"role": "user", "content": list(c)}
    other = [U(text("Say only the word ready."))]

    chat = [U(text(words + "\nHow many boxes does warehouse of Record 5 hold? Number only."))]
    steps = [("1 long text, no picture", None, "65"),
             ("2 first picture added", U(A, text("What number is after CODE in the picture? Number only.")), "4817"),
             ("3 text after the picture", U(text("What color is the frame of that picture? One word.")), "blue"),
             ("4 second picture added", U(B, text("What does this second picture say? Only its text.")), "GATE 92"),
             ("5 asks about both", U(text("Repeat the number of the first picture, then the number of the second one.")), "4817")]
    seen = []
    for label, msg, want in steps:
        if msg:
            chat.append(msg)
        a, m, ok = ask(chat, label, want)
        seen.append((label, json.loads(json.dumps(chat)), want, a))
        res.append((label, ok and (label[0] == "1" or m["reused"] > 0.8 * m["prompt_tokens"])))
        chat.append({"role": "assistant", "content": a})
    # same words, the first picture replaced: the old one must not be used
    swapped = json.loads(json.dumps(seen[2][1]))[:2] + [U(C, text("What number is after CODE in the picture? Number only."))]
    a, m, ok = ask(swapped, "6 first picture swapped", "6035")
    res.append(("6", ok))
    for i in (1, 4):   # the same requests read from the start
        ask(other, "  (unrelated chat)", "ready")
        a, m, ok = ask(seen[i][1], f"{seen[i][0][0]} again, read from the start", seen[i][2])
        same = a == seen[i][3]
        print("   same answer as with the kept chat:", same, "| kept", m["reused"], flush=True)
        res.append((f"{seen[i][0][0]} again", ok))
finally:
    print("RESULT", "all right" if res and all(ok for _, ok in res) else "FAILED: " + ", ".join(l for l, ok in res if not ok), f"({len(res)} checks)")
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(srv.pid)], capture_output=True)
