"""Class 3 - Technique 7: Step-by-step reasoning. (Assistant v3)

Run:   python reasoning.py
The assistant got a refund amount wrong. Same question, three ways.
Compare the answer, the time and the tokens.

Correct answer: the order cost Rs 4,500 - Rs 500 = Rs 4,000, so each
headphone cost Rs 4,000 / 3 = Rs 1,333.33. Refund Rs 1,333.33.
"""
import time

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(timeout=120, max_retries=1)

q = ("3 headphones at ₹1,500 each, ₹500 coupon on the order, shared equally. "
     "Customer returns 1. How much do we refund?")


def run(label, **kwargs):
    start = time.time()
    r = client.responses.create(input=q, **kwargs)
    seconds = time.time() - start

    details = getattr(r.usage, "output_tokens_details", None)
    thinking = getattr(details, "reasoning_tokens", 0) or 0

    print(f"===== {label} =====")
    print(r.output_text.strip())
    print(f"[{seconds:.1f}s | output tokens: {r.usage.output_tokens} "
          f"(of which hidden thinking: {thinking})]\n")


# 1. Quick answer, no thinking
run("1. Quick answer",
    model="gpt-4.1-mini",
    instructions="Give only the final amount.")

# 2. Ask it to think step by step
run("2. Step by step",
    model="gpt-4.1-mini",
    instructions="Work through it step by step, then "
                 "give the final answer on the last line.")

# 3. Reasoning model: thinks internally first
#    If your model rejects "high", try "medium" or "low".
run("3. Reasoning model",
    model="gpt-5.4-mini",
    reasoning={"effort": "high"})

# Industry tip: for money, the safest option is often to let CODE do the maths
# and let the LLM only explain the result to the customer.
total_paid = 3 * 1500 - 500
refund = total_paid / 3
print(f"Code says: refund = Rs {refund:,.2f}")
