"""One command: python run_all.py
Cleans results/ and charts/, rebuilds the AI sample from raw, runs every check, redraws the charts, and verifies the log.
Needs: Python 3.9+, pandas, numpy, matplotlib. No internet needed."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")


def step(title, script, capture=None):
    print(f"\n##### {title}", flush=True)
    p = subprocess.run([sys.executable, str(ROOT / script)], cwd=ROOT, env=ENV, capture_output=True, text=True, encoding="utf-8")
    print(p.stdout, end="")
    if p.stderr.strip():
        print(p.stderr, end="")
    if capture:
        (ROOT / capture).write_text(p.stdout, encoding="utf-8")
    if p.returncode != 0:
        print(f"FAILED: {script} (exit {p.returncode})")
        sys.exit(p.returncode)


for d in ("results", "charts"):
    shutil.rmtree(ROOT / d, ignore_errors=True)
    (ROOT / d).mkdir()

# 1. The sample the AI saw must be rebuildable from raw, byte for byte
committed = (ROOT / "ai_input" / "ai_sample.md").read_bytes()
step("1/5 rebuild the 50-row sample the naive AI was shown", "build_sample.py")
rebuilt = (ROOT / "ai_input" / "ai_sample.md").read_bytes()
print("sample identical to the one used for the AI answers:", committed == rebuilt)
if committed != rebuilt:
    sys.exit("sample changed: the recorded AI answers no longer match their input")
step("2/5 check every AI answer against the full files", "checks.py", capture="results/checks_output.txt")
step("3/5 draw charts", "charts.py")
step("4/5 verify ERROR_LOG.md numbers and raw answers", "verify_log.py")
print("\n##### 5/5 summary")
print("charts:", ", ".join(sorted(p.name for p in (ROOT / "charts").glob("*.png"))))
print("full check output saved to results/checks_output.txt; key numbers in results/results.json")
print("DONE: all steps passed")
