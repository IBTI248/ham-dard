"""Text preprocessing for Roman Urdu / English input (report 4.6).

Two levels of spelling normalisation:
- normalize(): the small SPELLING_VARIANTS list. The XLM-R model was trained on text cleaned this way,
  so changing this list means retraining the model.
- normalize_spelling(): normalize() plus about 10,000 spellings from RUWV-NSR
  (data/spelling_variants.json, built by ml/build_spelling_dictionary.py) and the hand-written danger
  words (data/safety_spellings.json). Used by the crisis check only: in the note search it was measured
  and did not help (keyword hit@3 27/40 -> 26/40).
"""

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Literal

# variant -> canonical form
SPELLING_VARIANTS: dict[str, str] = {
    "nai": "nahi", "nahin": "nahi", "nhi": "nahi", "ni": "nahi", "nae": "nahi",
    "mai": "main", "mein": "main", "mn": "main",  # not "me": clashes with English
    "hy": "hai", "h": "hai",  # not "he"/"hey": English words
    "hun": "hoon", "hon": "hoon", "hu": "hoon", "hn": "hoon",
    "bht": "bohat", "bahut": "bohat", "bohot": "bohat", "boht": "bohat",
    "kya": "kya", "kia": "kya", "kiya": "kya",
    "kuch": "kuch", "kch": "kuch", "kuchh": "kuch",
    "acha": "acha", "accha": "acha", "achha": "acha", "acchha": "acha",
    "dil": "dil", "dill": "dil",
    "zindagi": "zindagi", "zindgi": "zindagi", "zndagi": "zindagi",
    "pareshan": "pareshan", "preshan": "pareshan", "pareshaan": "pareshan",
    "udas": "udaas", "udass": "udaas",
    "akela": "akela", "akeli": "akeli", "akaila": "akela",
    "ghabrahat": "ghabrahat", "ghabrahut": "ghabrahat", "gabrahat": "ghabrahat",
    "khudkashi": "khudkushi", "khud kushi": "khudkushi", "khudkhushi": "khudkushi",
    "yr": "yaar", "yar": "yaar",
    "plz": "please", "pls": "please",
    "k": "okay", "ok": "okay",
    "2mro": "tomorrow", "tmrw": "tomorrow",
    "u": "you", "ur": "your", "r": "are",
}

_URL_RE = re.compile(r"https?://\S+|www\.\S+")
_REPEAT_PUNCT_RE = re.compile(r"([!?.,])\1+")
_ELONGATION_RE = re.compile(r"([a-z])\1{2,}")  # "bohattttt" -> "bohatt"
_WS_RE = re.compile(r"\s+")
_TOKEN_RE = re.compile(r"[a-z0-9']+|[^\sa-z0-9']")

_EMOJI_LABELS = {
    "😢": " sad ", "😭": " crying ", "😔": " sad ", "😞": " sad ", "☹️": " sad ", "🙁": " sad ",
    "😡": " angry ", "😠": " angry ", "🤬": " angry ",
    "😰": " anxious ", "😨": " scared ", "😟": " worried ",
    "😊": " happy ", "🙂": " happy ", "😀": " happy ", "😄": " happy ", "❤️": " love ",
    "💔": " heartbroken ", "😴": " tired ", "😩": " exhausted ", "😫": " exhausted ",
}

# Common Roman Urdu function words. Presence of several suggests Roman Urdu input.
_ROMAN_URDU_MARKERS = {
    "main", "hoon", "hai", "hain", "nahi", "kya", "kyun", "mujhe", "mera", "meri", "mere",
    "aap", "tum", "bohat", "kuch", "acha", "yaar", "dil", "zindagi", "raha", "rahi", "rahe",
    "tha", "thi", "ho", "ko", "se", "ka", "ki", "ke", "aur", "lekin", "bas", "koi", "sab",
    "kar", "karna", "lag", "lagta", "pata", "nahi", "abhi", "aaj", "kal", "neend", "pareshan",
    "haan", "han", "theek", "shukriya", "acha", "jee", "bilkul", "udaas", "akela", "akeli", "ghar", "walay", "wale", "hum", "woh", "yeh", "jab", "phir",
}
_ENGLISH_MARKERS = {
    "i", "i'm", "im", "i've", "i'll", "am", "is", "are", "the", "a", "an", "and", "but", "my", "me", "you", "feel", "feeling",
    "not", "can't", "dont", "don't", "want", "have", "with", "about", "what", "why", "how",
    "really", "so", "very", "today", "it", "this", "that", "to", "of", "in", "do",
}

