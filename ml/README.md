# Ham-Dard ML: training on your laptop

One XLM-R encoder with three heads (sentiment 3 classes, emotion 5, crisis 2), trained on the Mac's GPU (Apple MPS).
Tested on an Apple M5 with 16 GB RAM.

## One-time setup (already done)

```bash
cd ml
/opt/homebrew/bin/python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Steps

**1. Build the datasets** (downloads from Hugging Face the first time, ~10 min)

```bash
.venv/bin/python prepare_data.py
```

It writes `data/processed/<task>/{train,val,test}.jsonl` and prints how many examples each label has.

**2. Train XLM-R, the main model** (~3–4 hours; keep the laptop plugged in and awake)

```bash
caffeinate -i .venv/bin/python train_multitask.py --out runs/xlmr 2>&1 | tee runs/xlmr.log
```

`caffeinate -i` stops the Mac from sleeping. Close Chrome and other heavy apps: training uses about 8 GB.
It prints progress every 50 steps with the time left. The best epoch is saved to `runs/xlmr/best/`.

**3. Train the mBERT baseline** (for the report's comparison table, roughly the same time)

```bash
caffeinate -i .venv/bin/python train_multitask.py --model bert-base-multilingual-cased --out runs/mbert 2>&1 | tee runs/mbert.log
```

**4. Clean re-score** (drops test sentences that are near-copies of training sentences; use these numbers in the report)

```bash
.venv/bin/python eval_clean.py runs/xlmr
```

**5. Results:** `runs/<name>/report.json` has macro-F1, per-class precision/recall, confusion
matrices, results split by language, and the crisis threshold tuned for ≥95% recall.

Quick check that everything runs, in about 1 minute:

```bash
.venv/bin/python prepare_data.py --small && .venv/bin/python train_multitask.py --smoke --out runs/smoke
```

## Your own Roman Urdu data (optional, but improves results)

Put CSV files in `data/raw/self-collected/` and re-run step 1:

| File | Columns | Used for |
|---|---|---|
| `emotion.csv` | `text,emotion` (happy, okay, sad, anxious, angry, stressed, lonely, hopeless) | training |
| `crisis.csv` | `text,crisis` (1 or 0) | training (also unlocks Roman Urdu non-crisis examples) |
| `crisis_test.csv` | `text,crisis` (1 or 0) | **testing only**: the Roman Urdu crisis recall number |

Never put the same sentence in both `crisis.csv` and `crisis_test.csv`.

## What the data currently is

| Task | Roman Urdu | English |
|---|---|---|
| Sentiment | UCI + Aimlab + RUWV-NSR (~52k) | — |
| Emotion (5) | RUEmoCorp (happy, okay, sad, anxious, angry) + lexicon texts (training only) | — |
| Crisis | only from your `crisis.csv` | Ram07 suicide-detection (12k + 12k) |

**Why 5 emotions:** the app still offers all 8 (happy, okay, sad, anxious, angry, stressed, lonely,
hopeless) when users log their mood. The model predicts only the 5 that have enough human-labelled
Roman Urdu data, so every emotion class is trained and tested on Roman Urdu. Self-collected items for
the other 3 are folded in: stressed → anxious, lonely → sad, hopeless → sad.

Crisis is still learned from English only until you add `crisis.csv`. The by-language results in
`report.json` show how big that gap is.

The manual downloads are unzipped into `data/raw/ruwv-nsr/`, `data/raw/ru-emotion-lexicon/` and
`data/raw/ru-depression-twitter/`. `prepare_data.py` uses them automatically and skips any that are missing.
(The depression tweets aren't used for now: depression severity isn't one of the 5 emotions.)

## Put the model in the backend

```bash
.venv/bin/pip install onnx onnxruntime onnxscript   # once
.venv/bin/python export_onnx.py runs/xlmr
```

Exports ONNX, quantizes to int8 (1.1 GB → 278 MB), checks the int8 model against the original, and copies it to
`backend/models/hamdard-xlmr/` (git-ignored). The API loads it on start; if it's missing, it uses the keyword baseline.

How the backend uses it (see `backend/app/services/emotion_service.py` and `crisis_handler.py`):
- **Emotion:** a clear emotion word in the message (akela, gussa, stressed…) decides, including the 3 emotions the
  model doesn't have. Otherwise the model's 5-class answer is used. On short chat messages the model alone made
  obvious mistakes ("bohat akela feel kar raha hoon" → happy).
- **Crisis:** keywords always count. The model only adds detection **for English** (where it was tested), and only
  at ≥ 0.98. On Roman Urdu it flagged ordinary sad messages (~0.99), so it isn't trusted there until a Roman Urdu
  crisis test set (`crisis_test.csv`) shows it works.
- **Memory:** about 660 MB for the model and about 1 GB for the whole API, which is too much for Render's free 512 MB.

## Results so far (XLM-R base, 3 epochs, 2026-11-09)

| Task | Test macro-F1 | Clean test macro-F1 | Notes |
|---|---|---|---|
| Sentiment (3) | 0.701 | **0.681** (3,924 sentences) | UCI data is noisy; published UCI results are ~0.60–0.70 |
| Emotion (5) | 0.950 | **0.940** (1,475 sentences) | all Roman Urdu |
| Crisis (2) | 0.974 | **0.974**, recall 0.967, precision 0.981 | English only; threshold 0.98 |

## Model comparison: XLM-R vs mBERT (2026-11-10)

Same data splits, 3 epochs, learning rate, batch size and crisis weighting; only the encoder differs.
"Clean" = test sentences with a near-copy (TF-IDF cosine ≥ 0.8) in training removed (`eval_clean.py`).

| | XLM-R base (used) | mBERT base (`bert-base-multilingual-cased`) |
|---|---|---|
| Sentiment F1, test / clean | 0.701 / **0.681** | 0.702 / 0.677 |
| Emotion F1, test / clean | 0.950 / **0.940** | 0.944 / 0.928 |
| Crisis F1, test / clean | 0.974 / **0.974** | 0.966 / 0.966 |
| Crisis recall / precision (clean) | 0.967 / **0.981** | 0.967 / 0.967 |
| Best validation F1 (sent / emo / crisis) | 0.697 / 0.962 / 0.964 | 0.695 / 0.941 / 0.953 |
| Parameters | 278 M | 178 M |
| Training time (M-series laptop, MPS) | ~3.0 h | ~2.7 h |
| Checkpoint size (fp32) | 1.1 GB | 0.69 GB |

XLM-R is equal or better on every task on the clean test sets. The biggest gaps are emotion (+1.2 points,
Roman Urdu) and crisis precision (+1.4 points at the same recall, so fewer false alarms). Sentiment is a tie
(0.4 points, within noise). mBERT is smaller and about 10% faster to train, but XLM-R's larger training corpus
(CommonCrawl, which includes informal and romanised text) suits Roman Urdu chat better.
Run: `train_multitask.py --model bert-base-multilingual-cased --out runs/mbert`, then `eval_clean.py runs/mbert`.
