"""Class 4 - Part B: Reliability. (Slides: what-breaks, retries, fallbacks, caching, logging)

Run:   python reliable.py
       python reliable.py "I was charged twice this month"

Assistant v5 = Class 3's assistant + Structured Outputs + this file:
  1. timeout on every call
  2. retries with backoff + jitter, ONLY for errors that may work next time
  3. fallback to a backup model, then a safe default ("send to a human")
  4. a cache, so repeated questions cost nothing
  5. one log line per call in calls.csv: time, model, tries, secs, tokens, cost, result

break_it.py tests all of this by breaking it on purpose (Lab B).
"""
import csv
import hashlib
import random
import sys
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from openai import (APIConnectionError, APITimeoutError, InternalServerError,
                    OpenAI, RateLimitError)

from tickets import SYSTEM
from triage_model import TicketTriage

load_dotenv()
# max_retries=0: OUR loop is the only retry logic. Otherwise the library's
# retries multiply with ours (3 x 3 = 9 calls).
client = OpenAI(max_retries=0)

MODELS = ["gpt-5.4-mini", "gpt-4.1-mini"]          # main model, then backup

# Errors that may work next time. 401 / 400 / 404 are NOT here: they fail fast.
RETRYABLE = (APITimeoutError, APIConnectionError, RateLimitError, InternalServerError)

# USD per 1 million tokens: (input, output).
# PLACEHOLDER VALUES - update from OpenAI's pricing page before class.
PRICES = {
    "gpt-5.4-mini": (0.75, 4.50),
    "gpt-4.1-mini": (0.40, 1.60),
}

LOG_FILE = Path(__file__).with_name("calls.csv")
LOG_COLUMNS = ["time", "model", "tries", "secs", "in_tok", "out_tok", "cost_usd", "result"]

cache: dict[str, TicketTriage] = {}                # in production: Redis or a database
last_source = ""                                   # which model answered the last call, or "human"


# ---------- logging ----------
def log(msg: str):
    print(f"    [{datetime.now():%H:%M:%S}] {msg}")


def log_call(model, tries, secs, in_tok, out_tok, result):
    price_in, price_out = PRICES.get(model, (0, 0))
    cost = in_tok / 1e6 * price_in + out_tok / 1e6 * price_out
    row = [f"{datetime.now():%H:%M:%S}", model, tries, f"{secs:.1f}",
           in_tok, out_tok, f"{cost:.5f}", result]
    new = not LOG_FILE.exists()
    with LOG_FILE.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(LOG_COLUMNS)
        w.writerow(row)


# ---------- 1 + 2: timeout and retries with backoff ----------
def call_with_retries(model, attempts=3, timeout=20, **kw):
    """Returns (response, tries). Raises the last error if every attempt fails."""
    for i in range(attempts):
        try:
            r = client.responses.parse(model=model, timeout=timeout, **kw)
            return r, i + 1
        except RETRYABLE as e:
            if i == attempts - 1:
                raise
            wait = 2 ** i + random.random()          # 1s, 2s, 4s ... + jitter
            log(f"retry {i + 1}: {type(e).__name__}, waiting {wait:.1f}s")
            time.sleep(wait)
    # 401 / 400 / 404 are not caught above: they go straight up (fail fast)


# ---------- 3: fallbacks ----------
def human_default(ticket: str) -> TicketTriage:
    return TicketTriage(category="other", priority="medium",
                        summary=ticket[:80], needs_human=True)


def reliable_triage(ticket: str, models=None, timeout=20, attempts=3) -> TicketTriage:
    """timeout can be one number, or a dict {model: seconds} (break_it.py uses that)."""
    global last_source
    models = models or MODELS
    for model in models:
        t_out = timeout.get(model, 20) if isinstance(timeout, dict) else timeout
        start = time.time()
        try:
            r, tries = call_with_retries(
                model, attempts=attempts, timeout=t_out,
                instructions=SYSTEM,
                input=f"<ticket>\n{ticket}\n</ticket>",
                text_format=TicketTriage,
            )
        except RETRYABLE as e:
            log(f"{model} failed after {attempts} tries ({type(e).__name__}) -> next model")
            continue
        result = r.output_parsed
        secs = time.time() - start
        in_tok, out_tok = r.usage.input_tokens, r.usage.output_tokens
        if result is None:                           # refused or cut off
            log_call(model, tries, secs, in_tok, out_tok, "NO ANSWER")
            log(f"{model} gave no answer -> next model")
            continue
        note = " (fallback)" if model != models[0] else ""
        note += f" ({tries - 1} retries)" if tries > 1 else ""
        log_call(model, tries, secs, in_tok, out_tok, f"{result.category}/{result.priority}{note}")
        last_source = model
        return result

    log("all models failed -> send to a human")
    log_call("-", "-", 0, 0, 0, "HUMAN (all models failed)")
    last_source = "human"
    return human_default(ticket)


# ---------- 4: cache ----------
def cached_triage(ticket: str, **kw) -> TicketTriage:
    # Model + system prompt are in the key: change the prompt and old answers don't come back.
    key = hashlib.sha256((MODELS[0] + SYSTEM + ticket).encode()).hexdigest()
    if key in cache:
        log("cache hit")
        log_call("cache", "-", 0, 0, 0, f"{cache[key].category}/{cache[key].priority}")
        return cache[key]
    result = reliable_triage(ticket, **kw)
    if last_source != "human":                       # don't cache the failure default
        cache[key] = result
    return result


def main():
    ticket = " ".join(sys.argv[1:]) or "I was charged twice for my subscription this month."
    print(f"Ticket: {ticket}\n")
    t = cached_triage(ticket)
    print(f"\n{t.model_dump_json(indent=2)}")
    print("\nSame ticket again:")
    cached_triage(ticket)
    print(f"\nLog written to {LOG_FILE.name}")


if __name__ == "__main__":
    main()