Language = Literal["roman_urdu", "english", "mixed"]


def clean_text(text: str) -> str:
    """Lower-case, strip URLs, convert emoji, collapse repeats and whitespace."""
    for emoji, label in _EMOJI_LABELS.items():
        text = text.replace(emoji, label)
    text = text.lower()
    text = _URL_RE.sub(" ", text)
    text = _REPEAT_PUNCT_RE.sub(r"\1", text)
    text = _ELONGATION_RE.sub(r"\1\1", text)
    return _WS_RE.sub(" ", text).strip()


def tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text)


def normalize(text: str) -> str:
    """clean_text + Roman Urdu spelling normalisation. Use for matching/classification."""
    cleaned = clean_text(text)
    for variant, canonical in SPELLING_VARIANTS.items():
        if " " in variant:
            cleaned = cleaned.replace(variant, canonical)
    tokens = [SPELLING_VARIANTS.get(t, t) for t in tokenize(cleaned)]
    return " ".join(tokens)


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@lru_cache(maxsize=1)
def _spelling_tables() -> tuple[dict[str, str], re.Pattern[str], dict[str, str]]:
    """(word -> standard spelling, phrase regex, phrase -> standard spelling)."""
    words = dict(json.loads((DATA_DIR / "spelling_variants.json").read_text(encoding="utf-8"))["variants"])
    safety = json.loads((DATA_DIR / "safety_spellings.json").read_text(encoding="utf-8"))
    # The hand-written list wins over the dataset.
    words.update({v: standard for standard, variants in safety["words"].items() for v in variants})
    phrases = safety["phrases"]
    longest_first = sorted(phrases, key=len, reverse=True)
    return words, re.compile(r"\b(?:" + "|".join(map(re.escape, longest_first)) + r")\b"), phrases


def normalize_spelling(text: str) -> str:
    """normalize() plus the large spelling dictionary. Not for the XLM-R model (see the module note)."""
    words, phrase_re, phrases = _spelling_tables()
    out = " ".join(words.get(t, t) for t in normalize(text).split())
    # Twice: "apni jan ly" -> "apni jaan ly" -> "apni jaan le".
    for _ in range(2):
        out = phrase_re.sub(lambda m: phrases[m.group(0)], out)
    return out


def detect_language(text: str) -> Language:
    if re.search(r"[\u0600-\u06ff]", text):
        return "roman_urdu"  # Urdu script: the app answers in Roman Urdu, not English
    tokens = [t for t in tokenize(clean_text(text)) if t.isalpha() or "'" in t]
    if not tokens:
        return "english"
    tokens = [SPELLING_VARIANTS.get(t, t) for t in tokens]
    urdu = sum(t in _ROMAN_URDU_MARKERS for t in tokens)
    english = sum(t in _ENGLISH_MARKERS for t in tokens)
    if urdu == 0 and english == 0:
        return "english"
    share = urdu / (urdu + english)
    # Only clearly one-sided text counts as a single language; code-switching is common.
    if share >= 0.8:
        return "roman_urdu"
    if share <= 0.2:
        return "english"
    return "mixed"


def is_language_neutral(text: str) -> bool:
    """True for text with no Roman Urdu or English marker word ("😭", "ok", "Ali")."""
    if re.search(r"[\u0600-\u06ff]", text):
        return False
    tokens = {SPELLING_VARIANTS.get(t, t) for t in tokenize(clean_text(text))}
    return not tokens & (_ROMAN_URDU_MARKERS | _ENGLISH_MARKERS)
