"""Class 11 - Part C: build the training data for fine-tuning. (Slides: training-data, distill)

Run:   python build_dataset.py                 # templates + our labelling rules (no API calls)
       python build_dataset.py --teacher       # let gpt-5.4-mini label them instead (distillation)

Writes data/train.jsonl and data/val.jsonl in the chat format both OpenAI and open-model
fine-tuning use: one example per line, {"messages": [system, user, assistant]}.

Labelling rules (the same as Class 4):
  high   = money lost or charged wrongly, can't use the product or account at all, security, data deletion
  medium = something broken or slow, refund or cancellation requests, complaints
  low    = questions, how-tos, feedback
"""
import json
import random
import sys
from pathlib import Path

# The SHORT prompt the fine-tuned model is trained with. No long rules: they live in the weights.
SYSTEM = ('Classify the support ticket. Reply with JSON only: '
          '{"category": "billing|technical|account|other", "priority": "low|medium|high"}')

SLOTS = {
    "product": ["phone", "laptop", "earbuds", "TV", "washing machine", "smartwatch", "AC", "charger"],
    "amount": ["499", "1,299", "2,450", "3,999", "18,999", "54,990"],
    "days": ["3", "5", "7", "10", "12"],
    "code": ["PX-17", "PX-23", "BT-07", "CH-05", "W-11", "AC-07"],
    "order": ["ORD-88213", "ORD-90111", "ORD-55012", "ORD-61911", "ORD-70833"],
    "pay": ["UPI", "card", "net banking", "gift card"],
}

TEMPLATES = {   # (category, priority): templates
    ("billing", "high"): [
        "I was charged twice for {order}, please refund the extra Rs {amount}.",
        "Payment failed on {pay} but Rs {amount} was deducted from my account.",
        "You billed me Rs {amount} for an order I cancelled!",
        "Money got debited via {pay}, order still shows unpaid. {order}",
        "I bought the Pro plan but none of the Pro features unlocked.",
        "double charge on my card for the {product}, fix this now",
    ],
    ("billing", "medium"): [
        "Can I get a refund for the {product} I returned {days} days ago?",
        "I want to cancel my membership and get the remaining amount back.",
        "Refund for {order} still not received after {days} days.",
        "Why was I charged delivery fees on an order above Rs 499?",
        "My coupon didn't apply on {order}, can you adjust the price?",
    ],
    ("billing", "low"): [
        "How do I download the invoice for {order}?",
        "Do you offer no-cost EMI on the {product}?",
        "Can I pay with a gift card and {pay} together?",
        "Is cash on delivery available for orders above Rs {amount}?",
        "How do I add my GSTIN to an order?",
    ],
    ("technical", "high"): [
        "My {product} won't turn on at all since yesterday.",
        "The {product} screen is completely black after the update, can't use it.",
        "{product} stopped working entirely, nothing happens when I press power.",
        "The app crashes immediately on launch, I can't use it at all.",
    ],
    ("technical", "medium"): [
        "My {product} shows {code}, what does it mean?",
        "The app is very slow since the last update.",
        "{product} keeps disconnecting from Bluetooth every few minutes.",
        "Getting error {code} on my {product} again and again.",
        "The camera crashes when I open it from the app.",
        "My {product} charges very slowly with the new charger.",
    ],
    ("technical", "low"): [
        "How do I update the firmware on my {product}?",
        "How do I reset the Bluetooth pairing on my earbuds?",
        "Where can I find the user manual for the {product}?",
    ],
    ("account", "high"): [
        "I can't log in, password is wrong even after resetting it.",
        "Someone else placed orders from my account, I didn't buy these!",
        "Please delete my account and all my personal data.",
        "My account is locked and the reset email never comes.",
    ],
    ("account", "medium"): [
        "I keep getting logged out of the app.",
        "The OTP for login takes {days} minutes to arrive.",
        "My saved address keeps disappearing from my profile.",
    ],
    ("account", "low"): [
        "How do I change the email on my account?",
        "How can I turn on two-step verification?",
        "Where do I remove a saved card?",
        "How do I change my phone number on my profile?",
    ],
    ("other", "medium"): [
        "The delivery person was rude to me at the door.",
        "My order {order} arrived {days} days late, very disappointed.",
        "Your courier left my {product} outside in the rain.",
    ],
    ("other", "low"): [
        "Great service, the {product} arrived early. Thanks!",
        "Do you have any job openings in design?",
        "Do you deliver to remote areas like Leh?",
        "Can I get gift wrapping on my order?",
        "Do you have a store in Chennai?",
        "Loved the installation service, the technician was very polite.",
    ],
}


def fill(template: str, rng: random.Random) -> str:
    return template.format(**{k: rng.choice(v) for k, v in SLOTS.items()})


def styled(text: str, rng: random.Random) -> str:
    """Make tickets look like real ones: lowercase, greetings, typos, missing punctuation."""
    if rng.random() < 0.3:
        text = text.lower()
    if rng.random() < 0.25:
        text = rng.choice(["hi, ", "hello team, ", "hey ", "sir, "]) + text
    if rng.random() < 0.2:
        text = text.rstrip(".!?") + rng.choice(["??", " pls", " asap", "!!"])
    return text


def teacher_label(ticket: str) -> dict:
    """Distillation: a bigger model labels the data (costs a few API calls)."""
    from dotenv import load_dotenv
    from openai import OpenAI
    load_dotenv()
    r = OpenAI().chat.completions.create(
        model="gpt-5.4-mini", response_format={"type": "json_object"},
        messages=[{"role": "system", "content": SYSTEM + " high = money lost, can't use the product "
                   "or account, security, data deletion; medium = broken or slow, refund requests, "
                   "complaints; low = questions, how-tos, feedback."},
                  {"role": "user", "content": ticket}])
    return json.loads(r.choices[0].message.content)


def main(n: int = 220, use_teacher: bool = False):
    rng = random.Random(11)
    cells = list(TEMPLATES)
    rows, seen = [], set()
    while len(rows) < n:
        cat, pri = rng.choice(cells)
        ticket = styled(fill(rng.choice(TEMPLATES[(cat, pri)]), rng), rng)
        if ticket in seen:
            continue
        seen.add(ticket)
        label = teacher_label(ticket) if use_teacher else {"category": cat, "priority": pri}
        rows.append({"messages": [{"role": "system", "content": SYSTEM},
                                  {"role": "user", "content": ticket},
                                  {"role": "assistant", "content": json.dumps(label)}]})
    out = Path(__file__).with_name("data")
    out.mkdir(exist_ok=True)
    split = int(n * 0.85)
    for name, part in [("train.jsonl", rows[:split]), ("val.jsonl", rows[split:])]:
        (out / name).write_text("\n".join(json.dumps(r) for r in part) + "\n", encoding="utf-8")
    print(f"Wrote {split} training and {n - split} validation examples to data/")
    print("Example:", json.dumps(rows[0], indent=2))


if __name__ == "__main__":
    main(use_teacher="--teacher" in sys.argv)
