"""Train ONE multilingual encoder with three heads: sentiment (3), emotion (5), crisis (2).

Run (after prepare_data.py):
  .venv/bin/python train_multitask.py                                   # XLM-R base, the main model
  .venv/bin/python train_multitask.py --model bert-base-multilingual-cased --out runs/mbert   # baseline
  .venv/bin/python train_multitask.py --smoke                           # 30-step test run

Uses the Apple GPU (MPS) when available, else CUDA, else CPU.
Saves the best epoch (by average validation score) to <out>/best/, then evaluates it on the test sets,
tunes the crisis threshold on validation for >= 95% recall, and writes <out>/report.json.
"""

import argparse
import json
import math
import random
import time
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import classification_report, confusion_matrix, f1_score, precision_recall_curve, roc_auc_score
from torch import nn
from transformers import AutoModel, AutoTokenizer, get_linear_schedule_with_warmup

from prepare_data import MODEL_EMOTIONS, SENTIMENTS

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "processed"
TASKS = {
    "sentiment": SENTIMENTS,
    "emotion": MODEL_EMOTIONS,
    "crisis": ["not_crisis", "crisis"],
}
TARGET_CRISIS_RECALL = 0.95


# ---------------------------------------------------------------- model

class MultiTaskModel(nn.Module):
    def __init__(self, encoder_name: str, dropout: float = 0.1):
        super().__init__()
        self.encoder = AutoModel.from_pretrained(encoder_name)
        hidden = self.encoder.config.hidden_size
        self.dropout = nn.Dropout(dropout)
        self.heads = nn.ModuleDict({t: nn.Linear(hidden, len(labels)) for t, labels in TASKS.items()})

    def forward(self, task: str, input_ids, attention_mask):
        out = self.encoder(input_ids=input_ids, attention_mask=attention_mask)
        cls = out.last_hidden_state[:, 0]  # <s> token
        return self.heads[task](self.dropout(cls))


# ---------------------------------------------------------------- data

def load(task: str, split: str) -> list[dict]:
    path = DATA / task / f"{split}.jsonl"
    if not path.exists():
        return []
    index = {name: i for i, name in enumerate(TASKS[task])}
    with open(path, encoding="utf-8") as f:
        rows = [json.loads(line) for line in f]
    return [{**r, "y": index[r["label"]]} for r in rows if r["label"] in index]


def batches(rows: list[dict], size: int, shuffle: bool, rng: random.Random):
    order = list(range(len(rows)))
    if shuffle:
        rng.shuffle(order)
    for i in range(0, len(order), size):
        yield [rows[j] for j in order[i:i + size]]


def encode(tokenizer, batch, max_len, device):
    # pad_to_multiple_of keeps batch shapes to a handful of sizes (32/64/96/128). On Apple GPUs every new
    # shape makes PyTorch cache more memory; unbounded shapes grew the process past the Mac's RAM.
    enc = tokenizer([r["text"] for r in batch], truncation=True, max_length=max_len, padding=True,
                    pad_to_multiple_of=32, return_tensors="pt")
    y = torch.tensor([r["y"] for r in batch])
    return enc["input_ids"].to(device), enc["attention_mask"].to(device), y.to(device)


# ---------------------------------------------------------------- eval

@torch.no_grad()
def predict(model, tokenizer, task, rows, args, device) -> tuple[np.ndarray, np.ndarray]:
    model.eval()
    probs, ys = [], []
    for batch in batches(rows, args.batch_size * 2, False, None):
        ids, mask, y = encode(tokenizer, batch, args.max_len, device)
        probs.append(torch.softmax(model(task, ids, mask), dim=-1).float().cpu().numpy())
        ys.append(y.cpu().numpy())
    if device.type == "mps":
        torch.mps.empty_cache()
    model.train()
    return np.concatenate(probs), np.concatenate(ys)


