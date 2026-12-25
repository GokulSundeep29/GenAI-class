"""Class 11 - Part C: fine-tune a small OPEN model with LoRA, and measure before vs after.
(Slides: lora-idea, lora-demo, before-after)

Needs a GPU to be quick:
  - Free GPU notebook (e.g. Google Colab, Runtime > Change runtime type > T4 GPU): upload this folder, then
        !pip install -q transformers peft torch
        !python finetune_lora.py
  - Apple Silicon Mac: works on "mps", slower (roughly 10-20 minutes)
  - CPU only: works, but slow; try  EPOCHS=1 MAX_TRAIN=60 python finetune_lora.py

What happens:
  1. Load a small open model (0.5B parameters) and test it on the 24 tickets with the SHORT prompt
  2. Add LoRA adapters: small extra layers. Only they are trained; the original weights stay frozen
  3. Train on data/train.jsonl (run build_dataset.py first)
  4. Test again on the same 24 tickets, and save the adapter (a few MB) to out/ticket-lora
"""
import json
import os
import random
import time
from pathlib import Path

import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer

from build_dataset import SYSTEM
from scoring import score

BASE_MODEL = os.getenv("BASE_MODEL", "Qwen/Qwen2.5-0.5B-Instruct")
EPOCHS = int(os.getenv("EPOCHS", "1"))
MAX_TRAIN = int(os.getenv("MAX_TRAIN", "10"))
BATCH, LR = 8, 2e-4
HERE = Path(__file__).parent

device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
print(f"Device: {device}   Base model: {BASE_MODEL}")

tok = AutoTokenizer.from_pretrained(BASE_MODEL)
if tok.pad_token is None:
    tok.pad_token = tok.eos_token
model = AutoModelForCausalLM.from_pretrained(
    BASE_MODEL, torch_dtype=torch.float16 if device == "cuda" else torch.float32).to(device)


def prompt_ids(ticket: str) -> list[int]:
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": ticket}]
    ids = tok.apply_chat_template(messages, add_generation_prompt=True, tokenize=True)
    if hasattr(ids, "keys"):                       # newer transformers return a dict
        ids = ids["input_ids"]
    if ids and isinstance(ids[0], list):           # some versions return a batch of one
        ids = ids[0]
    return list(ids)


@torch.no_grad()
def predict(ticket: str) -> str:
    model.eval()
    ids = torch.tensor([prompt_ids(ticket)], device=device)
    out = model.generate(ids, attention_mask=torch.ones_like(ids), max_new_tokens=30,
                         do_sample=False, pad_token_id=tok.pad_token_id)
    return tok.decode(out[0][ids.shape[1]:], skip_special_tokens=True)


def load_examples(path: Path) -> list[tuple[list[int], list[int]]]:
    """Each example -> (input ids, labels). Labels are -100 on the prompt: the model only
    learns to produce the ANSWER, not to repeat the question."""
    examples = []
    for line in path.read_text(encoding="utf-8").splitlines()[:MAX_TRAIN]:
        msgs = json.loads(line)["messages"]
        p = prompt_ids(msgs[1]["content"])
        a = tok(msgs[2]["content"] + tok.eos_token, add_special_tokens=False)["input_ids"]
        examples.append((p + a, [-100] * len(p) + a))
    return examples


def batches(examples, size):
    for i in range(0, len(examples), size):
        chunk = examples[i:i + size]
        width = max(len(x) for x, _ in chunk)
        ids = [x + [tok.pad_token_id] * (width - len(x)) for x, _ in chunk]
        labels = [y + [-100] * (width - len(y)) for _, y in chunk]
        mask = [[1] * len(x) + [0] * (width - len(x)) for x, _ in chunk]
        yield (torch.tensor(ids, device=device), torch.tensor(labels, device=device),
               torch.tensor(mask, device=device))


def main():
    train_file = HERE / "data" / "train.jsonl"
    if not train_file.exists():
        raise SystemExit("data/train.jsonl not found. Run:  python build_dataset.py")

    print("\n1. BEFORE fine-tuning (short prompt, no rules):")
    before = score(predict, "base model")

    global model
    model = get_peft_model(model, LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05,
                                             target_modules="all-linear", task_type="CAUSAL_LM"))
    print("\n2. LoRA added:")
    model.print_trainable_parameters()            # usually around 1% of the model

    examples = load_examples(train_file)
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=LR)
    print(f"\n3. Training on {len(examples)} examples, {EPOCHS} epochs...")
    start = time.time()
    for epoch in range(1, EPOCHS + 1):
        model.train()
        total, steps = 0.0, 0
        random.Random(epoch).shuffle(examples)
        for ids, labels, mask in batches(examples, BATCH):
            loss = model(input_ids=ids, attention_mask=mask, labels=labels).loss
            loss.backward()
            opt.step()
            opt.zero_grad()
            total, steps = total + loss.item(), steps + 1
        print(f"   epoch {epoch}: average loss {total / steps:.3f}   ({time.time() - start:.0f}s so far)")

    print("\n4. AFTER fine-tuning (same short prompt):")
    after = score(predict, "fine-tuned (LoRA)")

    out = HERE / "out" / "ticket-lora"
    model.save_pretrained(out)
    size_mb = sum(f.stat().st_size for f in out.rglob("*") if f.is_file()) / 1e6
    print(f"\nSaved the LoRA adapter to {out} ({size_mb:.1f} MB, vs the full model's ~1,000 MB)")
    print(f"category+priority: {before['both']}/24 -> {after['both']}/24   "
          f"valid JSON: {before['valid']}/24 -> {after['valid']}/24")


if __name__ == "__main__":
    main()
