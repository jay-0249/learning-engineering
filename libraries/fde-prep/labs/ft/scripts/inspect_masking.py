"""Show EXACTLY what the model is trained on: the rendered chat template and which tokens carry loss."""
from pathlib import Path

from datasets import Dataset
from transformers import AutoTokenizer
from trl import SFTConfig, SFTTrainer

from freightparse.dataset import load, to_trl

MODEL = "HuggingFaceTB/SmolLM2-135M-Instruct"
rows = load(Path("data/train.jsonl"))[:4]
tok = AutoTokenizer.from_pretrained(MODEL)
ex = to_trl(rows[0])
print("=== rendered by the chat template ===")
print(tok.apply_chat_template(ex["prompt"] + ex["completion"], tokenize=False))

trainer = SFTTrainer(model=MODEL, train_dataset=Dataset.from_list([to_trl(r) for r in rows]),
                     args=SFTConfig(output_dir="runs/_inspect", report_to="none", use_cpu=True,
                                    max_length=384))
batch = trainer.data_collator([trainer.train_dataset[0]])
ids, labels = batch["input_ids"][0], batch["labels"][0]
trained = labels != -100
print(f"=== tokens: {len(ids)} total, {int(trained.sum())} carry loss, "
      f"{int((~trained).sum())} masked (-100) ===")
print("TRAINED ON:", repr(tok.decode(ids[trained])))