def score(task: str, probs: np.ndarray, y: np.ndarray, threshold: float = 0.5) -> dict:
    labels = TASKS[task]
    pred = (probs[:, 1] >= threshold).astype(int) if task == "crisis" else probs.argmax(1)
    out = {
        "n": int(len(y)),
        "macro_f1": float(f1_score(y, pred, average="macro", labels=range(len(labels)), zero_division=0)),
        "per_class": classification_report(
            y, pred, labels=range(len(labels)), target_names=labels, output_dict=True, zero_division=0),
        "confusion_matrix": confusion_matrix(y, pred, labels=range(len(labels))).tolist(),
    }
    if task == "crisis":
        out["threshold"] = threshold
        out["recall"] = out["per_class"]["crisis"]["recall"]
        out["precision"] = out["per_class"]["crisis"]["precision"]
        if len(set(y)) == 2:
            out["roc_auc"] = float(roc_auc_score(y, probs[:, 1]))
    return out


def by_language(task, probs, y, rows, threshold=0.5) -> dict:
    out = {}
    for lang in sorted({r["lang"] for r in rows}):
        idx = [i for i, r in enumerate(rows) if r["lang"] == lang]
        if len(idx) >= 20:
            s = score(task, probs[idx], y[idx], threshold)
            out[lang] = {k: s[k] for k in ("n", "macro_f1", "recall", "precision") if k in s}
    return out


def tune_crisis_threshold(probs: np.ndarray, y: np.ndarray) -> float:
    """Highest threshold that still keeps recall >= target (fewest false alarms at that recall)."""
    precision, recall, thresholds = precision_recall_curve(y, probs[:, 1])
    ok = [t for r, t in zip(recall[:-1], thresholds) if r >= TARGET_CRISIS_RECALL]
    return float(max(ok)) if ok else 0.5


