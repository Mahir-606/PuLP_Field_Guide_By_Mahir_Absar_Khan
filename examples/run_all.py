"""Run every example in this folder and report which ones pass.

Usage:  python run_all.py            (all examples)
        python run_all.py 01_easy    (one folder)
Reference-only files (old PuLP syntax, templates) are skipped automatically.
"""
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
folders = sys.argv[1:] or sorted(p.name for p in HERE.iterdir() if p.is_dir() and p.name[:2].isdigit())
passed, failed, skipped = [], [], []
for folder in folders:
    for f in sorted((HERE / folder).glob("*.py")):
        head = f.read_text().split('"""')[1] if '"""' in f.read_text() else ""
        if "NOTE:" in head:
            skipped.append(f.name)
            continue
        t0 = time.time()
        r = subprocess.run([sys.executable, f.name], cwd=f.parent, capture_output=True, text=True, timeout=900)
        dt = time.time() - t0
        (passed if r.returncode == 0 else failed).append(f.name)
        mark = "ok  " if r.returncode == 0 else "FAIL"
        print(f"{mark} {dt:6.1f}s  {folder}/{f.name}")
        if r.returncode:
            print("      " + r.stderr.strip().splitlines()[-1])
print(f"\n{len(passed)} passed, {len(failed)} failed, {len(skipped)} reference-only files skipped")
sys.exit(1 if failed else 0)
