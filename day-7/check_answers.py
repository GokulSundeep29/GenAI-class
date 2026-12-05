"""Class 7 - A quick check: right document, right answer, honest when it doesn't know,
and what it COSTS. (Slides: check, lab-b)

Run:   python check_answers.py

For each question we know:
  - which document should be cited (or None = not in our documents -> must say "not found")
  - a word or number the answer must contain (so we check the ANSWER, not just the source)
It also prints which sections were cited and how many input tokens each question used.
Re-run it after each Lab B chunk setting and compare the totals at the bottom.
"""
import rag_core
from rag_core import ask

# (question, document that should be cited or None, text the answer must contain or None)
CHECKS = [
    ("How long does a refund take?", "returns_and_refunds", "5"),
    ("What does error E-402 mean?", "payments_and_billing", "time"),
    ("Is accidental damage covered by the standard warranty?", "warranty_and_repairs", "not"),
    ("How long is the password reset link valid?", "account_and_security", "30"),
    ("Do you ship outside India?", "delivery_and_shipping", "India"),
    # harder: the answer needs a detail or two facts together
    ("I used a Rs 500 coupon on two items of equal price and returned one. "
     "How much less will my refund be?", "returns_and_refunds", "250"),
    ("Can I return earbuds I opened 5 days ago if they work fine?", "returns_and_refunds", "no"),
    ("If I delete my account, what happens to my gift card balance?", "account_and_security", "lost"),
    ("Do you have a physical store in Chennai?", None, None),
]


def main():
    passed, total_tokens = 0, 0
    for question, expected_doc, must_contain in CHECKS:
        answer, hits = ask(question)
        tokens = rag_core.last_usage.input_tokens if rag_core.last_usage else 0
        total_tokens += tokens
        cited_docs = {s.split("#")[0] for s in answer.sources}
        sections = [next(h["section"] for h in hits if h["id"] == s) for s in answer.sources]

        if expected_doc is None:
            ok = not answer.found
            why = "said not found" if ok else "answered anyway (made something up?)"
        else:
            right_doc = answer.found and expected_doc in cited_docs
            right_answer = must_contain.lower() in answer.answer.lower()
            ok = right_doc and right_answer
            why = ("" if right_doc else "WRONG SOURCE ") + ("" if right_answer else f"ANSWER MISSING '{must_contain}' ")
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {question[:55]:<55} {tokens:>5} tokens  {why}")
        print(f"      cited: {', '.join(sections) or '-'}")
        if not ok and expected_doc:
            print(f"      answer: {answer.answer}")

    print(f"\n{passed}/{len(CHECKS)} passed")
    print(f"Input tokens: {total_tokens} in total, {total_tokens // len(CHECKS)} per question on average")


if __name__ == "__main__":
    main()