# ---------------------------------------------------------------- train

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="xlm-roberta-base")
    ap.add_argument("--out", default="runs/xlmr")
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--max-len", type=int, default=128)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--crisis-weight", type=float, default=2.0, help="extra loss weight on missed crises")
    ap.add_argument("--smoke", action="store_true", help="30 training steps, tiny eval: checks everything runs")
    args = ap.parse_args()

    random.seed(42)
    np.random.seed(42)
    torch.manual_seed(42)
    rng = random.Random(42)
    device = torch.device("mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu")
    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)

    train = {t: load(t, "train") for t in TASKS}
    val = {t: load(t, "val") for t in TASKS}
    if args.smoke:
        val = {t: rows[:64] for t, rows in val.items()}
    for t in TASKS:
        print(f"{t:9s} train={len(train[t]):6d} val={len(val[t]):5d}")
        if not train[t]:
            raise SystemExit(f"No training data for {t}: run prepare_data.py first.")

    tokenizer = AutoTokenizer.from_pretrained(args.model)
    model = MultiTaskModel(args.model).to(device)

    # Class weights: emotion is imbalanced (few stressed/lonely/hopeless); crisis misses cost more.
    loss_fns = {}
    for t, labels in TASKS.items():
        counts = np.bincount([r["y"] for r in train[t]], minlength=len(labels)).astype(float)
        w = (counts.sum() / np.maximum(counts, 1) / len(labels)) ** 0.5  # softened inverse frequency
        if t == "crisis":
            w[1] *= args.crisis_weight
        loss_fns[t] = nn.CrossEntropyLoss(weight=torch.tensor(w, dtype=torch.float32, device=device))

    # Each step trains one task. Tasks are picked in proportion to sqrt(dataset size),
    # so the big sentiment set doesn't drown out the smaller emotion and crisis sets.
    steps_per_task = {t: math.ceil(len(train[t]) / args.batch_size) for t in TASKS}
    steps_per_epoch = 30 if args.smoke else sum(steps_per_task.values())
    total_steps = steps_per_epoch * (1 if args.smoke else args.epochs)
    weights = np.array([math.sqrt(steps_per_task[t]) for t in TASKS])
    task_probs = weights / weights.sum()

    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    scheduler = get_linear_schedule_with_warmup(optimizer, int(0.06 * total_steps), total_steps)
    iters = {t: iter(()) for t in TASKS}
    names = list(TASKS)

    print(f"device={device}  steps/epoch={steps_per_epoch}  total={total_steps}")
    best, history = -1.0, []
    model.train()
    for epoch in range(1, (1 if args.smoke else args.epochs) + 1):
        t0, running = time.time(), {t: [] for t in TASKS}
        for step in range(1, steps_per_epoch + 1):
            task = names[rng.choices(range(len(names)), weights=task_probs)[0]]
            batch = next(iters[task], None)
            if batch is None:
                iters[task] = batches(train[task], args.batch_size, True, rng)
                batch = next(iters[task])
            ids, mask, y = encode(tokenizer, batch, args.max_len, device)
            loss = loss_fns[task](model(task, ids, mask), y)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            scheduler.step()
            optimizer.zero_grad(set_to_none=True)
            running[task].append(loss.item())
            if device.type == "mps" and step % 25 == 0:
                torch.mps.empty_cache()  # hand cached GPU memory back to macOS
            if step % 50 == 0 or step == steps_per_epoch:
                rate = step / (time.time() - t0)
                eta = (steps_per_epoch - step) / rate / 60
                losses = " ".join(f"{t}={np.mean(v[-50:]):.3f}" for t, v in running.items() if v)
                print(f"epoch {epoch} step {step}/{steps_per_epoch}  {rate:.1f} it/s  ~{eta:.0f} min left  {losses}",
                      flush=True)

        scores = {}
        for t in TASKS:
            probs, y = predict(model, tokenizer, t, val[t], args, device)
            scores[t] = score(t, probs, y)
        avg = float(np.mean([s["macro_f1"] for s in scores.values()]))
        history.append({"epoch": epoch, "avg_macro_f1": avg, **{t: s["macro_f1"] for t, s in scores.items()},
                        "crisis_recall": scores["crisis"]["recall"]})
        print(f"epoch {epoch} val: " + "  ".join(f"{t}={s['macro_f1']:.3f}" for t, s in scores.items())
              + f"  crisis_recall={scores['crisis']['recall']:.3f}  ({(time.time() - t0) / 60:.1f} min)")
        if avg > best:
            best = avg
            save(model, tokenizer, args, out / "best")
            print(f"  saved best -> {out / 'best'}")

    # ---------- final test evaluation with the best checkpoint
    model.load_state_dict(torch.load(out / "best" / "model.pt", map_location=device))
    probs, y = predict(model, tokenizer, "crisis", val["crisis"], args, device)
    threshold = tune_crisis_threshold(probs, y)
    report = {"model": args.model, "history": history, "crisis_threshold": threshold, "test": {}}
    for t in TASKS:
        test = load(t, "test")[: 64 if args.smoke else None]
        probs, y = predict(model, tokenizer, t, test, args, device)
        th = threshold if t == "crisis" else 0.5
        report["test"][t] = {**score(t, probs, y, th), "by_language": by_language(t, probs, y, test, th)}
    ru_test = load("crisis", "test_roman_urdu")
    if ru_test:
        probs, y = predict(model, tokenizer, "crisis", ru_test, args, device)
        report["test"]["crisis_roman_urdu"] = score("crisis", probs, y, threshold)

    meta = json.loads((out / "best" / "config.json").read_text())
    meta["crisis_threshold"] = threshold
    (out / "best" / "config.json").write_text(json.dumps(meta, indent=2))
    (out / "report.json").write_text(json.dumps(report, indent=2))

    print("\n==== TEST RESULTS ====")
    for t, s in report["test"].items():
        extra = f"  recall={s['recall']:.3f} precision={s['precision']:.3f}" if "recall" in s else ""
        print(f"{t:18s} macro_f1={s['macro_f1']:.3f}{extra}  (n={s['n']})")
        for lang, ls in s.get("by_language", {}).items():
            print(f"    {lang:11s} macro_f1={ls['macro_f1']:.3f}  n={ls['n']}")
    print(f"crisis threshold (tuned for >= {TARGET_CRISIS_RECALL:.0%} recall on val): {threshold:.3f}")
    print(f"full report: {out / 'report.json'}")


def save(model, tokenizer, args, folder: Path):
    folder.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), folder / "model.pt")
    tokenizer.save_pretrained(folder)
    (folder / "config.json").write_text(json.dumps(
        {"encoder": args.model, "max_len": args.max_len, "tasks": TASKS}, indent=2))


if __name__ == "__main__":
    main()
