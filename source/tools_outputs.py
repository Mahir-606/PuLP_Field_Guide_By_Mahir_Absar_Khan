"""Print outputs of all code blocks of a chapter (from the cache) for review."""
import json, sys, re, hashlib
from pathlib import Path
sys.path.insert(0, '.')
import build
f = sys.argv[1]
src = (build.CONTENT / f).read_text()
cur = None
for m in re.finditer(r"^@example\s+(\S+)|^```(pulp|pulp-noout)\n(.*?)^```", src, re.S | re.M):
    if m.group(1):
        cur = m.group(1); continue
    body = m.group(3)
    lines = []
    for raw in body.split("\n"):
        mm = build.ANN_RE.match(raw)
        if mm and not raw.lstrip().startswith("#>"):
            lines.append(mm.group(1).rstrip())
        elif raw.lstrip().startswith("#>"):
            pass
        else:
            lines.append(raw.rstrip())
    while lines and not lines[-1].strip(): lines.pop()
    code = "\n".join(lines) + "\n"
    h = hashlib.sha1(code.encode()).hexdigest()[:16]
    cf = build.CACHE / f"{h}.json"
    out = json.loads(cf.read_text())["out"] if cf.exists() else "<<not run>>"
    print(f"===== {cur} ({m.group(2)})\n{out}")
