"""Turn the RUWV-NSR spelling-variation file into the filtered dictionary the backend uses.

Run (from ml/):  ../backend/.venv/bin/python build_spelling_dictionary.py
Needs: data/raw/ruwv-nsr/ (see DATASETS.md) and data/processed/crisis/train.jsonl (English word list).
Writes: ../backend/app/data/spelling_variants.json

Source: RUWV-NSR, Soomro et al. 2024, https://data.mendeley.com/datasets/v5jfhsvtmd, CC BY 4.0.
Changes made here: filtered, and re-pointed to the spellings the app already uses.

The raw file can't be used as it is: it puts "maarna" (to hit) and "marna" (to die) together, and some
spellings are ordinary English words ("have", "hate", "her").
"""

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ML = Path(__file__).resolve().parent
BACKEND = ML.parent / "backend"
sys.path.insert(0, str(BACKEND))

from app.services import preprocessing as pre  # noqa: E402
from app.services.rag_service import _SMALL_TALK, _STOPWORDS  # noqa: E402

SOURCE = ML / "data/raw/ruwv-nsr/Roman Urdu words and English Translation with spelling variation.csv"
ENGLISH_TEXT = ML / "data/processed/crisis/train.jsonl"
OUT = BACKEND / "app/data/spelling_variants.json"

MIN_ENGLISH_MESSAGES = 5  # a spelling seen in this many English messages counts as an English word
WORD = re.compile(r"[a-z']{3,}")  # one- and two-letter spellings are too ambiguous
# Life-or-death words. Their spellings come only from the hand-written data/safety_spellings.json.
NEVER_TOUCH = {"mar", "maar", "maaar", "mara", "maara", "marna", "maarna", "marne", "maarne", "marni", "maarni",
               "jan", "jaan", "khudkashi", "khudkushi"}


def words_the_app_uses() -> set[str]:
    """Spellings that patterns, word lists and stop words already expect: never rewrite these."""
    crisis = json.loads((BACKEND / "app/data/crisis_keywords.json").read_text(encoding="utf-8"))
    safety = json.loads((BACKEND / "app/data/safety_spellings.json").read_text(encoding="utf-8"))
    phrases = " ".join(crisis["roman_urdu"] + crisis["danger_words"])
    used = set(pre.normalize(phrases).split()) | set(safety["words"]) | _STOPWORDS | _SMALL_TALK
    return used | set(pre.SPELLING_VARIANTS.values()) | pre._ROMAN_URDU_MARKERS | pre._ENGLISH_MARKERS


def main() -> None:
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))[1:]
    english = Counter()
    with open(ENGLISH_TEXT, encoding="utf-8") as f:
        for line in f:
            english.update(set(pre.tokenize(json.loads(line)["text"])))

    used = words_the_app_uses()
    targets: dict[str, set[str]] = defaultdict(set)
    skipped = Counter()
    for row in rows:
        *variants, common = (c.strip().lower() for c in row[:6])
        spellings = {v for v in (*variants, common) if WORD.fullmatch(v)}
        if not WORD.fullmatch(common):
            skipped["rows without a usable standard word"] += 1
            continue
        if spellings & NEVER_TOUCH:
            skipped["rows with a life-or-death word"] += 1
            continue
        known = spellings & used
        if len(known) > 1:
            skipped["rows joining two words the app keeps apart"] += 1
            continue
        standard = known.pop() if known else pre.SPELLING_VARIANTS.get(common, common)
        for v in spellings - {standard}:
            targets[v].add(standard)

    standards = {s for t in targets.values() for s in t}
    out = {}
    for v, t in targets.items():
        if len(t) > 1:
            skipped["spellings with two meanings"] += 1
        elif v in standards or v in used or v in pre.SPELLING_VARIANTS:
            skipped["spellings that are already a standard word"] += 1
        elif english[v] >= MIN_ENGLISH_MESSAGES:
            skipped["spellings that are English words"] += 1
        else:
            out[v] = next(iter(t))

    OUT.write_text(json.dumps({
        "_source": "RUWV-NSR, Soomro et al. 2024, https://data.mendeley.com/datasets/v5jfhsvtmd",
        "_license": "CC BY 4.0, https://creativecommons.org/licenses/by/4.0/",
        "_changes": "Filtered and re-pointed to the app's spellings by ml/build_spelling_dictionary.py",
        "variants": dict(sorted(out.items())),
    }, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(f"{len(out)} spellings of {len(set(out.values()))} words -> {OUT}")
    for reason, n in skipped.most_common():
        print(f"  skipped {n:5d} {reason}")


if __name__ == "__main__":
    main()
