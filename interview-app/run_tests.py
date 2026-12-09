"""Run every interview app test (test_*.py) one after another.

Usage:  python interview-app/run_tests.py [name ...]
        (names like "switch" or "test_switch.py" run only those tests)
Exits 1 if any test fails or crashes, so a deploy can depend on it.
See testenv.py for the environment variables (APP_HTML, BANK_JSON, TEST_OUT, CHROME).
"""
import subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
want = [a.removeprefix("test_").removesuffix(".py") for a in sys.argv[1:]]
tests = [t for t in sorted(HERE.glob("test_*.py"))
         if not want or t.stem.removeprefix("test_") in want]
if not tests:
    sys.exit("No matching tests.")

sys.path.insert(0, str(HERE))
from testenv import APP, BANK  # noqa: E402  (also checks that a bank exists)
print(f"App:  {APP}\nBank: {BANK}\n")

bad = []
for t in tests:
    start = time.time()
    r = subprocess.run([sys.executable, str(t)], capture_output=True, text=True, timeout=900)
    out = r.stdout + r.stderr
    lines = out.splitlines()
    passed = sum(l.startswith("PASS") for l in lines)
    failed = [l for l in lines if l.startswith(("FAIL ", "CRASH"))]
    ok = r.returncode == 0 and not failed
    print(f"{'ok  ' if ok else 'FAIL'} {t.name}: {passed} passed, {len(failed)} failed ({time.time() - start:.0f} s)")
    for l in failed:
        print("     " + l)
    if r.returncode != 0 and not failed:
        print("     " + "\n     ".join(lines[-8:]))
    if not ok:
        bad.append(t.name)

print("\nAll tests passed." if not bad else f"\nFailed: {', '.join(bad)}")
sys.exit(1 if bad else 0)
