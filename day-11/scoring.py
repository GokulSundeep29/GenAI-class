"""Class 11: one way to score every model on the same test set, so the numbers are comparable."""
import json
import re

from test_set import TEST_SET

CATEGORIES = {"billing", "technical", "account", "other"}
PRIORITIES = {"low", "medium", "high"}


def parse_label(text: str) -> dict | None:
    """Find the JSON in a model's reply. Small models add extra words, or <think> blocks."""
    text = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S)
    m = re.search(r"\{.*?\}", text, flags=re.S)
    if not m:
        return None
    try:
        d = json.loads(m.group(0))
    except json.JSONDecodeError:
        return None
    if d.get("category") not in CATEGORIES or d.get("priority") not in PRIORITIES:
        return None
    return d


def score(predict, name: str, show_misses: bool = True) -> dict:
    """predict(ticket) -> raw text. Prints and returns category accuracy, both-right accuracy, valid JSON rate."""
    valid = cat_ok = both_ok = 0
    misses = []
    for ticket, cat, pri in TEST_SET:
        label = parse_label(predict(ticket))
        if label is None:
            misses.append((ticket, "invalid JSON"))
            continue
        valid += 1
        cat_ok += label["category"] == cat
        both_ok += label["category"] == cat and label["priority"] == pri
        if label["category"] != cat or label["priority"] != pri:
            misses.append((ticket, f"got {label['category']}/{label['priority']}, expected {cat}/{pri}"))
    n = len(TEST_SET)
    print(f"{name:<34} valid JSON {valid:>2}/{n}   category {cat_ok:>2}/{n}   category+priority {both_ok:>2}/{n}")
    if show_misses:
        for t, why in misses[:6]:
            print(f"      miss: {t[:60]!r} -> {why}")
    return {"valid": valid, "category": cat_ok, "both": both_ok}
