"""Re-score a trained model on test sentences that are NOT near-copies of training sentences.

Run: .venv/bin/python eval_clean.py runs/xlmr
Near-copy = character n-gram TF-IDF cosine >= 0.8 with any training sentence. Writes <run>/report_clean.json.
"""

import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import torch
from sklearn.feature_extraction.text import TfidfVectorizer
from transformers import AutoTokenizer

from train_multitask import TASKS, MultiTaskModel, load, predict, score

NEAR_COPY = 0.8


def clean_rows(task: str) -> tuple[list[dict], int]:
    train, test = load(task, "train"), load(task, "test")
    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=2).fit([r["text"] for r in train])
    sims = vec.transform([r["text"] for r in test]) @ vec.transform([r["text"] for r in train]).T
    best = np.asarray(sims.max(axis=1).todense()).ravel()
    return [r for r, b in zip(test, best) if b < NEAR_COPY], len(test)


def main():
    run = Path(sys.argv[1] if len(sys.argv) > 1 else "runs/xlmr")
    cfg = json.loads((run / "best" / "config.json").read_text())
    device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    tok = AutoTokenizer.from_pretrained(run / "best")
    model = MultiTaskModel(cfg["encoder"]).to(device)
    model.load_state_dict(torch.load(run / "best" / "model.pt", map_location=device))
    args = SimpleNamespace(batch_size=16, max_len=cfg["max_len"])
    out = {}
    for task in TASKS:
        rows, total = clean_rows(task)
        probs, y = predict(model, tok, task, rows, args, device)
        th = cfg.get("crisis_threshold", 0.5) if task == "crisis" else 0.5
        s = score(task, probs, y, th)
        out[task] = {"kept": len(rows), "total": total, **s}
        extra = f" recall={s['recall']:.3f} precision={s['precision']:.3f}" if task == "crisis" else ""
        print(f"{task:9s} clean macro_f1={s['macro_f1']:.3f}{extra}  (kept {len(rows)}/{total})")
    (run / "report_clean.json").write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
