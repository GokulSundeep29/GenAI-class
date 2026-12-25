"""Class 11 - Part A: the same 24 tickets on a cloud model and on a model running on YOUR laptop.
(Slides: one-line-switch, lab-a)

Setup (once):  install Ollama from ollama.com, then:
               ollama pull llama3.2:3b          (about 2 GB; or qwen3:4b, gemma4:e4b if you have 16 GB RAM)

Run:   python local_vs_cloud.py                   # cloud + local, long prompt
       python local_vs_cloud.py --local-only      # no API key needed at all
       LOCAL_MODEL=qwen3:4b python local_vs_cloud.py

The ONLY difference between the two clients is base_url (and the model name).
"""
import os
import sys
import time

from dotenv import load_dotenv
from openai import OpenAI

from scoring import score

load_dotenv()
CLOUD_MODEL = "gpt-5.4-mini"
LOCAL_MODEL = os.getenv("LOCAL_MODEL", "llama3.2:3b")

cloud = OpenAI(timeout=60)
local = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama", timeout=120)   # <- the one-line switch

# The long Class 4-style prompt with all the rules (a fine-tuned model won't need this).
SYSTEM = """# Role
You route customer-support tickets for an online electronics store.
# Task
Classify the ticket.
# Rules
- category: billing = payments, charges, refunds, invoices, plans, memberships; technical = devices or the
  app not working, error codes; account = login, passwords, security, profile, deleting an account;
  other = delivery complaints, feedback, job enquiries, general questions.
- A failed payment where money was deducted is billing. A paid plan not working is billing.
- priority: high = money lost or charged wrongly, can't use the product or account at all, security,
  data deletion; medium = something broken or slow, refund or cancellation requests, complaints;
  low = questions, how-tos, feedback.
# Format
JSON only: {"category": "...", "priority": "..."}"""


def make_predict(client, model):
    def predict(ticket: str) -> str:
        try:
            r = client.chat.completions.create(
                model=model, response_format={"type": "json_object"},
                messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": ticket}])
            return r.choices[0].message.content
        except Exception as e:                   # e.g. Ollama not running
            return f"error: {e}"
    return predict


def timed(name, client, model):
    start = time.time()
    result = score(make_predict(client, model), name)
    secs = (time.time() - start) / 24
    print(f"      {secs:.1f}s per ticket\n")
    return result


def ollama_ready() -> bool:
    import json
    import urllib.request
    try:
        with urllib.request.urlopen("http://localhost:11434/api/tags", timeout=3) as r:
            names = [m["name"] for m in json.load(r)["models"]]
    except Exception:
        print("Ollama is not running. Open the Ollama app (or run: ollama serve) and try again.")
        return False
    if not any(n == LOCAL_MODEL or n.startswith(LOCAL_MODEL + ":") for n in names):
        print(f"Model {LOCAL_MODEL} is not downloaded. Run:  ollama pull {LOCAL_MODEL}   (you have: {names})")
        return False
    return True


def main():
    print("24 test tickets, the same prompt for both\n")
    if "--local-only" not in sys.argv:
        timed(f"cloud: {CLOUD_MODEL}", cloud, CLOUD_MODEL)
    if ollama_ready():
        timed(f"local: {LOCAL_MODEL}", local, LOCAL_MODEL)
    print("Compare: accuracy, valid JSON, speed. Then ask: where does the data go, and what does it cost?")


if __name__ == "__main__":
    main()
