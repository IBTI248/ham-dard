"""Build the train/val/test files for the three tasks (sentiment, emotion, crisis).

Run:  .venv/bin/python prepare_data.py            (full data)
      .venv/bin/python prepare_data.py --small    (tiny sample, for a quick test run)

Output: data/processed/<task>/{train,val,test}.jsonl, one {"text", "label", "lang", "source"} per line,
plus data/processed/summary.json with counts per label/language/source.

Sources:
- Hugging Face datasets (downloaded automatically, cached in ~/.cache/huggingface).
- Your own files in data/raw/self-collected/ (optional, see README.md):
    emotion.csv      columns: text,emotion   (any of the app's 8 emotions; folded into the model's 5)
    crisis.csv       columns: text,crisis    (1 = crisis, 0 = not)  -> used for training
    crisis_test.csv  columns: text,crisis    -> held out, ONLY used for testing
- Manual downloads, used when present (see DATASETS.md):
    data/raw/ruwv-nsr/              RUWV-NSR reviews -> sentiment
    data/raw/ru-emotion-lexicon/    Annotated texts.csv -> emotion (weak labels: training only)
    data/raw/ru-depression-twitter/ Depression.csv -> not used (depression severity isn't one of the 5 emotions)

Text goes through the SAME normalize() the backend uses, so training and serving match.
"""

import argparse
import csv
import json
import random
import sys
from collections import Counter
from pathlib import Path

from datasets import load_dataset

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "backend"))
from app.services.preprocessing import detect_language, normalize  # noqa: E402

RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
SEED = 42

SENTIMENTS = ["negative", "neutral", "positive"]
# The app lets users pick 8 emotions, but the model predicts only these 5: they are the ones with
# enough human-labelled Roman Urdu data (RUEmoCorp). The other 3 fold into the closest of the 5.
APP_EMOTIONS = ["happy", "okay", "sad", "anxious", "angry", "stressed", "lonely", "hopeless"]
MODEL_EMOTIONS = ["happy", "okay", "sad", "anxious", "angry"]
FOLD = {**{e: e for e in MODEL_EMOTIONS}, "stressed": "anxious", "lonely": "sad", "hopeless": "sad"}

MAX_CHARS = 400  # Reddit posts are long; chat messages are short. Keep the opening part.
MIN_CHARS = 3



def clip(text: str) -> str:
    text = (text or "").strip()
    if len(text) <= MAX_CHARS:
        return text
    cut = text[:MAX_CHARS]
    end = max(cut.rfind(". "), cut.rfind("? "), cut.rfind("! "))
    return cut[: end + 1] if end > 120 else cut


def record(text: str, label: str, source: str, lang: str | None = None) -> dict | None:
    text = normalize(clip(text))
    if len(text) < MIN_CHARS:
        return None
    return {"text": text, "label": label, "lang": lang or detect_language(text), "source": source}


def sample(rows: list, n: int | None, rng: random.Random) -> list:
    if n is None or len(rows) <= n:
        return rows
    return rng.sample(rows, n)


def read_csv(path: Path) -> list[dict]:
    """Rows with lower-cased, stripped keys and values. Tries UTF-8, then Latin-1."""
    if not path.exists():
        return []
    for encoding in ("utf-8-sig", "latin-1"):
        try:
            with open(path, encoding=encoding, newline="") as f:
                return [{k.strip().lower(): (v or "").strip() for k, v in row.items() if k}
                        for row in csv.DictReader(f)]
        except UnicodeDecodeError:
            continue
    return []


def train_only(rows: list[dict | None]) -> list[dict]:
    """Mark weakly-labelled rows so split() keeps them out of val/test."""
    return [{**r, "train_only": True} for r in rows if r]


# ---------------------------------------------------------------- sentiment

def build_sentiment(rng, scale) -> list[dict]:
    rows = []
    uci = load_dataset("community-datasets/roman_urdu", split="train")
    names = uci.features["sentiment"].names  # Positive, Negative, Neutral
    for r in uci:
        rows.append(record(r["sentence"], names[r["sentiment"]].lower(), "uci_roman_urdu", "roman_urdu"))

    aim = load_dataset("Aimlab/Sentiment-Analysis-Roman-Urdu", split="train")
    amap = {"neg": "negative", "pos": "positive", "neutral": "neutral"}
    for r in aim:
        label = amap.get((r["Labels"] or "").strip().lower())
        if label:
            rows.append(record(r["Sentences"], label, "aimlab", "roman_urdu"))

    # RUWV-NSR (manual download): 5-class -> 3-class.
    rmap = {"very positive": "positive", "positive": "positive", "neutral": "neutral",
            "negative": "negative", "very negative": "negative", "neative": "negative"}
    for r in read_csv(RAW / "ruwv-nsr" / "Roman Urdu reviews Dataset with English translation.csv"):
        label = rmap.get(r.get("sentiment", "").lower())
        if label:
            rows.append(record(r.get("roman urdu reviews", ""), label, "ruwv_nsr", "roman_urdu"))
    return sample([r for r in rows if r], scale(60000), rng)


# ---------------------------------------------------------------- emotion

