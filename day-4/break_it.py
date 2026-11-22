"""Class 4 - Lab B: Break it on purpose, then watch it survive. (Slide: lab-b)

Run:   python break_it.py

Four tests, PASS/FAIL like triage.py in Class 3:
  1. Wrong model name  -> should fail fast, no retries
  2. 0.01s timeout     -> should retry 3 times, then fall back to the backup model
  3. Everything down   -> should end in "send to a human"
  4. Same ticket twice -> second call should be a cache hit

Then open calls.csv: what would 10,000 tickets a month cost?
After that, change one thing in reliable.py (attempts=5, another fallback model...)
and run this again.
"""
import time

from openai import BadRequestError, NotFoundError

import reliable
from reliable import MODELS, cached_triage, reliable_triage

TICKET = "My payment failed but the money was still deducted from my bank."
results = []


def report(name, ok, detail):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}\n      {detail}\n")


# ---------- Test 1: wrong model name ----------
print("Test 1: wrong model name")
start = time.time()
try:
    reliable_triage(TICKET, models=["gpt-does-not-exist"])
    report("wrong model", False, "no error raised - it should have failed")
except (NotFoundError, BadRequestError) as e:
    secs = time.time() - start
    report("wrong model fails fast", secs < 5,
           f"{type(e).__name__} after {secs:.1f}s (no retries: retrying can't fix a typo)")

# ---------- Test 2: main model times out ----------
print("Test 2: main model gets a 0.01s timeout, backup is normal")
t = reliable_triage(TICKET, timeout={MODELS[0]: 0.01, MODELS[1]: 20})
report("timeout -> retries -> fallback", reliable.last_source == MODELS[1],
       f"answered by {reliable.last_source}: {t.category}/{t.priority}")

# ---------- Test 3: everything is down ----------
print("Test 3: every model gets a 0.01s timeout")
t = reliable_triage(TICKET, timeout=0.01, attempts=2)
report("all down -> human", reliable.last_source == "human" and t.needs_human,
       f"answered by {reliable.last_source}: category={t.category}, needs_human={t.needs_human}")

# ---------- Test 4: cache ----------
print("Test 4: same ticket twice")
reliable.cache.clear()
start = time.time(); cached_triage(TICKET); first = time.time() - start
start = time.time(); cached_triage(TICKET); second = time.time() - start
report("second call is a cache hit", second < 0.1,
       f"first call {first:.2f}s, second call {second:.3f}s")

print(f"Passed {sum(results)}/{len(results)} tests. Now open calls.csv.")
