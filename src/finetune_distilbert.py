"""
Stretch goal: fine-tune DistilBERT on the labeled dataset for this
extraction task. The ONLY place any model training happens in this project.

Scope: a multi-task classification head on top of distilbert-base-uncased,
predicting the three categorical schema fields (event_type, direction,
magnitude) from the [CLS]-position hidden state. entity/evidence_span
extraction (span-level, would need a QA-style head) and numeric_magnitude
are NOT modeled -- out of scope for a stretch goal at this dataset size; the
categorical fields are also exactly what evaluate.py's per-field P/R/F1
already measures for the other 4 methods, so the comparison stays apples to
apples on those fields.

Honest expectation going in: 101 examples is small for fine-tuning a
transformer (~80 after a train/val split). This is very likely to overfit
fast, and the training log this script writes
(results/distilbert_training_log.json, train vs. val loss per epoch) is
kept specifically to show that honestly in the report's error-analysis /
limitations section, rather than only reporting a final accuracy number.

Runs on CPU (no GPU available in this environment); at this dataset size
that's a few minutes, not hours.

Usage:
    python src/finetune_distilbert.py
Writes:
    results/distilbert_predictions.jsonl   (val-set predictions only)
    results/distilbert_training_log.json   (per-epoch train/val loss)
    results/distilbert_val_ids.json        (which ids ended up in val,
                                            so evaluate_distilbert.py can
                                            score the other methods on the
                                            exact same subset)
"""

import json
import os
import random
import sys

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from transformers import DistilBertTokenizerFast, DistilBertModel

sys.path.insert(0, os.path.dirname(__file__))

from run_extraction import load_dataset, RESULTS_DIR
from schema import EVENT_TYPES, DIRECTIONS, MAGNITUDES

MODEL_NAME = "distilbert-base-uncased"
SEED = 42
VAL_FRACTION = 0.2
EPOCHS = 15
BATCH_SIZE = 8
LR = 2e-5
MAX_LEN = 64

EVENT_TYPE_TO_IDX = {c: i for i, c in enumerate(EVENT_TYPES)}
DIRECTION_TO_IDX = {c: i for i, c in enumerate(DIRECTIONS)}
MAGNITUDE_TO_IDX = {c: i for i, c in enumerate(MAGNITUDES)}


class ExtractionDataset(Dataset):
    def __init__(self, examples, tokenizer):
        self.examples = examples
        self.tokenizer = tokenizer

    def __len__(self):
        return len(self.examples)

    def __getitem__(self, idx):
        ex = self.examples[idx]
        enc = self.tokenizer(ex["text"], truncation=True, padding="max_length",
                              max_length=MAX_LEN, return_tensors="pt")
        label = ex["label"]
        return {
            "input_ids": enc["input_ids"].squeeze(0),
            "attention_mask": enc["attention_mask"].squeeze(0),
            "event_type": torch.tensor(EVENT_TYPE_TO_IDX[label["event_type"]]),
            "direction": torch.tensor(DIRECTION_TO_IDX[label["direction"]]),
            "magnitude": torch.tensor(MAGNITUDE_TO_IDX[label["magnitude"]]),
        }


class MultiTaskDistilBert(nn.Module):
    def __init__(self):
        super().__init__()
        self.backbone = DistilBertModel.from_pretrained(MODEL_NAME)
        hidden = self.backbone.config.dim
        self.dropout = nn.Dropout(0.2)
        self.event_type_head = nn.Linear(hidden, len(EVENT_TYPES))
        self.direction_head = nn.Linear(hidden, len(DIRECTIONS))
        self.magnitude_head = nn.Linear(hidden, len(MAGNITUDES))

    def forward(self, input_ids, attention_mask):
        out = self.backbone(input_ids=input_ids, attention_mask=attention_mask)
        cls = self.dropout(out.last_hidden_state[:, 0])
        return {
            "event_type": self.event_type_head(cls),
            "direction": self.direction_head(cls),
            "magnitude": self.magnitude_head(cls),
        }


def split_dataset(examples, val_fraction, seed):
    rng = random.Random(seed)
    shuffled = examples[:]
    rng.shuffle(shuffled)
    n_val = max(1, int(len(shuffled) * val_fraction))
    return shuffled[n_val:], shuffled[:n_val]