def build_emotion(rng, scale) -> list[dict]:
    """5 model emotions, all from Roman Urdu data. See MODEL_EMOTIONS."""
    rows = []
    # Human-annotated. fear -> anxious, none -> okay; disgust and surprise are dropped.
    emo = load_dataset("Inferencelab/RUEmoCorp", "ruemocorp-annotated", split="train")
    emap = {"happy": "happy", "none": "okay", "sad": "sad", "fear": "anxious", "anger": "angry"}
    ru = [record(r["message"], emap[r["emotion_label"]], "ruemocorp", "roman_urdu")
          for r in emo if r["emotion_label"] in emap]
    rows += sample([r for r in ru if r], scale(20000), rng)

    # Emotion lexicon texts (manual download). Labels came from keyword matching, so training only.
    lmap = {"joy": "happy", "neutral": "okay", "sadness": "sad", "fear": "anxious", "anger": "angry"}
    by: dict[str, list] = {}
    for r in read_csv(RAW / "ru-emotion-lexicon" / "Annotated texts.csv"):
        rec = lmap.get(r.get("emotion", "").lower()) and record(
            r["text"], lmap[r["emotion"].lower()], "ru_emotion_lexicon", "roman_urdu")
        if rec:
            by.setdefault(rec["label"], []).append(rec)
    for items in by.values():
        rows += train_only(sample(items, scale(1000), rng))

    # Your own items: any of the app's 8 emotions, folded into the model's 5.
    for r in read_csv(RAW / "self-collected" / "emotion.csv"):
        label = FOLD.get(r.get("emotion", "").lower())
        if label:
            rows.append(record(r["text"], label, "self_collected"))
    return [r for r in rows if r]


# ---------------------------------------------------------------- crisis

def build_crisis(rng, scale) -> tuple[list[dict], list[dict]]:
    """Returns (pool for train/val/test split, extra test-only rows)."""
    ram = load_dataset("Ram07/Detection-for-Suicide", split="train")
    pos = [record(r["text"], "crisis", "ram07", "english") for r in ram if r["class"] == "suicide"]
    neg = [record(r["text"], "not_crisis", "ram07", "english") for r in ram if r["class"] == "non-suicide"]
    rows = sample([r for r in pos if r], scale(12000), rng) + sample([r for r in neg if r], scale(12000), rng)

    own = [record(r["text"], "crisis" if r.get("crisis") == "1" else "not_crisis", "self_collected")
           for r in read_csv(RAW / "self-collected" / "crisis.csv")]
    own = [r for r in own if r]
    rows += own

    # Roman Urdu NON-crisis examples (sad/angry/anxious chat). We add them only in proportion to the
    # Roman Urdu CRISIS examples you provide: otherwise the model learns the shortcut
    # "Roman Urdu = never a crisis", which is exactly the wrong lesson.
    ru_pos = sum(r["label"] == "crisis" and r["lang"] != "english" for r in own)
    if ru_pos:
        emo = load_dataset("Inferencelab/RUEmoCorp", "ruemocorp-annotated", split="train")
        ru_neg = [record(r["message"], "not_crisis", "ruemocorp", "roman_urdu")
                  for r in emo if r["emotion_label"] in ("sad", "anger", "fear", "none")]
        rows += sample([r for r in ru_neg if r], ru_pos * 2, rng)

    test_only = [record(r["text"], "crisis" if r.get("crisis") == "1" else "not_crisis", "self_collected_test")
                 for r in read_csv(RAW / "self-collected" / "crisis_test.csv")]
    return rows, [r for r in test_only if r]


# ---------------------------------------------------------------- split + write

def dedupe(rows: list[dict]) -> list[dict]:
    seen, out = set(), []
    for r in rows:
        if r["text"] not in seen:
            seen.add(r["text"])
            out.append(r)
    return out


def split(rows: list[dict], rng: random.Random) -> dict[str, list[dict]]:
    """Stratified 80/10/10 by label. Rows marked train_only always go to train."""
    parts = {"train": [r for r in rows if r.get("train_only")], "val": [], "test": []}
    by_label: dict[str, list] = {}
    for r in rows:
        if not r.get("train_only"):
            by_label.setdefault(r["label"], []).append(r)
    for items in by_label.values():
        rng.shuffle(items)
        n = len(items)
        n_test = n_val = max(1, n // 10)
        parts["test"] += items[:n_test]
        parts["val"] += items[n_test:n_test + n_val]
        parts["train"] += items[n_test + n_val:]
    for p in parts.values():
        rng.shuffle(p)
    return parts


def write(task: str, parts: dict[str, list[dict]]) -> dict:
    folder = OUT / task
    folder.mkdir(parents=True, exist_ok=True)
    summary = {}
    for name, rows in parts.items():
        with open(folder / f"{name}.jsonl", "w", encoding="utf-8") as f:
            for r in rows:
                r = {k: v for k, v in r.items() if k != "train_only"}
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        summary[name] = {
            "total": len(rows),
            "labels": dict(Counter(r["label"] for r in rows)),
            "lang": dict(Counter(r["lang"] for r in rows)),
            "source": dict(Counter(r["source"] for r in rows)),
        }
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--small", action="store_true", help="~3%% of the data, for a quick test run")
    args = ap.parse_args()
    rng = random.Random(SEED)
    scale = (lambda n: max(60, n // 33)) if args.small else (lambda n: n)

    summary = {}
    print("sentiment ...")
    summary["sentiment"] = write("sentiment", split(dedupe(build_sentiment(rng, scale)), rng))
    print("emotion ...")
    summary["emotion"] = write("emotion", split(dedupe(build_emotion(rng, scale)), rng))
    print("crisis ...")
    pool, test_only = build_crisis(rng, scale)
    parts = split(dedupe(pool), rng)
    parts["test_roman_urdu"] = test_only  # your hand-made test set; empty until you add it
    summary["crisis"] = write("crisis", parts)

    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
    for task, s in summary.items():
        print(f"\n{task}: " + ", ".join(f"{k}={v['total']}" for k, v in s.items()))
        print("  train labels:", s["train"]["labels"])
    if not test_only:
        print("\nNote: no data/raw/self-collected/crisis_test.csv yet, so there is no Roman Urdu crisis test.")


if __name__ == "__main__":
    main()
