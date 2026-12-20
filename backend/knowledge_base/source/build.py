"""Regenerate knowledge_base/chunks/*.jsonl from part_a.py and part_b.py, with checks.

Run (from backend/):  .venv/bin/python -m knowledge_base.source.build
"""

import json
import re
from pathlib import Path

from app.models import Emotion
from knowledge_base.source.part_a import COPING, FEELINGS, LIFE, THINKING
from knowledge_base.source.part_b import FAITH, HELP, RELATIONSHIPS, WELLBEING

OUT = Path(__file__).resolve().parent.parent / "chunks"
SOURCE = "Ham-Dard team-written from standard CBT, DBT and ACT techniques; pending clinical review"
CATEGORIES = {
    "01_coping_skills": ("coping skills", COPING),
    "02_thinking_patterns": ("thinking patterns", THINKING),
    "03_understanding_feelings": ("understanding feelings", FEELINGS),
    "04_life_in_pakistan": ("life in Pakistan", LIFE),
    "05_relationships": ("relationships", RELATIONSHIPS),
    "06_faith_and_culture": ("faith and culture", FAITH),
    "07_getting_help": ("getting help", HELP),
    "08_wellbeing": ("wellbeing", WELLBEING),
}
ALLOWED_NUMBERS = {"0311-7786264", "1122", "115"}
EMOTIONS = {e.value for e in Emotion}


def check(note: dict) -> None:
    where = note["id"]
    assert set(note["tags"]) <= EMOTIONS, f"{where}: unknown emotion tag"
    assert 3 <= len(note["ex"]) <= 6, f"{where}: needs 3-6 example messages"
    assert len(note["text"].split()) <= 120, f"{where}: text over 120 words"
    # Only the verified helplines; anything else that looks like a phone number is a mistake.
    for number in re.findall(r"\b0\d{2,3}-?\d{6,8}\b|\b11\d{1,2}\b", note["text"]):
        assert number in ALLOWED_NUMBERS, f"{where}: unexpected number {number}"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.jsonl"):
        old.unlink()
    seen, total = set(), 0
    for file, (category, notes) in CATEGORIES.items():
        with open(OUT / f"{file}.jsonl", "w", encoding="utf-8") as f:
            for n in notes:
                check(n)
                assert n["id"] not in seen, f"duplicate id {n['id']}"
                seen.add(n["id"])
                f.write(json.dumps({
                    "id": n["id"], "category": category, "title": n["title"], "emotion_tags": n["tags"],
                    "text": n["text"], "examples": n["ex"], "source": SOURCE,
                }, ensure_ascii=False) + "\n")
        print(f"{file}: {len(notes)}")
        total += len(notes)
    print(f"total: {total} notes -> {OUT}")


if __name__ == "__main__":
    main()
