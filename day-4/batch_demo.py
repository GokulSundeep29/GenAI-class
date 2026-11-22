"""Class 4 - Batch API: when nobody is waiting. (Slide: batch)  Demo only, no lab.

Run:   python batch_demo.py                 # writes requests.jsonl, shows the first line
       python batch_demo.py --submit        # uploads it and starts a batch job
       python batch_demo.py --check <id>    # check the job; prints results when done

About half the price of normal calls; results arrive within 24 hours.
Use it for re-tagging old tickets, nightly summaries, or running a test set.
"""
import json
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from tickets import TICKETS

load_dotenv()
client = OpenAI()
MODEL = "gpt-5.4-mini"
FILE = Path(__file__).with_name("requests.jsonl")

INSTRUCTIONS = ("Classify the support ticket inside <ticket> tags as billing, technical, "
                "account or other. Reply with only the category name in lowercase.")


def write_file():
    with FILE.open("w", encoding="utf-8") as f:
        for i, (text, _) in enumerate(TICKETS, 1):
            f.write(json.dumps({
                "custom_id": f"t-{i:03}",
                "method": "POST",
                "url": "/v1/responses",
                "body": {"model": MODEL, "instructions": INSTRUCTIONS,
                         "input": f"<ticket>\n{text}\n</ticket>"},
            }) + "\n")
    print(f"Wrote {len(TICKETS)} requests to {FILE.name}. First line:")
    print(FILE.read_text(encoding="utf-8").splitlines()[0])


def submit():
    write_file()
    f = client.files.create(file=FILE.open("rb"), purpose="batch")
    batch = client.batches.create(input_file_id=f.id, endpoint="/v1/responses",
                                  completion_window="24h")
    print(f"\nBatch started: {batch.id}  status={batch.status}")
    print(f"Check later with:  python batch_demo.py --check {batch.id}")


def check(batch_id):
    batch = client.batches.retrieve(batch_id)
    print(f"status={batch.status}  counts={batch.request_counts}")
    if batch.status == "completed" and batch.output_file_id:
        for line in client.files.content(batch.output_file_id).text.splitlines():
            row = json.loads(line)
            body = row["response"]["body"]
            text = "".join(c.get("text", "") for item in body.get("output", [])
                           for c in item.get("content", []) or [])
            print(f"{row['custom_id']}: {text.strip()}")


if __name__ == "__main__":
    if "--submit" in sys.argv:
        submit()
    elif "--check" in sys.argv:
        check(sys.argv[sys.argv.index("--check") + 1])
    else:
        write_file()
