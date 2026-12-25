# Class 11: Open models and fine-tuning

Two questions: do we have to send everything to a cloud API? And can we make a small model
better at OUR exact task? Same 24-ticket test set for every model, so the numbers compare.

## Setup
```
pip install openai python-dotenv          # Parts A and B
```
**Ollama (Part A):** install from ollama.com, then download one small model:
```
ollama pull llama3.2:3b        # ~2 GB, fine on 8 GB RAM
# with 16 GB RAM you can also try:  ollama pull qwen3:4b   or   ollama pull gemma4:e4b
```
**Fine-tuning (Part C):** needs a GPU to be quick. A free GPU notebook works: upload this folder and run
`!pip install -q transformers peft torch` then `!python finetune_lora.py`. An Apple Silicon Mac also works, slower.

## What to run, and when

| Slide | Run | What it shows |
|---|---|---|
| one-line-switch, **Lab A** | `python local_vs_cloud.py` | the same tickets on gpt-5.4-mini and on a model on your laptop |
| | `LOCAL_MODEL=qwen3:4b python local_vs_cloud.py --local-only` | another local model, no API key needed |
| training-data | `python build_dataset.py` | 220 labelled examples -> data/train.jsonl, data/val.jsonl |
| distill | `python build_dataset.py --teacher` | the same, but a big model does the labelling |
| lora-demo, before-after | `python finetune_lora.py` | a 0.5B open model: score, train LoRA, score again, save a small adapter |
| platform-risk | `python finetune_openai.py start` | OPTIONAL: only if your OpenAI account still has fine-tuning access |

## Files
- `test_set.py`: 24 hand-labelled tickets, never used for training
- `scoring.py`: the same scoring for every model (valid JSON, category, category + priority)
- `build_dataset.py`: training data from templates + labelling rules (or a teacher model)
- `local_vs_cloud.py`, `finetune_lora.py`, `finetune_openai.py`: see the table
- `data/`: the generated training and validation files (already included)
