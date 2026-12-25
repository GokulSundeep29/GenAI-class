"""Class 11 - OPTIONAL: fine-tune on OpenAI's platform. Only if your account still has access.

OpenAI is winding down its self-serve fine-tuning platform: it no longer accepts new users,
and the base models have shutdown dates. If this fails with an access error, that is expected:
use finetune_lora.py instead. (Platform risk is itself a lesson: weights you own don't disappear.)

Run:   python build_dataset.py
       python finetune_openai.py start          # uploads data, starts the job, prints its id
       python finetune_openai.py check <job_id> # status; when done, scores the new model
"""
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from build_dataset import SYSTEM
from scoring import score

load_dotenv()
client = OpenAI()
BASE = "gpt-4.1-mini-2025-04-14"
DATA = Path(__file__).with_name("data")


def start():
    train = client.files.create(file=(DATA / "train.jsonl").open("rb"), purpose="fine-tune")
    val = client.files.create(file=(DATA / "val.jsonl").open("rb"), purpose="fine-tune")
    job = client.fine_tuning.jobs.create(model=BASE, training_file=train.id, validation_file=val.id,
                                         suffix="tickets",
                                         method={"type": "supervised",
                                                 "supervised": {"hyperparameters": {"n_epochs": 1}}})
    print(f"Started job {job.id} (status: {job.status}). Check with:  python finetune_openai.py check {job.id}")


def check(job_id: str):
    job = client.fine_tuning.jobs.retrieve(job_id)
    print(f"Status: {job.status}")
    if job.status != "succeeded":
        for e in list(client.fine_tuning.jobs.list_events(job_id, limit=5)):
            print(f"  {time.strftime('%H:%M', time.localtime(e.created_at))} {e.message}")
        return

    def predict_with(model):
        def predict(ticket):
            r = client.chat.completions.create(model=model, messages=[
                {"role": "system", "content": SYSTEM}, {"role": "user", "content": ticket}])
            return r.choices[0].message.content
        return predict

    print("\nSame SHORT prompt for both:")
    score(predict_with(BASE), f"base: {BASE}")
    score(predict_with(job.fine_tuned_model), f"fine-tuned: {job.fine_tuned_model}")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "start":
        start()
    elif len(sys.argv) >= 3 and sys.argv[1] == "check":
        check(sys.argv[2])
    else:
        print(__doc__)
