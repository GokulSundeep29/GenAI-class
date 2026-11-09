"""Class 3 - Technique 9: Prompt chaining. (Assistant v4)

Run:   python chain.py
The whole support assistant, as 3 small steps instead of one big prompt:
  Step 1: classify the email (JSON)            <- technique 6
  Step 2: check it against the return policy   <- technique 8
  Step 3: write the reply (5-part prompt)      <- technique 2
Every step is printed, so you can see exactly where an error creeps in.
"""
import json
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(timeout=60, max_retries=1)
MODEL = "gpt-5.4-mini"

POLICY = Path(__file__).with_name("policy.txt").read_text(encoding="utf-8")

EMAIL = """Hi, I bought headphones from you 4 days ago. I opened them and the
left side doesn't work at all. I want my money back, this is really
disappointing. I also noticed the delivery was 6 days late. - Kavya"""


def ask(instructions, text):
    r = client.responses.create(model=MODEL, instructions=instructions, input=text)
    return r.output_text.strip()


# Step 1: classify
step1 = ask(
    "You are a support ticket router for an online electronics store. "
    "Classify the email in <email> tags. Return ONLY JSON: "
    '{"category": "billing|technical|account|other", '
    '"priority": "low|medium|high", "request": "what the customer wants, in one sentence"}. '
    "No explanation, no markdown.",
    f"<email>{EMAIL}</email>",
)
print("=== STEP 1: classify ===\n" + step1 + "\n")
ticket = json.loads(step1)

# Step 2: check the policy
step2 = ask(
    "You check customer requests against the store policy in <policy> tags. "
    "For the request in <request> tags, decide what the customer is entitled to. "
    "Answer only from the policy, and quote the policy lines you used. "
    "If the policy doesn't cover it, say so.",
    f"<policy>\n{POLICY}\n</policy>\n<request>{ticket['request']}</request>\n"
    f"<email>{EMAIL}</email>",
)
print("=== STEP 2: policy check ===\n" + step2 + "\n")

# Step 3: write the reply
step3 = ask(
    "You are a support agent for an online electronics store. "            # Role
    "Write a reply to the customer's email.\n"                              # Task
    "Use the policy decision in <decision> tags; don't promise anything it doesn't allow. "  # Rules
    "Apologise once. Under 120 words.\n"
    "Format: a subject line, then the email body, signed 'Support Team'.",  # Format
    f"<email>{EMAIL}</email>\n<decision>{step2}</decision>",               # Context
)
print("=== STEP 3: reply ===\n" + step3)
