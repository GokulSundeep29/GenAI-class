"""Class 3 - Technique 8: Reducing hallucinations. (Assistant v3)

Run:   python grounding.py
The assistant invented a return policy. Same question, without and with the
real policy. Watch the first one make something up.
"""
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(timeout=60, max_retries=1)
MODEL = "gpt-5.4-mini"

POLICY = Path(__file__).with_name("policy.txt").read_text(encoding="utf-8")
QUESTION = "Can I return my opened laptop after 15 days? It works fine, I just don't like it."

print("===== WITHOUT the policy =====")
r = client.responses.create(
    model=MODEL,
    instructions="You are a helpful support agent for an online electronics store.",
    input=QUESTION,
)
print(r.output_text.strip(), "\n")

print("===== WITH the policy (grounded) =====")
r = client.responses.create(
    model=MODEL,
    instructions=(
        "You are a support agent for an online electronics store.\n"
        "Answer ONLY from the policy inside <policy> tags.\n"
        "If the policy doesn't cover the question, say you'll check with the team.\n"
        "Quote the policy line your answer is based on."
    ),
    input=f"<policy>\n{POLICY}\n</policy>\n\n<question>{QUESTION}</question>",
)
print(r.output_text.strip())
