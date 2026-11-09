"""Class 3 - Lab 2: Ticket triage. Prove a prompt is better with a score.

Run:   python triage.py prompts/v1.txt
       python triage.py prompts/v2.txt   (after you write it)

Each prompt version is a separate file in prompts/. Never overwrite one:
save the next version as a new file, so you can compare scores.
"""
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(timeout=60, max_retries=1)

MODEL = "gpt-5.4-mini"
CATEGORIES = {"billing", "technical", "account", "other"}

# The test set: 12 tickets with the correct answer.
# Tickets 5, 6 and 11 are deliberately tricky.
TICKETS = [
    ("I was charged twice for my subscription this month.", "billing"),
    ("The app crashes every time I open the camera feature.", "technical"),
    ("How do I change the email address on my profile?", "account"),
    ("Do you have any job openings for designers?", "other"),
    ("My payment failed but the money was still deducted from my bank.", "billing"),
    ("I can't log in. It says my password is wrong even after I reset it.", "account"),
    ("Can I get a refund for the annual plan I bought yesterday?", "billing"),
    ("The website has been very slow since yesterday's update.", "technical"),
    ("Please delete my account and all my data.", "account"),
    ("Your delivery person was rude to me at the door.", "other"),
    ("I upgraded to Pro but I still can't use the Pro features.", "billing"),
    ("Great app, keep up the good work!", "other"),
]


def main():
    prompt_file = sys.argv[1] if len(sys.argv) > 1 else "prompts/v1.txt"
    system = Path(prompt_file).read_text(encoding="utf-8")
    print(f"Testing {prompt_file} on {len(TICKETS)} tickets with {MODEL}\n")

    correct = 0
    for i, (text, expected) in enumerate(TICKETS, 1):
        r = client.responses.create(
            model=MODEL,
            instructions=system,
            input=f"<ticket>\n{text}\n</ticket>",
        )
        got = r.output_text.strip().lower().rstrip(".")
        ok = got == expected
        correct += ok
        shown = got if len(got) <= 40 else got[:37] + "..."
        print(f"{'PASS' if ok else 'FAIL'}  #{i:<2}  expected: {expected:<10} got: {shown!r}")

    pct = correct / len(TICKETS)
    print(f"\nScore for {prompt_file}: {correct}/{len(TICKETS)} ({pct:.0%})")


if __name__ == "__main__":
    main()
