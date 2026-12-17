"""Make a variant config: python -I mkcfg.py base.json out.json [novis] [spec=N] [conf=X] [arg:--flag=value ...]"""
import json, sys
c = json.load(open(sys.argv[1], encoding="utf-8")); a = c["args"]
def setarg(f, v):
    if f in a: a[a.index(f) + 1] = v
    else: a.extend([f, v])
for o in sys.argv[3:]:
    if o == "novis":
        c.pop("vision", None)
        if "--vision" in a: a.remove("--vision")
    elif o.startswith("spec="):
        setarg("--spec", o[5:]); c["user_args"] = ["--draft-conf", a[a.index("--draft-conf") + 1], "--spec", o[5:]]
    elif o.startswith("conf="):
        setarg("--draft-conf", o[5:]); c["user_args"] = ["--draft-conf", o[5:], "--spec", a[a.index("--spec") + 1]]
    elif o.startswith("drop:"):
        if o[5:] in a: a.remove(o[5:])
    elif o.startswith("arg:"):
        f, v = o[4:].split("=", 1); setarg(f, v)
json.dump(c, open(sys.argv[2], "w", encoding="utf-8"), indent=1)