def run_epoch(model, loader, criterion, optimizer=None):
    is_train = optimizer is not None
    model.train() if is_train else model.eval()
    total_loss, n_batches = 0.0, 0
    with torch.set_grad_enabled(is_train):
        for batch in loader:
            logits = model(batch["input_ids"], batch["attention_mask"])
            loss = (criterion(logits["event_type"], batch["event_type"]) +
                    criterion(logits["direction"], batch["direction"]) +
                    criterion(logits["magnitude"], batch["magnitude"]))
            if is_train:
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
            total_loss += loss.item()
            n_batches += 1
    return total_loss / n_batches


def predict(model, tokenizer, examples):
    model.eval()
    idx_to_event = {i: c for c, i in EVENT_TYPE_TO_IDX.items()}
    idx_to_direction = {i: c for c, i in DIRECTION_TO_IDX.items()}
    idx_to_magnitude = {i: c for c, i in MAGNITUDE_TO_IDX.items()}

    predictions = []
    with torch.no_grad():
        for ex in examples:
            enc = tokenizer(ex["text"], truncation=True, padding="max_length",
                             max_length=MAX_LEN, return_tensors="pt")
            logits = model(enc["input_ids"], enc["attention_mask"])
            probs = {k: torch.softmax(v, dim=-1) for k, v in logits.items()}
            event_idx = int(torch.argmax(probs["event_type"], dim=-1))
            dir_idx = int(torch.argmax(probs["direction"], dim=-1))
            mag_idx = int(torch.argmax(probs["magnitude"], dim=-1))
            confidence = float((probs["event_type"].max() + probs["direction"].max() +
                                 probs["magnitude"].max()) / 3.0)
            record = {
                "entity": None,  # not modeled -- see module docstring
                "event_type": idx_to_event[event_idx],
                "direction": idx_to_direction[dir_idx],
                "magnitude": idx_to_magnitude[mag_idx],
                "numeric_magnitude": None,  # not modeled
                "evidence_span": "",  # not modeled
                "confidence": round(confidence, 3),
            }
            predictions.append({"id": ex["id"], "method": "distilbert", "record": record,
                                 "valid_json": True, "validation_problems": []})
    return predictions


def main():
    torch.manual_seed(SEED)
    examples = load_dataset()
    train_examples, val_examples = split_dataset(examples, VAL_FRACTION, SEED)
    print(f"train: {len(train_examples)}, val: {len(val_examples)}")

    tokenizer = DistilBertTokenizerFast.from_pretrained(MODEL_NAME)
    train_ds = ExtractionDataset(train_examples, tokenizer)
    val_ds = ExtractionDataset(val_examples, tokenizer)
    train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=BATCH_SIZE, shuffle=False)

    model = MultiTaskDistilBert()
    optimizer = torch.optim.AdamW(model.parameters(), lr=LR)
    criterion = nn.CrossEntropyLoss()

    log = []
    for epoch in range(1, EPOCHS + 1):
        train_loss = run_epoch(model, train_loader, criterion, optimizer)
        val_loss = run_epoch(model, val_loader, criterion, optimizer=None)
        log.append({"epoch": epoch, "train_loss": round(train_loss, 4), "val_loss": round(val_loss, 4)})
        print(f"epoch {epoch:2d}  train_loss={train_loss:.4f}  val_loss={val_loss:.4f}")

    os.makedirs(RESULTS_DIR, exist_ok=True)

    predictions = predict(model, tokenizer, val_examples)
    pred_path = os.path.join(RESULTS_DIR, "distilbert_predictions.jsonl")
    with open(pred_path, "w", encoding="utf-8") as f:
        for p in predictions:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    print(f"wrote {pred_path}")

    log_path = os.path.join(RESULTS_DIR, "distilbert_training_log.json")
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2)
    print(f"wrote {log_path}")

    val_ids_path = os.path.join(RESULTS_DIR, "distilbert_val_ids.json")
    with open(val_ids_path, "w", encoding="utf-8") as f:
        json.dump([ex["id"] for ex in val_examples], f, indent=2)
    print(f"wrote {val_ids_path}")


if __name__ == "__main__":
    main()
